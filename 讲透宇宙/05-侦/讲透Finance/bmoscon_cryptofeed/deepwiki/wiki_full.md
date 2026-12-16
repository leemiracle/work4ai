# Page: Cryptofeed Overview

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

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS.md](AUTHORS.md)
- [CHANGES.md](CHANGES.md)
- [INSTALL.md](INSTALL.md)
- [README.md](README.md)
- [cryptofeed/backends/quasardb.py](cryptofeed/backends/quasardb.py)
- [cryptofeed/connection_handler.py](cryptofeed/connection_handler.py)
- [cryptofeed/exchanges/okx.py](cryptofeed/exchanges/okx.py)
- [examples/demo_quasardb.py](examples/demo_quasardb.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tools/book_depth_test.py](tools/book_depth_test.py)
- [tools/book_test.py](tools/book_test.py)
- [tools/check_raw_dump.py](tools/check_raw_dump.py)
- [tools/websockets_test.py](tools/websockets_test.py)

</details>



This guide provides detailed instructions for installing Cryptofeed, a library for consuming and normalizing cryptocurrency market data from various exchanges. It covers system requirements, installation methods, and how to install optional dependencies for the various backend systems.

## System Requirements

Before installing Cryptofeed, ensure your system meets these requirements:

- **Python**: Version 3.9 or newer (as specified in [setup.py:65]())
- **Operating System**: Compatible with Windows, macOS, and Linux
- **Development Tools**: Some dependencies may require compilation (Cython is needed for cryptofeed.types)

## Installation Methods

### Installation Workflow

```mermaid
flowchart TB
    Start["Start Installation"] --> CheckPython["Check Python Version (>=3.9)"]
    CheckPython --> CreateVenv["Create Virtual Environment (Optional)"]
    CreateVenv --> ChooseMethod["Choose Installation Method"]
    
    ChooseMethod --> PyPI["PyPI (Recommended)"]
    ChooseMethod --> Source["Source Code"]
    
    PyPI --> BasicPyPI["Basic: pip install cryptofeed"]
    PyPI --> IdentifyBackends["Identify Needed Backends"]
    IdentifyBackends --> SpecificBackend["Install Specific Backend(s):<br>pip install cryptofeed[backend_name]"]
    IdentifyBackends --> AllBackends["Install All Backends:<br>pip install cryptofeed[all]"]
    
    Source --> Clone["Clone Repository:<br>git clone https://github.com/bmoscon/cryptofeed"]
    Clone --> SetupPy["Run setup.py install<br>or setup.py develop"]
    
    BasicPyPI --> Verify["Verify Installation:<br>import cryptofeed"]
    SpecificBackend --> Verify
    AllBackends --> Verify
    SetupPy --> Verify
    
    Verify --> Success["Installation Complete"]
    Verify --> Issues["Troubleshoot Issues"]
    Issues --> GetHelp["Get Help (GitHub/Slack/Discussions)"]
```

Sources: [README.md:148-168](), [INSTALL.md:1-70](), [setup.py:46-112]()

### Installing from PyPI (Recommended)

The simplest way to install Cryptofeed is using pip:

```bash
pip install cryptofeed
```

This command installs Cryptofeed with its core dependencies only. For a user-specific installation (without admin privileges):

```bash
pip install --user cryptofeed
```

### Installing from Source

For the latest development version or to contribute to the project:

1. Clone the repository:
   ```bash
   git clone https://github.com/bmoscon/cryptofeed
   ```

2. Install the package:
   ```bash
   cd cryptofeed
   python setup.py install
   ```

For development work (allowing edits to the code):
```bash
python setup.py develop
```

Sources: [README.md:160-167](), [INSTALL.md:7-9]()

## Core Dependencies

When you install Cryptofeed, the following core dependencies are automatically installed:

| Dependency | Version | Purpose |
|------------|---------|---------|
| requests | >=2.18.4 | HTTP requests |
| websockets | >=14.1 | WebSocket connections to exchanges |
| pyyaml | - | Configuration file parsing |
| aiohttp | >=3.11.6 | Asynchronous HTTP |
| aiofile | >=2.0.0 | Asynchronous file operations |
| yapic.json | >=1.6.3 | Fast JSON parsing |
| uvloop | - | Improved asyncio performance (except on Windows) |
| order_book | >=0.6.0 | Order book management |
| aiodns | >=1.1 | DNS resolution optimization |

Sources: [setup.py:77-87](), [requirements.txt:1-11]()

## Optional Backend Dependencies

Cryptofeed supports various backend systems for storing or forwarding market data. These backends require additional dependencies that are not installed by default.

### Backend System Types

```mermaid
flowchart TB
    Backends["Backend Options"] --> Storage["Data Storage"]
    Backends --> Queue["Message Queues"]
    Backends --> Cloud["Cloud Services"]
    
    Storage --> Redis["Redis [redis]<br>In-memory data store"]
    Storage --> MongoDB["MongoDB [mongo]<br>Document database"]
    Storage --> PostgreSQL["PostgreSQL [postgres]<br>Relational database"]
    Storage --> InfluxDB["InfluxDB (built-in)<br>Time-series database"]
    Storage --> Arctic["Arctic [arctic]<br>High-performance time-series"]
    Storage --> QuasarDB["QuasarDB [quasardb]<br>Time-series database"]
    Storage --> QuestDB["QuestDB<br>Time-series database"]
    
    Queue --> ZMQ["ZeroMQ [zmq]<br>Distributed messaging"]
    Queue --> Kafka["Kafka [kafka]<br>Streaming platform"]
    Queue --> RabbitMQ["RabbitMQ [rabbit]<br>Message broker"]
    
    Cloud --> GCP["GCP Pub/Sub [gcp_pubsub]<br>Cloud messaging service"]
```

Sources: [README.md:127-145](), [setup.py:88-111]()

### Installing Specific Backend Dependencies

To install dependencies for a specific backend, use:

```bash
pip install cryptofeed[backend_name]
```

Where `backend_name` is one of the following:

| Backend | Package Name | Dependencies Installed |
|---------|--------------|------------------------|
| Arctic | `arctic` | arctic, pandas |
| Google Cloud Pub/Sub | `gcp_pubsub` | google_cloud_pubsub>=2.4.1, gcloud_aio_pubsub |
| Kafka | `kafka` | aiokafka>=0.7.0 |
| MongoDB | `mongo` | motor |
| PostgreSQL | `postgres` | asyncpg |
| QuasarDB | `quasardb` | quasardb, numpy |
| RabbitMQ | `rabbit` | aio_pika, pika |
| Redis | `redis` | hiredis, redis>=4.5.1 |
| ZeroMQ | `zmq` | pyzmq |

For example, to install Redis backend dependencies:
```bash
pip install cryptofeed[redis]
```

Sources: [INSTALL.md:24-66](), [setup.py:88-111]()

### Installing Multiple Backend Dependencies

You can install multiple backends by specifying them as a comma-separated list:

```bash
pip install cryptofeed[redis,kafka,mongo]
```

### Installing All Backend Dependencies

To install all optional dependencies at once:

```bash
pip install cryptofeed[all]
```

This installs all backend dependencies, which is useful if you plan to use multiple backends or are developing Cryptofeed itself.

Sources: [README.md:156-158](), [INSTALL.md:24-27]()

## Using Virtual Environments

It's recommended to install Cryptofeed in a virtual environment to avoid conflicts with other packages:

```bash
python -m venv cryptofeed-env
source cryptofeed-env/bin/activate  # On Windows, use: cryptofeed-env\Scripts\activate
pip install cryptofeed
```

## Verifying Your Installation

### Simple Import Test

After installation, verify that Cryptofeed is properly installed:

```python
import cryptofeed
print(cryptofeed.__version__)  # Should print the installed version
```

### Basic Example

Create a file with this basic example to test functionality:

```python
from cryptofeed import FeedHandler
from cryptofeed.exchanges import Coinbase
from cryptofeed.defines import TRADES

async def trade_callback(trade, receipt_timestamp):
    print(f"Trade received: {trade}")

def main():
    f = FeedHandler()
    f.add_feed(Coinbase(symbols=['BTC-USD'], channels=[TRADES], 
               callbacks={TRADES: trade_callback}))
    f.run()

if __name__ == '__main__':
    main()
```

This example connects to Coinbase and prints trade data for the BTC-USD trading pair.

## Upgrading Cryptofeed

To upgrade Cryptofeed to the latest version:

```bash
pip install --upgrade cryptofeed
```

For upgrades with backend dependencies:

```bash
pip install --upgrade cryptofeed[backend_name]
```

Or for all backends:

```bash
pip install --upgrade cryptofeed[all]
```

## Cryptofeed Component Relationship

This diagram shows how Cryptofeed components interact and where backends fit in the architecture:

```mermaid
flowchart TB
    User["User Application"] --> FeedHandler["FeedHandler"]
    FeedHandler --> Feed["Exchange Feeds<br>(Binance, Coinbase, etc.)"]
    Feed --> Data["Market Data"]
    Data --> Callback["Callbacks"]
    
    Callback --> UserCallback["User-defined Callbacks<br>(Custom Processing)"]
    Callback --> BackendCallback["Backend Callbacks<br>(Storage/Forwarding)"]
    
    BackendCallback --> RedisBackend["Redis Backend"]
    BackendCallback --> KafkaBackend["Kafka Backend"]
    BackendCallback --> MongoBackend["MongoDB Backend"]
    BackendCallback --> OtherBackends["Other Backends..."]
```

Sources: [cryptofeed/backends/quasardb.py:1-176](), [examples/demo_quasardb.py:1-34]()

## Platform-Specific Considerations

### Windows
- The `uvloop` package is not available on Windows but Cryptofeed will work without it
- Different compilation flags are used for Windows as specified in [setup.py:35]()

### Linux and macOS
- Some backend dependencies might require system libraries (e.g., librdkafka for Kafka)
- Make sure you have appropriate development tools installed if compilation is needed

## Troubleshooting

### Common Issues

1. **Compilation errors for Cython module**: 
   - Ensure you have a C compiler installed (MSVC on Windows, GCC/Clang on Linux/macOS)
   - Make sure Cython is installed: `pip install cython`

2. **Missing backend functionality**:
   - Verify you've installed the appropriate backend dependency
   - Check if the backend service is running and accessible

3. **Connection issues with exchanges**:
   - Some exchanges may have rate limits or IP restrictions
   - Verify your network connection and firewall settings

### Getting Help

If you encounter issues with installation:

- Check the [GitHub repository](https://github.com/bmoscon/cryptofeed) for known issues
- Open an issue on [GitHub Issues](https://github.com/bmoscon/cryptofeed/issues)
- Join the Cryptofeed Discord or Slack (links in the README)
- Use [GitHub Discussions](https://github.com/bmoscon/cryptofeed/discussions)

Sources: [INSTALL.md:67-70](), [README.md:177-193]()

## Related Documentation

For more information about using Cryptofeed after installation, refer to:
- Cryptofeed Overview [Cryptofeed Overview](#1)
- Core Components [Core Components](#2)
- Exchange Integrations [Exchange Integrations](#3)
- Data Callbacks and Processing [Data Callbacks and Processing](#4)
- Backend Systems [Backend Systems](#5)

---

# Page: Core Components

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

# Page: FeedHandler

# FeedHandler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cryptofeed/backends/aggregate.py](cryptofeed/backends/aggregate.py)
- [cryptofeed/callback.py](cryptofeed/callback.py)
- [cryptofeed/defines.py](cryptofeed/defines.py)
- [cryptofeed/exchanges/__init__.py](cryptofeed/exchanges/__init__.py)
- [cryptofeed/feed.py](cryptofeed/feed.py)
- [cryptofeed/feedhandler.py](cryptofeed/feedhandler.py)
- [cryptofeed/raw_data_collection.py](cryptofeed/raw_data_collection.py)
- [docs/auth_channels.md](docs/auth_channels.md)
- [docs/book_validation.md](docs/book_validation.md)
- [docs/callbacks.md](docs/callbacks.md)
- [examples/demo.py](examples/demo.py)
- [examples/demo_bequant_bitcoincom_hitbtc.py](examples/demo_bequant_bitcoincom_hitbtc.py)
- [examples/demo_binance_delivery.py](examples/demo_binance_delivery.py)
- [examples/demo_custom_agg.py](examples/demo_custom_agg.py)
- [examples/demo_ohlcv.py](examples/demo_ohlcv.py)
- [examples/demo_renko.py](examples/demo_renko.py)
- [examples/demo_throttle.py](examples/demo_throttle.py)
- [sample_data/POLONIEX.0](sample_data/POLONIEX.0)
- [sample_data/POLONIEX.ws.1.0](sample_data/POLONIEX.ws.1.0)
- [tests/unit/test_exchange.py](tests/unit/test_exchange.py)
- [tools/generate_test_data.py](tools/generate_test_data.py)

</details>



## Overview

The FeedHandler is the central orchestration component of the Cryptofeed library. It manages connections to cryptocurrency exchanges, routes market data to appropriate callbacks, and handles the asynchronous event loop. FeedHandler serves as the primary entry point for applications using Cryptofeed.

Sources: [cryptofeed/feedhandler.py:50-219]()

## Architecture

### FeedHandler in the Cryptofeed Ecosystem

```mermaid
graph TD
    subgraph "Application Layer"
        User["User Application"]
    end
    
    subgraph "Core Components"
        FH["FeedHandler"]
        Feeds["Feed Instances"]
        CB["Callbacks"]
        CFG["Configuration"]
    end
    
    subgraph "Exchange Layer"
        EX["Exchange APIs"]
    end
    
    subgraph "Backends"
        BE["Storage Backends"]
    end
    
    User -->|"creates/configures"| FH
    FH -->|"manages"| Feeds
    FH -->|"configures"| CFG
    Feeds -->|"connect to"| EX
    EX -->|"market data"| Feeds
    Feeds -->|"processed data"| CB
    CB -->|"store/forward"| BE
    CB -->|"raw data"| User
    
    style FH fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [cryptofeed/feedhandler.py:50-219](), [examples/demo.py:79-83]()

### FeedHandler Components and Data Flow

```mermaid
classDiagram
    class FeedHandler {
        +feeds: List[Feed]
        +config: Config
        +raw_data_collection
        +running: bool
        +add_feed(feed, loop=None, **kwargs)
        +add_nbbo(feeds, symbols, callback, config=None)
        +run(start_loop=True, install_signal_handlers=True, exception_handler=None)
        +stop(loop=None)
        +close(loop=None)
        +stop_async(loop=None)
        -_stop(loop=None)
    }
    
    class Feed {
        +id: str
        +start(loop)
        +stop()
        +shutdown()
        +connect()
        +subscribe()
        +message_handler()
    }
    
    class Config {
        +log
        +uvloop
        +backend_multiprocessing
    }
    
    class AsyncConnection {
        +connect()
        +read()
        +write()
    }
    
    FeedHandler "1" o-- "*" Feed
    FeedHandler "1" --> "1" Config
    Feed "1" --> "1..*" AsyncConnection
```

Sources: [cryptofeed/feedhandler.py:50-219](), [cryptofeed/feed.py:26-306]()

## Initialization and Configuration

The FeedHandler class can be initialized with various configuration options:

```python
FeedHandler(config=None, raw_data_collection=None)
```

### Parameters

- **config**: A configuration string (file path), dictionary, or None. If None, default configuration values are used.
- **raw_data_collection**: An optional callback for collecting raw data from the exchanges (all HTTP/WSS traffic).

### Configuration Options

Cryptofeed uses a configuration system that supports various options:

| Option | Description |
|--------|-------------|
| `log` | Logging configuration (filename, level, disabled) |
| `uvloop` | Enable uvloop for improved performance |
| `backend_multiprocessing` | Enable multiprocessing for backend callbacks |
| `log_msg` | Custom log message displayed at startup |

Example configuration:

```python
config = {
    'log': {
        'filename': 'demo.log', 
        'level': 'DEBUG', 
        'disabled': False
    },
    'uvloop': True
}
```

Sources: [cryptofeed/feedhandler.py:51-81](), [examples/demo.py:80-82]()

## Adding Feeds

To receive data from exchanges, you need to add one or more feeds to the FeedHandler:

```python
add_feed(feed, loop=None, **kwargs)
```

### Parameters

- **feed**: Either a string (exchange name) or an instantiated Feed object.
- **loop**: Optional event loop to use (only relevant when FeedHandler is already running).
- **kwargs**: If a string is used for feed, these arguments are passed to the exchange constructor.

### Examples

```python
# Using string reference with kwargs
f.add_feed('COINBASE', symbols=['BTC-USD'], channels=['trades'], callbacks={...})

# Using pre-instantiated exchange object
coinbase = Coinbase(symbols=['BTC-USD'], channels=['trades'], callbacks={...})
f.add_feed(coinbase)
```

Sources: [cryptofeed/feedhandler.py:81-106](), [examples/demo.py:84-125]()

## Creating a NBBO Feed

FeedHandler provides a helper method to create a National Best Bid and Offer feed that aggregates orderbook data from multiple exchanges:

```python
add_nbbo(feeds, symbols, callback, config=None)
```

### Parameters

- **feeds**: List of feed classes that will comprise the NBBO.
- **symbols**: List of trading symbols to include in the NBBO.
- **callback**: Function to call when a new tick is calculated for the NBBO.
- **config**: Optional configuration to pass to each exchange that is part of the NBBO.

Sources: [cryptofeed/feedhandler.py:107-120]()

## Running the FeedHandler

To start receiving and processing data:

```python
run(start_loop=True, install_signal_handlers=True, exception_handler=None)
```

### Parameters

- **start_loop**: If True, starts the event loop. Set to False if you want to add other tasks before starting.
- **install_signal_handlers**: If True, installs signal handlers for graceful shutdown. Must be False if running in a child thread.
- **exception_handler**: Custom exception handler for the asyncio event loop.

### Lifecycle

```mermaid
sequenceDiagram
    participant App as "Application"
    participant FH as "FeedHandler"
    participant Feed as "Feed"
    participant Conn as "ConnectionHandler"
    participant AsyncConn as "AsyncConnection"
    participant Exchange as "Exchange API"
    
    App->>FH: create FeedHandler(config)
    App->>FH: add_feed(exchange, symbols, callbacks)
    App->>FH: run()
    
    FH->>Feed: start(loop)
    
    loop For each feed connection
        Feed->>Conn: start(loop)
        Conn->>AsyncConn: connect()
        AsyncConn->>Exchange: establish WebSocket connection
        Feed->>AsyncConn: subscribe()
        
        loop Until stopped
            Exchange->>AsyncConn: send market data
            AsyncConn->>Feed: message_handler(msg)
            Feed->>App: invoke callbacks
        end
    end
    
    App->>FH: stop()
    FH->>Feed: stop()
    FH->>Feed: shutdown()
    Feed->>AsyncConn: close()
    FH->>FH: close()
```

Sources: [cryptofeed/feedhandler.py:122-160](), [examples/demo.py:127-131]()

## Stopping the FeedHandler

When you're done receiving data, you can stop the FeedHandler:

```python
stop(loop=None)
```

This method stops all feeds and connections, and flushes any data remaining in the backends.

You can also use:

```python
close(loop=None)
```

To stop the event loop, cancel pending tasks, and shut down asynchronous generators.

Sources: [cryptofeed/feedhandler.py:162-219]()

## Signal Handling

FeedHandler sets up signal handlers to gracefully shut down on system signals like SIGINT (Ctrl+C). This is handled by the `setup_signal_handlers()` function which is called when `run()` is invoked with `install_signal_handlers=True`.

On Windows, standard signal handling is used, while on Unix systems, signals are added to the event loop.

Sources: [cryptofeed/feedhandler.py:35-47](), [cryptofeed/feedhandler.py:139-141]()

## Example Usage

A typical usage pattern for FeedHandler looks like:

```python
from cryptofeed import FeedHandler
from cryptofeed.defines import TRADES, L2_BOOK
from cryptofeed.exchanges import Coinbase

# Define some callbacks
async def trade_callback(trade, receipt_timestamp):
    print(f"Trade: {trade}")

async def book_callback(book, receipt_timestamp):
    print(f"Book: {book}")

# Initialize the feed handler
f = FeedHandler(config={'log': {'filename': 'app.log', 'level': 'INFO'}})

# Add feeds
f.add_feed(Coinbase(symbols=['BTC-USD'], channels=[TRADES, L2_BOOK], 
                   callbacks={TRADES: trade_callback, L2_BOOK: book_callback}))

# Run the feed handler
f.run()
```

Sources: [examples/demo.py:79-127](), [examples/demo_custom_agg.py:1-43](), [examples/demo_ohlcv.py:1-25]()

## Advanced Features

### Raw Data Collection

FeedHandler supports collecting all raw data traffic from the exchanges with the `raw_data_collection` parameter:

```python
from cryptofeed.raw_data_collection import AsyncFileCallback

# Initialize with raw data collection
f = FeedHandler(raw_data_collection=AsyncFileCallback("./data"))
```

This is useful for debugging or creating datasets for backtesting.

Sources: [cryptofeed/feedhandler.py:51-81](), [cryptofeed/feedhandler.py:61-65](), [tools/generate_test_data.py:42-43]()

### Custom Exception Handling

You can provide a custom exception handler to handle errors in the asyncio event loop:

```python
def exception_handler(loop, context):
    print(f"Exception: {context['exception']}")

f = FeedHandler()
f.run(exception_handler=exception_handler)
```

Sources: [cryptofeed/feedhandler.py:122-160](), [cryptofeed/feedhandler.py:149-150]()

### Performance Optimization with uvloop

FeedHandler can use uvloop for improved performance:

```python
f = FeedHandler(config={'uvloop': True})
```

This replaces the standard asyncio event loop with uvloop, which can significantly improve performance.

Sources: [cryptofeed/feedhandler.py:73-79]()

## Connection Management

FeedHandler delegates the actual connection to exchanges to the Feed implementations. When `run()` is called, FeedHandler calls `start()` on each feed, which creates the necessary ConnectionHandler instances.

For more details on connection management, see [Connection Management](#2.2).

Sources: [cryptofeed/feedhandler.py:142-143](), [cryptofeed/feed.py:286-293]()

## Relationship with Other Components

### Feed Instances

FeedHandler manages a collection of Feed instances (from different exchanges). Each Feed is responsible for:

1. Establishing connections to the exchange
2. Subscribing to market data channels
3. Processing incoming messages
4. Invoking appropriate callbacks

### Callbacks

Callbacks are functions that process the market data received from exchanges. FeedHandler routes data to these callbacks through the Feed instances. Callbacks can be:

1. Raw callbacks: Process data directly in the application
2. Backend callbacks: Store or forward data to external systems

For more information on callbacks, see [Data Callbacks and Processing](#4).

Sources: [cryptofeed/feed.py:248-258](), [cryptofeed/callback.py:1-76](), [docs/callbacks.md:1-54]()

## Summary

The FeedHandler is the central component of Cryptofeed that:

1. Manages connections to multiple cryptocurrency exchanges
2. Configures and orchestrates data feeds
3. Handles the asyncio event loop for asynchronous processing
4. Provides mechanisms for graceful shutdown
5. Routes market data to appropriate callbacks for processing or storage

Understanding how to effectively use the FeedHandler is key to building applications with Cryptofeed.

---

# Page: Connection Management

# Connection Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cryptofeed/backends/aggregate.py](cryptofeed/backends/aggregate.py)
- [cryptofeed/connection.py](cryptofeed/connection.py)
- [cryptofeed/connection_handler.py](cryptofeed/connection_handler.py)
- [cryptofeed/exchange.py](cryptofeed/exchange.py)
- [cryptofeed/exchanges/okx.py](cryptofeed/exchanges/okx.py)
- [docs/auth_channels.md](docs/auth_channels.md)
- [docs/book_validation.md](docs/book_validation.md)
- [docs/callbacks.md](docs/callbacks.md)
- [examples/demo_bequant_bitcoincom_hitbtc.py](examples/demo_bequant_bitcoincom_hitbtc.py)
- [examples/demo_binance_delivery.py](examples/demo_binance_delivery.py)
- [examples/demo_custom_agg.py](examples/demo_custom_agg.py)
- [examples/demo_ohlcv.py](examples/demo_ohlcv.py)
- [examples/demo_renko.py](examples/demo_renko.py)
- [examples/demo_throttle.py](examples/demo_throttle.py)
- [requirements.txt](requirements.txt)
- [tools/book_depth_test.py](tools/book_depth_test.py)
- [tools/book_test.py](tools/book_test.py)
- [tools/check_raw_dump.py](tools/check_raw_dump.py)
- [tools/websockets_test.py](tools/websockets_test.py)

</details>



This document explains how Cryptofeed establishes and maintains connections to cryptocurrency exchanges. It covers the various connection types available in the library, connection lifecycle, authentication mechanisms, reconnection strategies, and timeout handling. For information about the `FeedHandler` which orchestrates these connections, see [FeedHandler](#2.1).

## 1. Connection Architecture

Cryptofeed supports multiple connection types to accommodate different exchange communication protocols. The library implements a flexible connection architecture that abstracts away the details of websocket and HTTP connections while providing a consistent interface.

```mermaid
classDiagram
    class Connection {
        +read()* 
        +write()*
        +raw_data_callback
    }
    
    class AsyncConnection {
        +id: str
        +received: int
        +sent: int
        +last_message
        +authentication
        +subscription
        +conn
        +connect()
        +close()
        +_open()*
        +is_open()*
    }
    
    class HTTPSync {
        +read()
        +write()
        +process_response()
    }
    
    class HTTPAsyncConn {
        +proxy
        +read()
        +write()
        +delete()
        +_handle_error()
    }
    
    class WSAsyncConn {
        +address: str
        +ws_kwargs
        +read()
        +write()
    }
    
    class HTTPPoll {
        +address: list
        +sleep: float
        +delay: float
        +read()
        +_read_address()
    }
    
    class HTTPConcurrentPoll {
        +_queue: Queue
        +read()
        +_poll_address()
    }
    
    Connection <|-- AsyncConnection
    Connection <|-- HTTPSync
    AsyncConnection <|-- HTTPAsyncConn
    AsyncConnection <|-- WSAsyncConn
    HTTPAsyncConn <|-- HTTPPoll
    HTTPPoll <|-- HTTPConcurrentPoll
```

Sources: [cryptofeed/connection.py:32-419]()

The diagram above shows the connection class hierarchy in Cryptofeed:

- `Connection` is the base abstract class that defines the interface for all connection types
- `AsyncConnection` extends this with common functionality for asynchronous connections
- Concrete implementations include `WSAsyncConn` for WebSocket connections and various HTTP connection classes

## 2. Connection Types

### 2.1 WebSocket Connections

WebSocket connections (`WSAsyncConn`) are used for real-time data streaming from exchanges. They maintain persistent connections and handle message parsing. Most market data in Cryptofeed is received through WebSocket connections.

```python
# Example of WebSocket connection configuration
websocket_endpoints = [
    WebsocketEndpoint('wss://ws.okx.com:8443/ws/v5/public', 
                     channel_filter=('books', 'trades', 'tickers'), 
                     options={'compression': None})
]
```

WebSocket connections include parameters such as:
- Address (`wss://` URL)
- Optional authentication parameters
- Connection options (ping intervals, timeouts)
- Channel filters

Sources: [cryptofeed/connection.py:292-352](), [cryptofeed/connection.py:354-392](), [cryptofeed/exchanges/okx.py:44-47]()

### 2.2 HTTP Connections

Cryptofeed supports several types of HTTP connections:

1. **Synchronous HTTP** (`HTTPSync`): Used for simple one-off REST API calls, typically for retrieving exchange metadata and symbol information.

2. **Asynchronous HTTP** (`HTTPAsyncConn`): Used for non-blocking REST API requests within the asynchronous architecture.

3. **HTTP Polling** (`HTTPPoll`): Periodically polls HTTP endpoints at specified intervals, useful for data that's only available via REST.

4. **Concurrent HTTP Polling** (`HTTPConcurrentPoll`): Polls multiple endpoints concurrently, each in its own task.

```python
# Example of REST endpoint configuration
rest_endpoints = [
    RestEndpoint('https://www.okx.com', 
                routes=Routes(['/api/v5/public/instruments?instType=SPOT'], 
                              liquidations='/api/v5/public/liquidation-orders?instType={}'))
]
```

Sources: [cryptofeed/connection.py:42-66](), [cryptofeed/connection.py:130-289](), [cryptofeed/connection.py:408-419](), [cryptofeed/exchanges/okx.py:48]()

## 3. Connection Management System

The connection management system in Cryptofeed is responsible for establishing, maintaining, and recovering connections to exchanges. It handles authentication, subscription, message processing, and reconnection logic.

```mermaid
flowchart TD
    subgraph "Feed"
        Feed["Feed instance"]
        Subscribe["subscribe() method"]
        MessageHandler["message_handler() method"]
    end
    
    subgraph "Connection Handler"
        CH["ConnectionHandler"]
        Start["start()"]
        CreateConn["_create_connection()"]
        Handler["_handler()"]
        Watcher["_watcher()"]
    end
    
    subgraph "Connection"
        AC["AsyncConnection"]
        Connect["connect()"]
        Open["_open()"]
        Read["read()"]
        Write["write()"]
        Close["close()"]
    end
    
    Feed --> CH
    CH -- "manages" --> AC
    
    Start -- "initiates" --> CreateConn
    CreateConn -- "calls" --> Connect
    Connect -- "calls" --> Open
    CreateConn -- "calls" --> Subscribe
    Handler -- "processes messages from" --> Read
    Handler -- "calls" --> MessageHandler
    Watcher -- "monitors" --> AC
    Watcher -- "restarts if needed" --> CreateConn
```

Sources: [cryptofeed/connection.py:69-127](), [cryptofeed/connection_handler.py:24-111]()

The `ConnectionHandler` class is the central component that manages the connection lifecycle. It coordinates:

1. Connection establishment
2. Authentication
3. Subscription
4. Message processing
5. Connection health monitoring
6. Reconnection with exponential backoff

## 4. Connection Lifecycle

The connection lifecycle in Cryptofeed follows a well-defined sequence of operations:

```mermaid
sequenceDiagram
    participant FH as FeedHandler
    participant Feed as Feed
    participant CH as ConnectionHandler
    participant Conn as AsyncConnection
    participant Exchange as Exchange API

    FH->>Feed: start()
    Feed->>CH: start()
    CH->>CH: _create_connection()
    CH->>Conn: connect()
    Conn->>Exchange: establish connection
    
    alt Authentication required
        CH->>Feed: authenticate()
        Feed->>Conn: write(auth message)
        Conn->>Exchange: send auth message
    end
    
    CH->>Feed: subscribe()
    Feed->>Conn: write(subscription message)
    Conn->>Exchange: send subscription message
    
    CH->>CH: _handler()
    
    loop Message handling
        Exchange->>Conn: send data
        Conn->>CH: yield data from read()
        CH->>Feed: handler(message)
        Feed->>Feed: message_handler(message)
    end
    
    par Connection monitoring
        CH->>CH: _watcher()
        CH->>Conn: check last_message timestamp
        alt Timeout detected
            CH->>Conn: close()
            CH->>CH: _create_connection()
        end
    end
    
    alt Connection error
        Conn--xExchange: connection lost
        CH->>CH: handle error
        CH->>Conn: close()
        Note over CH: Wait with exponential backoff
        CH->>CH: _create_connection()
    end
```

Sources: [cryptofeed/connection_handler.py:24-111](), [cryptofeed/connection.py:107-114]()

### 4.1 Connection Initialization

Connections are initialized with parameters including:
- Connection ID
- Authentication function (if needed)
- Subscription information
- WebSocket or HTTP configuration 

```python
# Example of connection initialization in WSAsyncConn
def __init__(self, address: str, conn_id: str, authentication=None, subscription=None, **kwargs):
    # Initialize connection parameters
    self.address = address
    super().__init__(f'{conn_id}.ws.{self.conn_count}', authentication=authentication, subscription=subscription)
    self.ws_kwargs = kwargs
```

Sources: [cryptofeed/connection.py:292-308]()

### 4.2 Connection Establishment

Connections are established using an async context manager pattern:

```python
async with self.conn.connect() as connection:
    await self.authenticate(connection)
    await self.subscribe(connection)
    # Start message handling
    await self._handler(connection, self.handler)
```

This pattern ensures proper resource cleanup even in case of errors.

Sources: [cryptofeed/connection_handler.py:56-65](), [cryptofeed/connection.py:107-114]()

### 4.3 Authentication

For exchanges requiring authentication, an authentication step is performed before subscription:

```python
async def authenticate(self, conn: AsyncConnection):
    if self.requires_authentication:
        if any([self.is_authenticated_channel(self.exchange_channel_to_std(chan)) 
                for chan in conn.subscription]):
            auth = self._auth(self.key_id, self.key_secret)
            await conn.write(json.dumps(auth))
            await asyncio.sleep(1)
```

Authentication is necessary for accessing private channels such as order updates, balances, and transactions.

Sources: [cryptofeed/exchanges/okx.py:450-456](), [cryptofeed/exchange.py:126-128](), [docs/auth_channels.md:1-13]()

### 4.4 Subscription

After connection and authentication, the feed subscribes to the requested channels:

```python
async def subscribe(self, connection: AsyncConnection):
    channels = []
    for chan in self.subscription:
        # Build subscription messages
        for pair in self.subscription[chan]:
            channels.append(self.build_subscription(chan, pair))
    
    msg = {"op": "subscribe", "args": channels}
    await connection.write(json.dumps(msg))
```

The subscription message format varies by exchange but typically specifies the channels and symbols to subscribe to.

Sources: [cryptofeed/exchanges/okx.py:438-448]()

## 5. Error Handling and Reconnection

Cryptofeed implements robust error handling and reconnection strategies to maintain consistent data flows even in the presence of network issues.

### 5.1 Reconnection Strategy

When a connection fails, the `ConnectionHandler` implements an exponential backoff strategy:

```python
except (ConnectionClosed, ConnectionAbortedError, ConnectionResetError) as e:
    LOG.warning("%s: encountered connection issue %s - reconnecting in %.1f seconds...", 
                self.conn.uuid, str(e), delay)
    await asyncio.sleep(delay)
    retries += 1
    delay *= 2
```

Key aspects of the reconnection strategy:
- Exponential backoff (delay doubles after each failed attempt)
- Configurable number of maximum retries (`retries` parameter)
- Detailed logging of connection issues

Sources: [cryptofeed/connection_handler.py:66-85]()

### 5.2 Connection Monitoring

Active connections are monitored for timeouts by the `_watcher` method:

```python
async def _watcher(self):
    while self.conn.is_open and self.running:
        if self.conn.last_message:
            if time.time() - self.conn.last_message > self.timeout:
                LOG.warning("%s: received no messages within timeout, restarting connection", 
                           self.conn.uuid)
                await self.conn.close()
                break
        await asyncio.sleep(self.timeout_interval)
```

If no messages are received within the configured timeout period, the connection is considered stale and is automatically restarted.

Sources: [cryptofeed/connection_handler.py:41-48]()

## 6. Book Validation and Data Integrity

In addition to connection management, Cryptofeed implements mechanisms to ensure data integrity, particularly for orderbook data.

### 6.1 Sequence Numbers and Checksums

Many exchanges provide sequence numbers or checksums to validate that orderbook updates are properly applied:

- **Sequence numbers**: Allow detection of missing messages
- **Checksums**: Allow validation that the orderbook state is correct

```
| Exchange      | Checksum      | Sequence Numbers | Snapshots only | Other |
| ------------- |:-------------:| :---------------:|:--------------:|:------:
| AscendEX      |               | x                |                |       |
| Bequant       |               | x                |                |       |
| Bitfinex      |               | x                |                |       |
| Binance       |               |   x              |                |       |
| Coinbase      |               |  x <sup>1</sup>  |                |       |
| Kraken        |    x          |                  |                |       |
| OKX           |  x            |                  |                |       |
```

Sources: [docs/book_validation.md:1-54]()

### 6.2 Processing Real-Time Data

Once a connection is established, data flows through the system in the following way:

```mermaid
flowchart LR
    Exchange["Exchange API"] --> WSConn["WSAsyncConn"]
    WSConn --> ConnHandler["ConnectionHandler"]
    ConnHandler --> MessageHandler["message_handler()"]
    MessageHandler --> Callbacks["Callbacks"]
    Callbacks --> RawCB["Raw Callbacks"]
    Callbacks --> BackendCB["Backend Callbacks"]
    BackendCB --> Storage["Storage Backends"]
    
    subgraph "Storage Options"
        Redis["Redis"]
        Kafka["Kafka"]
        Postgres["PostgreSQL"]
        ZMQ["ZeroMQ"]
        Influx["InfluxDB"]
        Others["Others..."]
    end
    
    Storage --- Redis
    Storage --- Kafka
    Storage --- Postgres
    Storage --- ZMQ
    Storage --- Influx
    Storage --- Others
```

Sources: [cryptofeed/connection_handler.py:93-111](), [docs/callbacks.md:1-54]()

## 7. Working with Connections

### 7.1 Connection Configuration

Connections are configured at the exchange level through `websocket_endpoints` and `rest_endpoints`:

```python
websocket_endpoints = [
    WebsocketEndpoint('wss://ws.okx.com:8443/ws/v5/public', 
                     channel_filter=(websocket_channels[L2_BOOK], websocket_channels[TRADES]), 
                     options={'compression': None})
]

rest_endpoints = [
    RestEndpoint('https://www.okx.com', 
                routes=Routes(['/api/v5/public/instruments?instType=SPOT']))
]
```

Key configuration options include:
- Connection URLs
- Connection options (compression, ping intervals)
- Channel filters
- REST API routes

Sources: [cryptofeed/exchanges/okx.py:44-48](), [cryptofeed/connection.py:354-392](), [cryptofeed/connection.py:408-419]()

### 7.2 Advanced Connection Parameters

WebSocket connections support advanced parameters through the `WebsocketEndpoint` class:

| Parameter | Description |
|-----------|-------------|
| `address` | The WebSocket URL |
| `sandbox` | Optional sandbox URL for testing |
| `instrument_filter` | Filter for specific instrument types |
| `channel_filter` | Filter for specific data channels |
| `limit` | Optional message rate limit |
| `options` | WebSocket options (ping_interval, ping_timeout, max_size) |
| `authentication` | Whether authentication is required |

Sources: [cryptofeed/connection.py:354-368]()

## Summary

Cryptofeed's connection management system provides a robust foundation for reliable market data collection. Key features include:

1. Support for both WebSocket and HTTP connections
2. Automatic reconnection with exponential backoff
3. Connection health monitoring and timeout detection
4. Built-in authentication mechanisms for private data
5. Data validation through sequence numbers and checksums

This architecture enables Cryptofeed to maintain stable connections to multiple exchanges simultaneously, providing reliable access to real-time cryptocurrency market data.

---

# Page: Data Types and Structures

# Data Types and Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cryptofeed/backends/aggregate.py](cryptofeed/backends/aggregate.py)
- [cryptofeed/symbols.py](cryptofeed/symbols.py)
- [cryptofeed/types.pyx](cryptofeed/types.pyx)
- [docs/auth_channels.md](docs/auth_channels.md)
- [docs/book_validation.md](docs/book_validation.md)
- [docs/callbacks.md](docs/callbacks.md)
- [examples/demo_bequant_bitcoincom_hitbtc.py](examples/demo_bequant_bitcoincom_hitbtc.py)
- [examples/demo_binance_delivery.py](examples/demo_binance_delivery.py)
- [examples/demo_custom_agg.py](examples/demo_custom_agg.py)
- [examples/demo_ohlcv.py](examples/demo_ohlcv.py)
- [examples/demo_renko.py](examples/demo_renko.py)
- [examples/demo_throttle.py](examples/demo_throttle.py)
- [tests/unit/test_serialization.py](tests/unit/test_serialization.py)

</details>



## Purpose and Scope

This document provides detailed information about the core data types and structures used throughout Cryptofeed for representing market data and trading information. These data types form the foundation of data processing in Cryptofeed, defining how market events like trades, order books, tickers, and more are represented and handled. For information about callbacks that process these data types, see [Data Callbacks and Processing](#4).

## Overview of Data Types

Cryptofeed normalizes data from different exchanges into a consistent set of standardized data types. These types are primarily implemented as Cython classes for performance optimization while maintaining a clean API.

```mermaid
classDiagram
    class "Base Data Type" {
        +exchange: str
        +symbol: str
        +timestamp: float
        +to_dict()
        +from_dict()
    }
    
    "Base Data Type" <|-- "Market Data Types"
    "Base Data Type" <|-- "Account Data Types"
    
    class "Market Data Types" {
    }
    
    class "Account Data Types" {
    }
    
    "Market Data Types" <|-- Trade
    "Market Data Types" <|-- Ticker
    "Market Data Types" <|-- OrderBook
    "Market Data Types" <|-- L1Book
    "Market Data Types" <|-- Funding
    "Market Data Types" <|-- Liquidation
    "Market Data Types" <|-- Candle
    "Market Data Types" <|-- OpenInterest
    "Market Data Types" <|-- Index
    
    "Account Data Types" <|-- Order
    "Account Data Types" <|-- OrderInfo
    "Account Data Types" <|-- Balance
    "Account Data Types" <|-- Transaction
    "Account Data Types" <|-- Fill
    "Account Data Types" <|-- Position
```

Sources: [cryptofeed/types.pyx:33-796]()

## Core Data Types

### Market Data Classes

#### Trade

The `Trade` class represents a trade execution in a market.

```python
Trade(exchange, symbol, side, amount, price, timestamp, id=None, type=None, raw=None)
```

**Key attributes**:
- `exchange`: Exchange where the trade occurred
- `symbol`: Trading symbol (e.g., "BTC-USD")
- `side`: Trade direction ("buy" or "sell")
- `amount`: Trade amount (Decimal)
- `price`: Trade price (Decimal)
- `timestamp`: Unix timestamp (float)
- `id`: Trade ID (string, optional)
- `type`: Trade type (string, optional)
- `raw`: Original raw data from the exchange (optional)

Sources: [cryptofeed/types.pyx:33-86]()

#### Ticker

The `Ticker` class represents the latest bid/ask price for a symbol.

```python
Ticker(exchange, symbol, bid, ask, timestamp, raw=None)
```

**Key attributes**:
- `exchange`: Exchange name
- `symbol`: Trading symbol
- `bid`: Best bid price (Decimal)
- `ask`: Best ask price (Decimal)
- `timestamp`: Unix timestamp (float)
- `raw`: Original raw data from the exchange (optional)

Sources: [cryptofeed/types.pyx:89-133]()

#### Order Book

The `OrderBook` class represents the full order book for a symbol.

```python
OrderBook(exchange, symbol, bids=None, asks=None, max_depth=0, truncate=False, checksum_format=None)
```

**Key attributes**:
- `exchange`: Exchange name
- `symbol`: Trading symbol
- `book`: Internal order book object storing the actual bids and asks
- `delta`: Changes to the order book since the last update
- `timestamp`: Unix timestamp (float)
- `sequence_number`: Used for validating order book integrity
- `checksum`: Used for validating order book integrity

Order books may include validation mechanisms like sequence numbers and checksums, which help ensure the accuracy of the book.

Sources: [cryptofeed/types.pyx:388-460](), [docs/book_validation.md:1-55]()

#### L1Book (Top of Book)

The `L1Book` class represents just the best bid and ask for a symbol.

```python
L1Book(exchange, symbol, bid_price, bid_size, ask_price, ask_size, timestamp, raw=None)
```

**Key attributes**:
- `exchange`: Exchange name
- `symbol`: Trading symbol
- `bid_price`: Best bid price (Decimal)
- `bid_size`: Best bid size (Decimal)
- `ask_price`: Best ask price (Decimal)
- `ask_size`: Best ask size (Decimal)
- `timestamp`: Unix timestamp (float)
- `raw`: Original raw data from the exchange (optional)

Sources: [cryptofeed/types.pyx:627-666]()

#### Funding

The `Funding` class represents funding rate data for perpetual contracts.

```python
Funding(exchange, symbol, mark_price, rate, next_funding_time, timestamp, predicted_rate=None, raw=None)
```

**Key attributes**:
- `exchange`: Exchange name
- `symbol`: Trading symbol
- `mark_price`: Mark price (Decimal)
- `rate`: Current funding rate (Decimal)
- `next_funding_time`: Timestamp of next funding (float)
- `predicted_rate`: Predicted future rate (Decimal, optional)
- `timestamp`: Unix timestamp (float)
- `raw`: Original raw data from the exchange (optional)

Sources: [cryptofeed/types.pyx:192-243]()

#### Liquidation

The `Liquidation` class represents liquidation events on futures/margin exchanges.

```python
Liquidation(exchange, symbol, side, quantity, price, id, status, timestamp, raw=None)
```

**Key attributes**:
- `exchange`: Exchange name
- `symbol`: Trading symbol
- `side`: Direction of the liquidated position
- `quantity`: Size of the liquidated position (Decimal)
- `price`: Liquidation price (Decimal)
- `id`: Liquidation ID
- `status`: Status of the liquidation
- `timestamp`: Unix timestamp (float)
- `raw`: Original raw data from the exchange (optional)

Sources: [cryptofeed/types.pyx:136-189]()

#### Candle

The `Candle` class represents OHLCV (Open, High, Low, Close, Volume) data.

```python
Candle(exchange, symbol, start, stop, interval, trades, open, close, high, low, volume, closed, timestamp, raw=None)
```

**Key attributes**:
- `exchange`: Exchange name
- `symbol`: Trading symbol
- `start`: Start time of the candle (float)
- `stop`: End time of the candle (float)
- `interval`: Candle interval (e.g., "1m", "5m", "1h")
- `trades`: Number of trades in the interval (integer)
- `open`: Opening price (Decimal)
- `close`: Closing price (Decimal)
- `high`: Highest price (Decimal)
- `low`: Lowest price (Decimal)
- `volume`: Trading volume (Decimal)
- `closed`: Whether the candle is complete
- `timestamp`: Unix timestamp (float)
- `raw`: Original raw data from the exchange (optional)

Sources: [cryptofeed/types.pyx:246-318]()

#### OpenInterest

The `OpenInterest` class represents the total open interest for a futures contract.

```python
OpenInterest(exchange, symbol, open_interest, timestamp, raw=None)
```

**Key attributes**:
- `exchange`: Exchange name
- `symbol`: Trading symbol
- `open_interest`: Total open contracts (Decimal)
- `timestamp`: Unix timestamp (float)
- `raw`: Original raw data from the exchange (optional)

Sources: [cryptofeed/types.pyx:354-385]()

#### Index

The `Index` class represents index price data.

```python
Index(exchange, symbol, price, timestamp, raw=None)
```

**Key attributes**:
- `exchange`: Exchange name
- `symbol`: Trading symbol
- `price`: Index price (Decimal)
- `timestamp`: Unix timestamp (float)
- `raw`: Original raw data from the exchange (optional)

Sources: [cryptofeed/types.pyx:321-351]()

### Account-Related Classes

The following classes are related to user accounts and trading activity. They are typically used with authenticated APIs.

#### Order

The `Order` class represents an order to be placed on an exchange.

```python
Order(symbol, client_order_id, side, type, price, amount, timestamp, account=None, exchange=None)
```

**Key attributes**:
- `symbol`: Trading symbol
- `client_order_id`: Client-assigned order ID
- `side`: Order side ("buy" or "sell")
- `type`: Order type (e.g., "limit", "market")
- `price`: Order price (Decimal)
- `amount`: Order amount (Decimal)
- `timestamp`: Unix timestamp (float)
- `account`: Account identifier (optional)
- `exchange`: Exchange name (optional)

Sources: [cryptofeed/types.pyx:462-516]()

#### OrderInfo

The `OrderInfo` class provides information about an existing order.

```python
OrderInfo(exchange, symbol, id, side, status, type, price, amount, remaining, timestamp, client_order_id=None, account=None, raw=None)
```

**Key attributes**:
- `exchange`: Exchange name
- `symbol`: Trading symbol
- `id`: Exchange-assigned order ID
- `client_order_id`: Client-assigned order ID (optional)
- `side`: Order side
- `status`: Order status (e.g., "open", "filled", "canceled")
- `type`: Order type
- `price`: Order price (Decimal)
- `amount`: Original order amount (Decimal)
- `remaining`: Remaining unfilled amount (Decimal)
- `account`: Account identifier (optional)
- `timestamp`: Unix timestamp (float)
- `raw`: Original raw data from the exchange (optional)

Sources: [cryptofeed/types.pyx:521-590]()

#### Balance

The `Balance` class represents an account balance for a specific currency.

```python
Balance(exchange, currency, balance, reserved, raw=None)
```

**Key attributes**:
- `exchange`: Exchange name
- `currency`: Currency code
- `balance`: Available balance (Decimal)
- `reserved`: Reserved/locked amount (Decimal)
- `raw`: Original raw data from the exchange (optional)

Sources: [cryptofeed/types.pyx:593-624]()

#### Transaction

The `Transaction` class represents a deposit or withdrawal transaction.

```python
Transaction(exchange, currency, type, status, amount, timestamp, raw=None)
```

**Key attributes**:
- `exchange`: Exchange name
- `currency`: Currency code
- `type`: Transaction type (e.g., "deposit", "withdrawal")
- `status`: Transaction status
- `amount`: Transaction amount (Decimal)
- `timestamp`: Unix timestamp (float)
- `raw`: Original raw data from the exchange (optional)

Sources: [cryptofeed/types.pyx:669-703]()

#### Fill

The `Fill` class represents a trade execution resulting from an order.

```python
Fill(exchange, symbol, side, amount, price, fee, id, order_id, type, liquidity, timestamp, account=None, raw=None)
```

**Key attributes**:
- `exchange`: Exchange name
- `symbol`: Trading symbol
- `side`: Fill side
- `amount`: Fill amount (Decimal)
- `price`: Fill price (Decimal)
- `fee`: Fee amount (Decimal)
- `id`: Fill ID
- `order_id`: Associated order ID
- `type`: Fill type
- `liquidity`: Whether the fill provided or took liquidity
- `account`: Account identifier (optional)
- `timestamp`: Unix timestamp (float)
- `raw`: Original raw data from the exchange (optional)

Sources: [cryptofeed/types.pyx:706-754]()

#### Position

The `Position` class represents a trading position.

```python
Position(exchange, symbol, position, entry_price, side, unrealised_pnl, timestamp, raw=None)
```

**Key attributes**:
- `exchange`: Exchange name
- `symbol`: Trading symbol
- `position`: Position size (Decimal)
- `entry_price`: Average entry price (Decimal)
- `side`: Position side
- `unrealised_pnl`: Unrealized profit/loss (Decimal)
- `timestamp`: Unix timestamp (float)
- `raw`: Original raw data from the exchange (optional)

Sources: [cryptofeed/types.pyx:757-796]()

## Symbol Structure

The `Symbol` class provides a standardized way to represent trading symbols across different exchanges.

```python
Symbol(base, quote, type=SPOT, strike_price=None, option_type=None, expiry_date=None, expiry_normalize=True)
```

**Key attributes**:
- `base`: Base currency (e.g., "BTC" in "BTC-USD")
- `quote`: Quote currency (e.g., "USD" in "BTC-USD")
- `type`: Symbol type (SPOT, FUTURES, OPTION, PERPETUAL, etc.)
- `strike_price`: For options, the strike price
- `option_type`: For options, CALL or PUT
- `expiry_date`: For futures/options, the expiration date

The `Symbol` class provides methods for normalizing symbols into a consistent format:
- Spot: `BASE-QUOTE` (e.g., "BTC-USD")
- Perpetual: `BASE-QUOTE-PERP` (e.g., "BTC-USD-PERP")
- Futures: `BASE-QUOTE-EXPIRY` (e.g., "BTC-USD-20231225")
- Options: `BASE-QUOTE-STRIKE-EXPIRY-TYPE` (e.g., "BTC-USD-25000-20231225-C")

```mermaid
classDiagram
    class Symbol {
        +base: str
        +quote: str
        +type: str
        +option_type: str
        +strike_price: float
        +expiry_date: str
        +normalized: str
        +date_format(date)
        +month_code(month)
    }
    
    class SYMBOL_TYPES {
        SPOT
        FUTURES
        OPTION
        PERPETUAL
        CURRENCY
        FX
    }
    
    class OPTION_TYPES {
        CALL
        PUT
    }
    
    Symbol --> SYMBOL_TYPES: uses
    Symbol --> OPTION_TYPES: uses for options
```

Sources: [cryptofeed/symbols.py:13-89]()

## Data Flow and Processing

Cryptofeed's data types flow through the system in a consistent way, from reception by exchange-specific feeds to delivery via callbacks.

```mermaid
flowchart TD
    Exchange["Exchange API"]
    Feed["Exchange Feed Class"]
    Parser["Message Parser"]
    DataType["Data Type Object\n(Trade, Ticker, etc.)"]
    Callback["User Callback"]
    Backend["Backend Callback\n(Redis, Kafka, etc.)"]
    
    Exchange -->|"Raw JSON/WebSocket data"| Feed
    Feed -->|"Raw messages"| Parser
    Parser -->|"Extracted data"| DataType
    DataType -->|"Normalized data"| Callback
    DataType -->|"Normalized data"| Backend
```

Sources: [docs/callbacks.md:1-54]()

### Serialization and Deserialization

All data types provide methods for serialization to and deserialization from dictionaries:

1. `to_dict(numeric_type=None, none_to=False)`: Converts the data type to a dictionary
   - `numeric_type`: Optional conversion function for numeric values (e.g., `str`, `float`)
   - `none_to`: If True, replaces None values with the specified value

2. `from_dict(data)`: Creates a data type instance from a dictionary

This allows for easy conversion to JSON, storage in databases, and transmission over networks.

Sources: [cryptofeed/types.pyx:59-70](), [tests/unit/test_serialization.py:1-136]()

### Data Aggregation

Cryptofeed includes utilities for aggregating raw data into higher-level structures:

```mermaid
classDiagram
    class AggregateCallback {
        +handler
        +__call__(data, receipt_timestamp)
    }
    
    AggregateCallback <|-- OHLCV
    AggregateCallback <|-- Throttle
    AggregateCallback <|-- RenkoFixed
    AggregateCallback <|-- CustomAggregate
    
    class OHLCV {
        +window: int
        +data: dict
        +_agg(symbol, amount, price)
    }
    
    class Throttle {
        +window: int
        +last_update: float
    }
    
    class RenkoFixed {
        +brick_size: int
        +data: dict
        +_agg(symbol, price)
    }
    
    class CustomAggregate {
        +window: int
        +aggregator: function
        +init: function
        +data: dict
    }
```

These aggregators can be used to:
- Convert trade data to OHLCV candles (`OHLCV`)
- Generate Renko charts (`RenkoFixed`)
- Throttle updates to reduce data flow (`Throttle`)
- Create custom aggregations (`CustomAggregate`)

Sources: [cryptofeed/backends/aggregate.py:13-169](), [examples/demo_ohlcv.py:1-26](), [examples/demo_renko.py:1-29](), [examples/demo_throttle.py:1-28](), [examples/demo_custom_agg.py:1-44]()

## Order Book Validation

Order books include validation mechanisms to ensure accuracy:

1. **Sequence Numbers**: Allow detection of missing messages
2. **Checksums**: Allow verification of order book state
3. **Cross-check**: Additional validation of book consistency

Different exchanges support different validation methods:

| Validation Method | Description | Supported By |
|-------------------|-------------|-------------|
| Sequence Numbers | Integer values that increment with each update | Binance, Coinbase, Deribit, etc. |
| Checksums | Hash values calculated from the order book state | Kraken, OKX, etc. |
| Snapshots Only | Full book snapshots instead of deltas | Bitstamp, Bybit, etc. |

These mechanisms help ensure the integrity of order book data, which is crucial for accurate market analysis and trading decisions.

Sources: [docs/book_validation.md:1-55](), [cryptofeed/types.pyx:388-460]()

## Authenticated Data Types

Some data types are specific to authenticated connections with exchanges:

| Exchange | Authenticated Channel | Data Types |
|----------|----------------------|------------|
| Gemini   | ORDER_INFO           | OrderInfo  |
| OKX/OKCOIN | ORDER_INFO        | OrderInfo  |
| Bequant, HitBTC | ORDER_INFO    | OrderInfo  |
| Bequant, HitBTC | BALANCE       | Balance    |
| Bequant, HitBTC | TRANSACTIONS  | Transaction|

These data types require API credentials with appropriate permissions to access.

Sources: [docs/auth_channels.md:1-13](), [examples/demo_bequant_bitcoincom_hitbtc.py:1-89](), [examples/demo_binance_delivery.py:1-82]()

## Common Features

All data types in Cryptofeed share common features:

1. **Consistent attributes**: `exchange`, `symbol`, and `timestamp` are present on most data types
2. **Decimal values**: All numeric values related to prices and amounts use `Decimal` for precision
3. **Raw data access**: Many data types include the original exchange data in the `raw` attribute
4. **Equality comparison**: All types implement `__eq__` and `__hash__` for use in collections
5. **String representation**: All types implement `__repr__` for debugging and logging

These consistent features make it easier to work with market data from different exchanges in a standardized way.

Sources: [cryptofeed/types.pyx:33-796]()

---

# Page: Exchange Integrations

# Exchange Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.md](CHANGES.md)
- [README.md](README.md)
- [cryptofeed/exchanges/ascendex.py](cryptofeed/exchanges/ascendex.py)
- [cryptofeed/exchanges/bequant.py](cryptofeed/exchanges/bequant.py)
- [cryptofeed/exchanges/binance.py](cryptofeed/exchanges/binance.py)
- [cryptofeed/exchanges/binance_delivery.py](cryptofeed/exchanges/binance_delivery.py)
- [cryptofeed/exchanges/binance_futures.py](cryptofeed/exchanges/binance_futures.py)
- [cryptofeed/exchanges/binance_us.py](cryptofeed/exchanges/binance_us.py)
- [cryptofeed/exchanges/bybit.py](cryptofeed/exchanges/bybit.py)
- [cryptofeed/exchanges/gateio.py](cryptofeed/exchanges/gateio.py)
- [cryptofeed/exchanges/hitbtc.py](cryptofeed/exchanges/hitbtc.py)
- [cryptofeed/exchanges/huobi.py](cryptofeed/exchanges/huobi.py)
- [cryptofeed/exchanges/kraken.py](cryptofeed/exchanges/kraken.py)
- [cryptofeed/exchanges/kucoin.py](cryptofeed/exchanges/kucoin.py)
- [cryptofeed/exchanges/phemex.py](cryptofeed/exchanges/phemex.py)
- [examples/demo_binance_authenticated.py](examples/demo_binance_authenticated.py)
- [setup.py](setup.py)

</details>



This page provides an overview of how Cryptofeed integrates with various cryptocurrency exchanges. Exchange integrations are a core component of Cryptofeed, allowing the library to normalize data from different exchanges into a consistent format that can be consumed by client applications. For information on specific exchange implementations, see the respective pages for [Binance Integration](#3.1), [OKX Integration](#3.2), and [Other Major Exchanges](#3.3). For details on working with exchange REST APIs, see [Working with Exchange REST APIs](#3.4).

## Exchange Integration Architecture

Cryptofeed uses an inheritance-based architecture for exchange implementations. All exchange classes inherit from a common `Feed` base class that provides the core functionality, while exchange-specific implementations handle the unique aspects of each exchange's API.

```mermaid
classDiagram
    class Feed {
        +id: str
        +websocket_endpoints: list
        +rest_endpoints: list
        +websocket_channels: dict
        +subscribe()
        +message_handler()
        +book_callback()
        +_reset()
    }
    
    class Binance {
        +id: "BINANCE"
        +websocket_endpoints
        +rest_endpoints
        +_trade()
        +_book()
        +_ticker()
        +_funding()
    }
    
    class BinanceFutures {
        +id: "BINANCE_FUTURES"
        +_account_update()
        +_order_update()
    }
    
    class Bybit {
        +id: "BYBIT"
        +_trade()
        +_book()
        +_liquidation()
        +_order()
    }
    
    class Kraken {
        +id: "KRAKEN"
        +_trade()
        +_book()
        +_candle()
    }
    
    Feed <|-- Binance
    Feed <|-- Bybit
    Feed <|-- Kraken
    Feed <|-- OtherExchanges
    Binance <|-- BinanceFutures
    Binance <|-- BinanceDelivery
    Binance <|-- BinanceUS
```

Sources: [cryptofeed/exchanges/binance.py:30-542](cryptofeed/exchanges/binance.py:30-542), [cryptofeed/exchanges/binance_futures.py:22-274](cryptofeed/exchanges/binance_futures.py:22-274), [cryptofeed/exchanges/binance_delivery.py:22-229](cryptofeed/exchanges/binance_delivery.py:22-229), [cryptofeed/exchanges/bybit.py:27-619](cryptofeed/exchanges/bybit.py:27-619)

## Common Exchange Components

Each exchange implementation in Cryptofeed shares several common components:

| Component | Description | Example |
|-----------|-------------|---------|
| Exchange ID | A unique identifier for the exchange | `BINANCE`, `BYBIT`, `KRAKEN` |
| Websocket Endpoints | Connection endpoints for real-time data | `wss://stream.binance.com:9443` |
| REST Endpoints | HTTP endpoints for supplementary data | `https://api.binance.com` |
| Channel Mapping | Maps standardized channel names to exchange-specific channels | `L2_BOOK: 'depth'` |
| Message Handlers | Methods to process exchange-specific messages | `_trade()`, `_book()`, `_ticker()` |
| Symbol Normalization | Convert exchange symbols to standardized format | `BTC-USDT` |

Sources: [cryptofeed/exchanges/binance.py:30-46](cryptofeed/exchanges/binance.py:30-46), [cryptofeed/exchanges/bybit.py:27-51](cryptofeed/exchanges/bybit.py:27-51), [cryptofeed/exchanges/kraken.py:26-40](cryptofeed/exchanges/kraken.py:26-40)

## Exchange Data Flow

The following diagram illustrates how data flows through the Cryptofeed exchange integration layer:

```mermaid
flowchart TD
    Exchange["Exchange WebSocket API"] -->|Raw Messages| MessageHandler["message_handler()"]
    MessageHandler -->|Parse Message Type| Router{"Message Type Router"}
    Router -->|Book Update| BookHandler["_book()"]
    Router -->|Trade| TradeHandler["_trade()"]
    Router -->|Ticker| TickerHandler["_ticker()"]
    Router -->|Funding| FundingHandler["_funding()"]
    Router -->|Candles| CandleHandler["_candle()"]
    Router -->|Liquidations| LiquidationHandler["_liquidations()"]
    BookHandler -->|Create OrderBook Object| NormalizedData["Normalized Data Objects"]
    TradeHandler -->|Create Trade Object| NormalizedData
    TickerHandler -->|Create Ticker Object| NormalizedData
    FundingHandler -->|Create Funding Object| NormalizedData
    CandleHandler -->|Create Candle Object| NormalizedData
    LiquidationHandler -->|Create Liquidation Object| NormalizedData
    NormalizedData -->|Invoke| Callbacks["User Callbacks"]
```

Sources: [cryptofeed/exchanges/binance.py:171-252](cryptofeed/exchanges/binance.py:171-252), [cryptofeed/exchanges/binance.py:498-530](cryptofeed/exchanges/binance.py:498-530), [cryptofeed/exchanges/bybit.py:295-345](cryptofeed/exchanges/bybit.py:295-345)

## Supported Exchanges

Cryptofeed supports a wide range of cryptocurrency exchanges. Here is a list of major supported exchanges:

| Exchange | Spot | Futures | Perpetual | Authenticated Channels |
|----------|------|---------|-----------|------------------------|
| Binance | ✓ | ✓ | ✓ | ✓ |
| BinanceUS | ✓ | | | ✓ |
| Bybit | ✓ | ✓ | ✓ | ✓ |
| Kraken | ✓ | ✓ | ✓ | ✓ |
| OKX | ✓ | ✓ | ✓ | ✓ |
| Coinbase | ✓ | | | ✓ |
| Bitfinex | ✓ | | ✓ | ✓ |
| dYdX | ✓ | | ✓ | ✓ |
| Huobi | ✓ | ✓ | ✓ | |
| KuCoin | ✓ | | | ✓ |
| Bequant | ✓ | | | ✓ |
| HitBTC | ✓ | | | ✓ |
| AscendEX | ✓ | ✓ | | |
| Phemex | ✓ | | ✓ | ✓ |
| Gate.io | ✓ | ✓ | | |

Sources: [README.md:9-49](README.md:9-49), [setup.py:56-61](setup.py:56-61)

## Common Exchange Features

Most exchanges support a standard set of data channels:

| Channel | Description | Example Message Handler |
|---------|-------------|-------------------------|
| L2_BOOK | Order book data with price levels | `_book()` |
| TRADES | Trade execution data | `_trade()` |
| TICKER | Current price information | `_ticker()` |
| FUNDING | Funding rate data for perpetuals | `_funding()` |
| CANDLES | OHLCV candlestick data | `_candle()` |
| LIQUIDATIONS | Liquidation events | `_liquidations()` |
| BALANCES | Account balance information | `_account_update()` |
| ORDER_INFO | Order status updates | `_order_update()` |

Sources: [cryptofeed/exchanges/binance.py:39-46](cryptofeed/exchanges/binance.py:39-46), [cryptofeed/exchanges/bybit.py:29-38](cryptofeed/exchanges/bybit.py:29-38)

## Exchange Implementation Details

### Configuration and Initialization

Exchange classes are initialized with several key parameters:

```python
def __init__(self, 
             symbols=None,            # Trading pairs to subscribe to
             channels=None,           # Data channels to subscribe to
             callbacks=None,          # Callback functions for data handling
             depth=None,              # Orderbook depth
             max_depth=None,          # Maximum depth to maintain
             timeout=5,               # Connection timeout in seconds
             config=None,             # Configuration object or path
             **kwargs):               # Exchange-specific parameters
```

Many exchanges support additional parameters:
- `candle_interval` - Timeframe for candle data
- `candle_closed_only` - Only return completed candles
- `sandbox` - Use testnet/sandbox environments

Sources: [cryptofeed/exchanges/binance.py:77-88](cryptofeed/exchanges/binance.py:77-88), [cryptofeed/exchanges/bybit.py:65-121](cryptofeed/exchanges/bybit.py:65-121)

### Symbol Normalization

Exchange implementations convert exchange-specific symbol formats to a standardized format:

```python
@classmethod
def _parse_symbol_data(cls, data: dict) -> Tuple[Dict, Dict]:
    ret = {}
    info = defaultdict(dict)
    for symbol in data['symbols']:
        # Symbol parsing logic
        s = Symbol(symbol['baseAsset'], symbol['quoteAsset'], type=stype, expiry_date=expiration)
        ret[s.normalized] = symbol['symbol']
        info['tick_size'][s.normalized] = symbol['filters'][0]['tickSize']
        info['instrument_type'][s.normalized] = stype
    return ret, info
```

This allows users to work with consistent symbol representations regardless of exchange.

Sources: [cryptofeed/exchanges/binance.py:54-75](cryptofeed/exchanges/binance.py:54-75), [cryptofeed/exchanges/bybit.py:74-120](cryptofeed/exchanges/bybit.py:74-120)

### Message Handling

Each exchange implements a `message_handler` method that processes incoming websocket messages:

```python
async def message_handler(self, msg: str, conn, timestamp: float):
    msg = json.loads(msg, parse_float=Decimal)
    
    # Route message to appropriate handler based on type
    if 'e' in msg:
        if msg['e'] == 'depthUpdate':
            await self._book(msg, pair, timestamp)
        elif msg['e'] == 'aggTrade':
            await self._trade(msg, timestamp)
        # Additional message types
    # Handle other message formats
```

Sources: [cryptofeed/exchanges/binance.py:498-530](cryptofeed/exchanges/binance.py:498-530), [cryptofeed/exchanges/bybit.py:212-249](cryptofeed/exchanges/bybit.py:212-249)

### Order Book Management

Order book updates require careful handling to maintain consistency:

1. Fetch initial snapshot from REST API
2. Track sequence numbers to ensure no updates are missed
3. Apply deltas to maintain the book state
4. Handle re-synchronization if updates are missed

```python
async def _book(self, msg: dict, pair: str, timestamp: float):
    # Check if we need to get an initial snapshot
    if pair not in self._l2_book:
        await self._snapshot(pair)
    
    # Validate sequence number
    skip_update = self._check_update_id(pair, msg)
    if skip_update:
        return
    
    # Process updates
    delta = {BID: [], ASK: []}
    for s, side in (('b', BID), ('a', ASK)):
        for update in msg[s]:
            price = Decimal(update[0])
            amount = Decimal(update[1])
            delta[side].append((price, amount))
            
            if amount == 0:
                if price in self._l2_book[pair].book[side]:
                    del self._l2_book[pair].book[side][price]
            else:
                self._l2_book[pair].book[side][price] = amount
    
    # Invoke callback with updated book
    await self.book_callback(L2_BOOK, self._l2_book[pair], timestamp, delta=delta, raw=msg)
```

Sources: [cryptofeed/exchanges/binance.py:274-337](cryptofeed/exchanges/binance.py:274-337), [cryptofeed/exchanges/bybit.py:336-405](cryptofeed/exchanges/bybit.py:336-405)

### Authentication

Exchanges that support private data channels (BALANCES, ORDER_INFO, etc.) require authentication:

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant Feed as "Feed Instance"
    participant Exchange as "Exchange API"
    
    App->>Feed: Create with API key & secret
    Feed->>Exchange: Generate auth token
    Exchange->>Feed: Return token
    Feed->>Exchange: Connect with token
    Exchange->>Feed: Private channel data
    Feed->>App: Callback with normalized data
    
    loop Token Refresh
        Feed->>Exchange: Refresh token periodically
        Exchange->>Feed: Return new token
    end
```

Sources: [cryptofeed/exchanges/binance.py:151-169](cryptofeed/exchanges/binance.py:151-169), [cryptofeed/exchanges/bybit.py:607-618](cryptofeed/exchanges/bybit.py:607-618)

## Exchange-Specific Considerations

Different exchanges have unique characteristics that require special handling:

### Binance
- Connection limits (200 pairs per connection)
- Multiple exchange variants (Spot, Futures, Delivery, US)
- Websocket streams combined with stream name prefixes

Sources: [cryptofeed/exchanges/binance.py:90-146](cryptofeed/exchanges/binance.py:90-146), [cryptofeed/exchanges/binance_futures.py:22-59](cryptofeed/exchanges/binance_futures.py:22-59)

### Bybit
- Different endpoints for different markets (linear, spot)
- Ticker data provides combined information for multiple channels
- Tickers store snapshots and update with deltas

Sources: [cryptofeed/exchanges/bybit.py:41-44](cryptofeed/exchanges/bybit.py:41-44), [cryptofeed/exchanges/bybit.py:445-496](cryptofeed/exchanges/bybit.py:445-496)

### KuCoin
- Requires a REST call to obtain a websocket token
- Maximum of 300 symbols per connection and 100 per subscription

Sources: [cryptofeed/exchanges/kucoin.py:58-66](cryptofeed/exchanges/kucoin.py:58-66), [cryptofeed/exchanges/kucoin.py:284-291](cryptofeed/exchanges/kucoin.py:284-291)

### Kraken
- Supports checksum validation for order books
- Uses channel name from message for routing

Sources: [cryptofeed/exchanges/kraken.py:159-161](cryptofeed/exchanges/kraken.py:159-161), [cryptofeed/exchanges/kraken.py:199-224](cryptofeed/exchanges/kraken.py:199-224)

## Common Integration Patterns

Several patterns are common across exchange implementations:

### 1. Exchange and Channel Mapping

Standard channel types (TRADES, L2_BOOK, etc.) are mapped to exchange-specific channel names:

```python
websocket_channels = {
    L2_BOOK: 'depth',
    TRADES: 'trade',
    TICKER: 'ticker',
    CANDLES: 'kline',
    FUNDING: 'funding',
    LIQUIDATIONS: 'liquidation'
}
```

Sources: [cryptofeed/exchanges/binance.py:39-46](cryptofeed/exchanges/binance.py:39-46), [cryptofeed/exchanges/bybit.py:29-38](cryptofeed/exchanges/bybit.py:29-38)

### 2. REST Fallbacks

Many exchanges use REST API calls to supplement websocket data:
- Initial order book snapshots
- Symbol information
- Authentication tokens

Sources: [cryptofeed/exchanges/binance.py:274-290](cryptofeed/exchanges/binance.py:274-290), [cryptofeed/exchanges/kucoin.py:182-194](cryptofeed/exchanges/kucoin.py:182-194)

### 3. Connection Management

Exchanges implement connection management strategies:
- Reconnection on failure
- Rate limiting
- Multiple connections for large subscriptions
- Ping/pong heartbeats

Sources: [cryptofeed/exchanges/binance.py:90-146](cryptofeed/exchanges/binance.py:90-146), [cryptofeed/exchanges/binance.py:151-169](cryptofeed/exchanges/binance.py:151-169)

### 4. Data Normalization

All exchanges convert their native data formats to standardized Cryptofeed types:

```python
t = Trade(
    self.id,
    self.exchange_symbol_to_std_symbol(msg['s']),
    SELL if msg['m'] else BUY,
    Decimal(msg['q']),
    Decimal(msg['p']),
    self.timestamp_normalize(msg['T']),
    id=str(msg['a']),
    raw=msg
)
await self.callback(TRADES, t, timestamp)
```

Sources: [cryptofeed/exchanges/binance.py:187-195](cryptofeed/exchanges/binance.py:187-195), [cryptofeed/exchanges/bybit.py:324-334](cryptofeed/exchanges/bybit.py:324-334)

## Adding a New Exchange

To integrate a new exchange, you need to:

1. Create a new class that inherits from `Feed`
2. Define exchange ID, endpoints, and channel mappings
3. Implement `_parse_symbol_data` to handle symbol normalization
4. Create handlers for each supported data type (`_trade`, `_book`, etc.)
5. Implement `message_handler` to route messages to appropriate handlers
6. Implement `subscribe` to handle subscription logic

For authenticated channels, additional methods for authentication are required.

## Summary

Exchange integrations are a core component of Cryptofeed, allowing the library to normalize data from different exchanges into a consistent format. Each exchange implementation handles the unique aspects of that exchange's API while presenting a standard interface to the rest of the system.

By abstracting away exchange-specific details, Cryptofeed provides a unified interface for consuming cryptocurrency market data, making it easier to build applications that work with multiple exchanges.

Sources: [cryptofeed/exchanges/binance.py](cryptofeed/exchanges/binance.py), [cryptofeed/exchanges/bybit.py](cryptofeed/exchanges/bybit.py), [cryptofeed/exchanges/kraken.py](cryptofeed/exchanges/kraken.py), [cryptofeed/exchanges/kucoin.py](cryptofeed/exchanges/kucoin.py), [README.md](README.md)

---

# Page: Binance Integration

# Binance Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cryptofeed/exchanges/ascendex.py](cryptofeed/exchanges/ascendex.py)
- [cryptofeed/exchanges/binance.py](cryptofeed/exchanges/binance.py)
- [cryptofeed/exchanges/binance_delivery.py](cryptofeed/exchanges/binance_delivery.py)
- [cryptofeed/exchanges/binance_futures.py](cryptofeed/exchanges/binance_futures.py)
- [cryptofeed/exchanges/binance_us.py](cryptofeed/exchanges/binance_us.py)
- [cryptofeed/exchanges/mixins/binance_rest.py](cryptofeed/exchanges/mixins/binance_rest.py)
- [cryptofeed/exchanges/mixins/bitfinex_rest.py](cryptofeed/exchanges/mixins/bitfinex_rest.py)
- [cryptofeed/exchanges/mixins/bitmex_rest.py](cryptofeed/exchanges/mixins/bitmex_rest.py)
- [cryptofeed/exchanges/mixins/deribit_rest.py](cryptofeed/exchanges/mixins/deribit_rest.py)
- [cryptofeed/exchanges/mixins/dydx_rest.py](cryptofeed/exchanges/mixins/dydx_rest.py)
- [cryptofeed/exchanges/mixins/gemini_rest.py](cryptofeed/exchanges/mixins/gemini_rest.py)
- [cryptofeed/exchanges/mixins/kraken_rest.py](cryptofeed/exchanges/mixins/kraken_rest.py)
- [examples/demo_binance_authenticated.py](examples/demo_binance_authenticated.py)
- [examples/demo_check_trade_timestamps.py](examples/demo_check_trade_timestamps.py)
- [examples/demo_liquidations.py](examples/demo_liquidations.py)

</details>



This document covers the integration of Binance and its variants (Binance Futures, Binance Delivery, Binance US) within the Cryptofeed library. It explains the architecture, supported data types, subscription mechanisms, message handling, and authentication for Binance exchanges.

For general information about exchange integrations, see [Exchange Integrations](#3).

## Architecture Overview

The Binance integration in Cryptofeed follows a hierarchical class structure where the base `Binance` class implements core functionality, while variant-specific classes extend it to handle their particular requirements.

### Class Hierarchy

```mermaid
classDiagram
    class Feed {
        +id: str
        +websocket_endpoints
        +rest_endpoints
        +subscribe()
        +message_handler()
    }
    
    class BinanceRestMixin {
        +api: str
        +rest_channels
        +_request()
        +trades()
        +candles()
        +place_order()
    }
    
    class BinanceFuturesRestMixin {
        +api: str
        +balances()
        +positions()
    }
    
    class BinanceDeliveryRestMixin {
        +api: str
        +balances()
        +positions()
    }
    
    class BinanceUSRestMixin {
        +api: str
    }
    
    class Binance {
        +id: BINANCE
        +websocket_endpoints
        +rest_endpoints
        +_address()
        +_book()
        +_trade()
        +_ticker()
        +_funding()
        +message_handler()
    }
    
    class BinanceFutures {
        +id: BINANCE_FUTURES
        +websocket_endpoints
        +rest_endpoints
        +_open_interest()
        +_account_update()
    }
    
    class BinanceDelivery {
        +id: BINANCE_DELIVERY
        +websocket_endpoints
        +rest_endpoints
        +_account_update()
    }
    
    class BinanceUS {
        +id: BINANCE_US
        +websocket_endpoints
        +rest_endpoints
    }
    
    Feed <|-- Binance
    Binance <|-- BinanceFutures
    Binance <|-- BinanceDelivery
    Binance <|-- BinanceUS
    
    BinanceRestMixin <-- Binance
    BinanceFuturesRestMixin <-- BinanceFutures
    BinanceDeliveryRestMixin <-- BinanceDelivery
    BinanceUSRestMixin <-- BinanceUS
```

Sources: [cryptofeed/exchanges/binance.py:30-46](), [cryptofeed/exchanges/binance_futures.py:22-35](), [cryptofeed/exchanges/binance_delivery.py:22-37](), [cryptofeed/exchanges/binance_us.py:18-21](), [cryptofeed/exchanges/mixins/binance_rest.py:25-37]()

### Endpoints Configuration

Each Binance variant has specific WebSocket and REST endpoints:

| Exchange Variant | WebSocket Endpoint | REST Endpoint | Main Purpose |
|------------------|-------------------|---------------|--------------|
| Binance | wss://stream.binance.com:9443 | https://api.binance.com | Spot trading |
| Binance Futures | wss://fstream.binance.com | https://fapi.binance.com | USD-M Futures trading |
| Binance Delivery | wss://dstream.binance.com | https://dapi.binance.com | Coin-M Futures trading |
| Binance US | wss://stream.binance.us:9443 | https://api.binance.us | US-based spot trading |

Sources: [cryptofeed/exchanges/binance.py:31-33](), [cryptofeed/exchanges/binance_futures.py:23-25](), [cryptofeed/exchanges/binance_delivery.py:25-27](), [cryptofeed/exchanges/binance_us.py:19-21]()

## Supported Channels and Data Types

Binance integration supports various data channels through both WebSocket and REST:

### WebSocket Channels

```mermaid
graph TD
    subgraph "Binance WebSocket Channels"
        L2_BOOK["L2_BOOK (depth)"]
        TRADES["TRADES (aggTrade)"]
        TICKER["TICKER (bookTicker)"]
        CANDLES["CANDLES (kline_)"]
        BALANCES["BALANCES"]
        ORDER_INFO["ORDER_INFO"]
        FUNDING["FUNDING (markPrice)"]
        OPEN_INTEREST["OPEN_INTEREST (open_interest)"]
        LIQUIDATIONS["LIQUIDATIONS (forceOrder)"]
        POSITIONS["POSITIONS"]
    end
    
    subgraph "Binance Class"
        B_CHANNELS["websocket_channels"]
    end
    
    subgraph "BinanceFutures/Delivery Class"
        BF_CHANNELS["websocket_channels (extended)"]
    end
    
    B_CHANNELS --- L2_BOOK
    B_CHANNELS --- TRADES
    B_CHANNELS --- TICKER
    B_CHANNELS --- CANDLES
    B_CHANNELS --- BALANCES
    B_CHANNELS --- ORDER_INFO
    
    BF_CHANNELS --- FUNDING
    BF_CHANNELS --- OPEN_INTEREST
    BF_CHANNELS --- LIQUIDATIONS
    BF_CHANNELS --- POSITIONS
```

Sources: [cryptofeed/exchanges/binance.py:39-46](), [cryptofeed/exchanges/binance_futures.py:29-35](), [cryptofeed/exchanges/binance_delivery.py:30-36]()

### Supported Data Types Summary

| Data Type | Binance | Binance Futures | Binance Delivery | Description |
|-----------|---------|----------------|-----------------|-------------|
| L2_BOOK | ✓ | ✓ | ✓ | Order book depth data |
| TRADES | ✓ | ✓ | ✓ | Trade execution data |
| TICKER | ✓ | ✓ | ✓ | Best bid/ask updates |
| CANDLES | ✓ | ✓ | ✓ | Candlestick/OHLCV data |
| FUNDING | ✗ | ✓ | ✓ | Funding rate information |
| LIQUIDATIONS | ✗ | ✓ | ✓ | Forced liquidation events |
| OPEN_INTEREST | ✗ | ✓ | ✓ | Open interest data |
| BALANCES* | ✓ | ✓ | ✓ | Account balance updates |
| ORDER_INFO* | ✓ | ✓ | ✓ | Order status updates |
| POSITIONS* | ✗ | ✓ | ✓ | Position information |

_* Requires authentication_

Sources: [cryptofeed/exchanges/binance.py:39-46](), [cryptofeed/exchanges/binance_futures.py:29-35](), [cryptofeed/exchanges/binance_delivery.py:30-36]()

## Subscription and Connection Management

### Address Construction

Binance uses a unique approach to WebSocket subscription where all subscriptions are encoded in the WebSocket connection URL. The `_address()` method in the Binance class constructs this URL:

```mermaid
flowchart TD
    A["_address() called"] --> B{"Requires\nauthentication?"}
    B -->|Yes| C["Add listen_key to URL"]
    B -->|No| D["Create base URL with '/stream?streams='"]
    C --> G["Return URL"]
    D --> E["Create subscription strings\ne.g. 'btcusdt@depth@100ms'"]
    E --> F{">200 subscriptions?"}
    F -->|Yes| H["Split into multiple\nconnections (200 max)"]
    F -->|No| I["Join all subscriptions\nwith '/'"]
    H --> G
    I --> G
```

Sources: [cryptofeed/exchanges/binance.py:90-145]()

The subscription process includes:
- Converting standard channel names to Binance-specific format
- Converting standard symbol names to Binance format
- Special handling for interval-specific channels (candles, order book depth)
- Managing the 200 subscription per connection limit

### Connection Types

Binance offers multiple connection options to accommodate different use cases:

1. **Public WebSocket** - No authentication required
2. **Private WebSocket** - Requires authentication with listen key
3. **REST polling** - Used for data not available via WebSocket (e.g., open interest)

Sources: [cryptofeed/exchanges/binance.py:532-541](), [cryptofeed/exchanges/binance_futures.py:56-62]()

## Message Handling and Data Processing

### Message Flow

```mermaid
sequenceDiagram
    participant Exchange as Binance Exchange
    participant Conn as WebSocket Connection
    participant Handler as message_handler()
    participant Processor as Data Processors (_trade, _book, etc.)
    participant Callback as User Callbacks
    
    Exchange->>Conn: Send message
    Conn->>Handler: Pass message & timestamp
    Handler->>Handler: Parse JSON
    
    alt Authenticated Stream Message
        Handler->>Processor: _account_update() or _order_update()
    else Public Stream Message
        Handler->>Handler: Extract pair and channel
        alt Trade message
            Handler->>Processor: _trade()
        else Book message
            Handler->>Processor: _book()
        else Ticker message
            Handler->>Processor: _ticker()
        else Funding message
            Handler->>Processor: _funding()
        else Candle message
            Handler->>Processor: _candle()
        else Liquidation message
            Handler->>Processor: _liquidations()
        end
    end
    
    Processor->>Processor: Normalize data
    Processor->>Callback: Invoke user callback
```

Sources: [cryptofeed/exchanges/binance.py:498-530](), [cryptofeed/exchanges/binance_futures.py:236-273](), [cryptofeed/exchanges/binance_delivery.py:192-224]()

### Order Book Management

Binance requires careful handling of order book data to maintain accuracy:

1. **Initial Snapshot** - Fetched via REST API
2. **Delta Updates** - Received via WebSocket
3. **Sequence Verification** - Using `lastUpdateId` and message sequence numbers

The implementation includes:
- Sequence number checking to detect missed messages
- Delta application to maintain the order book
- Automatic reset and re-snapshot if data integrity issues are detected

Sources: [cryptofeed/exchanges/binance.py:253-272](), [cryptofeed/exchanges/binance.py:274-289](), [cryptofeed/exchanges/binance.py:291-337]()

## Authentication and Private Data

### Authentication Process

```mermaid
flowchart TD
    A["FeedHandler.add_feed(Binance,\nrequires_authentication=True)"] --> B["Binance._address()"]
    B --> C["_generate_token()"]
    C --> D["Call REST API\n/api/v3/userDataStream"]
    D --> E["Get listenKey"]
    E --> F["Create WebSocket URL\nwith listenKey"]
    F --> G["Connect to WebSocket"]
    G --> H["_refresh_token() task\nruns every 30 minutes"]
    H --> I["PUT request to\n/api/v3/userDataStream"]
```

Sources: [cryptofeed/exchanges/binance.py:151-168](), [cryptofeed/exchanges/binance.py:100-114](), [cryptofeed/exchanges/binance.py:147-159]()

### Supported Private Data Channels

Private data channels provide real-time updates on account activity:

| Channel | Description | Available On |
|---------|-------------|--------------|
| BALANCES | Account balance updates | All Binance variants |
| ORDER_INFO | Order status changes | All Binance variants |
| POSITIONS | Position information | Futures and Delivery only |

Sources: [cryptofeed/exchanges/binance.py:422-444](), [cryptofeed/exchanges/binance.py:446-496](), [cryptofeed/exchanges/binance_futures.py:99-175](), [cryptofeed/exchanges/binance_delivery.py:53-128]()

## REST API Integration

Binance integration includes REST API support through mixing classes:

```mermaid
classDiagram
    class RestExchange {
        +http_conn
        +key_id
        +key_secret
        +_interval_normalize()
        +_datetime_normalize()
    }
    
    class BinanceRestMixin {
        +api: "https://api.binance.com/api/v3/"
        +rest_channels
        +order_options
        +_nonce()
        +_generate_signature()
        +_request()
        +trades()
        +candles()
        +place_order()
        +cancel_order()
        +balances()
    }
    
    class BinanceFuturesRestMixin {
        +api: "https://fapi.binance.com/fapi/v1/"
        +rest_channels
        +balances()
        +positions()
    }
    
    class BinanceDeliveryRestMixin {
        +api: "https://dapi.binance.com/dapi/v1/"
        +rest_channels
        +balances()
        +positions()
    }
    
    class BinanceUSRestMixin {
        +api: "https://api.binance.us/api/v3/"
        +rest_channels
    }
    
    RestExchange <|-- BinanceRestMixin
    BinanceRestMixin <|-- BinanceFuturesRestMixin
    BinanceRestMixin <|-- BinanceDeliveryRestMixin
    BinanceRestMixin <|-- BinanceUSRestMixin
```

Sources: [cryptofeed/exchanges/mixins/binance_rest.py:25-177](), [cryptofeed/exchanges/mixins/binance_rest.py:180-196](), [cryptofeed/exchanges/mixins/binance_rest.py:199-215](), [cryptofeed/exchanges/mixins/binance_rest.py:218-223]()

The REST API integration provides:
- Historical data access (trades, candles)
- Trading capabilities (place/cancel orders)
- Account information (balances, positions)
- Authentication via HMAC-SHA256 signatures

## Usage Examples

### Basic Usage (Public Data)

```python
from cryptofeed import FeedHandler
from cryptofeed.defines import L2_BOOK, TRADES, TICKER, CANDLES
from cryptofeed.exchanges import Binance

# Define callback functions
async def trade_callback(trade, receipt_timestamp):
    print(f"Trade: {trade}")

async def book_callback(book, receipt_timestamp):
    print(f"Book: {book}")

# Create and configure the feed handler
fh = FeedHandler()
fh.add_feed(Binance(
    symbols=['BTC-USDT', 'ETH-USDT'],
    channels=[TRADES, L2_BOOK, TICKER, CANDLES], 
    callbacks={
        TRADES: trade_callback,
        L2_BOOK: book_callback
    },
    candle_interval='1m',
    depth_interval='100ms'
))

# Start the feed handler
fh.run()
```

### Authenticated Usage (Private Data)

```python
from cryptofeed import FeedHandler
from cryptofeed.defines import BALANCES, ORDER_INFO, POSITIONS
from cryptofeed.exchanges import Binance, BinanceFutures

# Define callback functions
async def balance_callback(balance, receipt_timestamp):
    print(f"Balance: {balance}")

async def order_callback(order_info, receipt_timestamp):
    print(f"Order: {order_info}")

# Create and configure the feed handler
fh = FeedHandler()
fh.add_feed(Binance(
    # API credentials can be passed directly or via config file
    key_id="your_api_key",
    key_secret="your_api_secret",
    # For private data, leave symbols list empty
    subscription={BALANCES: [], ORDER_INFO: []},
    callbacks={
        BALANCES: balance_callback,
        ORDER_INFO: order_callback
    }
))

# Start the feed handler
fh.run()
```

Sources: [examples/demo_binance_authenticated.py:19-33]()

## Special Considerations

1. **Rate Limiting**
   - Binance enforces strict rate limits
   - The base `Binance` class has a `request_limit = 20` property

2. **Order Book Depth**
   - Valid depths are specified in `valid_depths` (varies by exchange variant)
   - Default depth intervals are specified in `valid_depth_intervals`

3. **Symbol Handling**
   - The `_parse_symbol_data` method handles conversion between standard symbols and Binance-specific symbols
   - Special handling for futures contracts (perpetual, quarterly)

4. **Sequence Number Validation**
   - Each variant implements its own `_check_update_id` method to verify order book sequence integrity
   - Different rules for spot vs. futures markets

Sources: [cryptofeed/exchanges/binance.py:35-38](), [cryptofeed/exchanges/binance_futures.py:27-28](), [cryptofeed/exchanges/binance_delivery.py:29-30](), [cryptofeed/exchanges/binance.py:54-75](), [cryptofeed/exchanges/binance.py:253-272](), [cryptofeed/exchanges/binance_futures.py:64-76]()

---

# Page: OKX Integration

# OKX Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cryptofeed/connection_handler.py](cryptofeed/connection_handler.py)
- [cryptofeed/exchanges/deribit.py](cryptofeed/exchanges/deribit.py)
- [cryptofeed/exchanges/huobi_dm.py](cryptofeed/exchanges/huobi_dm.py)
- [cryptofeed/exchanges/huobi_swap.py](cryptofeed/exchanges/huobi_swap.py)
- [cryptofeed/exchanges/kraken_futures.py](cryptofeed/exchanges/kraken_futures.py)
- [cryptofeed/exchanges/okcoin.py](cryptofeed/exchanges/okcoin.py)
- [cryptofeed/exchanges/okx.py](cryptofeed/exchanges/okx.py)
- [cryptofeed/symbols.py](cryptofeed/symbols.py)
- [requirements.txt](requirements.txt)
- [tools/book_depth_test.py](tools/book_depth_test.py)
- [tools/book_test.py](tools/book_test.py)
- [tools/check_raw_dump.py](tools/check_raw_dump.py)
- [tools/websockets_test.py](tools/websockets_test.py)

</details>



This document details the implementation and usage of the OKX (formerly OKEx) exchange integration within the Cryptofeed library. It covers the architecture, supported data types, configuration options, authentication mechanisms, and practical usage examples specific to the OKX exchange integration.

## 1. Overview

The OKX integration enables connectivity to OKX's WebSocket and REST API endpoints, normalizing exchange-specific data formats into Cryptofeed's standard types. The integration supports a wide range of market data including order books, trades, tickers, funding rates, and more.

Sources: [cryptofeed/exchanges/okx.py:30-49]()

## 2. Architecture and Class Structure

The OKX integration is implemented through the `OKX` class, which inherits from the base `Feed` class and includes the `OKXRestMixin` for REST API functionality.

```mermaid
classDiagram
    class Feed {
        +id: str
        +symbols()
        +connect()
        +subscribe()
        +message_handler()
    }
    
    class OKXRestMixin {
        +rest_api methods
    }
    
    class OKX {
        +id: OKX_str
        +valid_candle_intervals
        +websocket_channels
        +websocket_endpoints
        +rest_endpoints
        +request_limit
        +timestamp_normalize()
        +_parse_symbol_data()
        +message_handler()
        +subscribe()
        +_book()
        +_trade()
        +_ticker()
        +_funding()
        +_candle()
        +_open_interest()
        +_order()
        +_liquidations()
        +authenticate()
    }
    
    Feed <|-- OKX
    OKXRestMixin <|-- OKX
    
    class OKCoin {
        +id: OKCOIN
    }
    
    OKX <|-- OKCoin
```

Sources: [cryptofeed/exchanges/okx.py:30-510](), [cryptofeed/exchanges/okcoin.py:20-45]()

### 2.1 Endpoints and Channels

The OKX integration connects to two primary WebSocket endpoints:

- Public endpoint (`wss://ws.okx.com:8443/ws/v5/public`) for market data
- Private endpoint (`wss://ws.okx.com:8443/ws/v5/private`) for authenticated data like orders

```mermaid
graph TD
    subgraph "OKX Integration"
        A["OKX Class"] --> B["WebSocket Endpoints"]
        A --> C["REST Endpoints"]
        
        B --> D["Public WebSocket\nwss://ws.okx.com:8443/ws/v5/public"]
        B --> E["Private WebSocket\nwss://ws.okx.com:8443/ws/v5/private"]
        
        C --> F["REST API\nhttps://www.okx.com"]
        
        A --> G["Channels"]
        G --> H["books (L2_BOOK)"]
        G --> I["trades (TRADES)"]
        G --> J["tickers (TICKER)"]
        G --> K["funding-rate (FUNDING)"]
        G --> L["open-interest (OPEN_INTEREST)"]
        G --> M["orders (ORDER_INFO)"]
        G --> N["candle (CANDLES)"]
        G --> O["liquidations (LIQUIDATIONS)"]
    end
```

Sources: [cryptofeed/exchanges/okx.py:34-48]()

## 3. Symbol Handling

The OKX integration parses exchange symbols and converts them to standardized Cryptofeed symbols. It handles various instrument types including spot, futures, perpetual, and options.

### 3.1 Symbol Parsing

The `_parse_symbol_data` method parses exchange symbols and organizes them by type:

```mermaid
flowchart TD
    A["OKX Symbol"] --> B["Parse Symbol Data"]
    B --> C{"Determine\nInstrument Type"}
    
    C -->|"SPOT"| D["Create Symbol\nbase=baseCcy\nquote=quoteCcy"]
    C -->|"FUTURES"| E["Parse instId\nbase-quote-expiry"]
    C -->|"OPTION"| F["Parse instId\nbase-quote-expiry-strike-type"]
    C -->|"SWAP"| G["Convert to PERPETUAL\nbase-quote-swap"]
    
    D --> H["Standardized Symbol"]
    E --> H
    F --> H
    G --> H
    
    H --> I["symbol.normalized"]
```

Sources: [cryptofeed/exchanges/okx.py:56-85](), [cryptofeed/symbols.py:13-89]()

The method handles different instrument formats:
- SPOT: Base and quote currency identifiers
- FUTURES: Base, quote, and expiry date
- OPTION: Base, quote, expiry, strike price, and option type
- PERPETUAL (labeled as "swap" by OKX): Base and quote with "-SWAP" suffix

## 4. Data Processing

The OKX integration supports various data types through dedicated handler methods:

| Data Type | WebSocket Channel | Handler Method | Description |
|-----------|------------------|---------------|-------------|
| Order Books | books | `_book()` | L2 order book data |
| Trades | trades | `_trade()` | Trade execution data |
| Tickers | tickers | `_ticker()` | Price ticker data |
| Funding | funding-rate | `_funding()` | Funding rate updates |
| Open Interest | open-interest | `_open_interest()` | Open interest data |
| Liquidations | liquidations | `_liquidations()` | Liquidation data |
| Orders | orders | `_order()` | Order information |
| Candles | candle | `_candle()` | OHLCV candle data |

Sources: [cryptofeed/exchanges/okx.py:34-43](), [cryptofeed/exchanges/okx.py:140-400]()

### 4.1 Message Handling Flow

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant FH as "FeedHandler"
    participant OKX as "OKX Class"
    participant CH as "ConnectionHandler"
    participant WS as "WebSocket Connection"
    participant Exchange as "OKX Exchange"
    
    Client->>FH: add_feed(OKX(...))
    FH->>OKX: Initialize
    FH->>CH: Create ConnectionHandler
    
    Client->>FH: run()
    FH->>CH: start()
    CH->>WS: connect()
    WS->>Exchange: Establish connection
    
    CH->>OKX: authenticate()
    OKX->>WS: Send authentication
    
    CH->>OKX: subscribe()
    OKX->>WS: Send subscription
    WS->>Exchange: {"op": "subscribe", "args": [...]}
    
    loop Message Processing
        Exchange->>WS: Send message
        WS->>CH: Receive message
        CH->>OKX: message_handler(msg)
        
        alt Book Message
            OKX->>OKX: _book(msg)
            OKX->>Client: callback(L2_BOOK, data)
        else Trade Message
            OKX->>OKX: _trade(msg)
            OKX->>Client: callback(TRADES, data)
        else Ticker Message
            OKX->>OKX: _ticker(msg)
            OKX->>Client: callback(TICKER, data)
        else Funding Message
            OKX->>OKX: _funding(msg)
            OKX->>Client: callback(FUNDING, data)
        else Order Message
            OKX->>OKX: _order(msg)
            OKX->>Client: callback(ORDER_INFO, data)
        else Other Message Types
            OKX->>OKX: Appropriate handler
            OKX->>Client: callback(type, data)
        end
    end
```

Sources: [cryptofeed/exchanges/okx.py:405-436](), [cryptofeed/connection_handler.py:24-112]()

### 4.2 Order Book Processing

The order book processing handles both snapshots and incremental updates:

- Snapshot: Initializes a complete order book
- Update: Applies incremental changes to an existing order book

Order book messages include checksums for data validation to ensure data integrity.

Sources: [cryptofeed/exchanges/okx.py:274-306]()

### 4.3 Liquidations Processing

The `_liquidations` method polls the OKX REST API periodically to fetch liquidation data, since OKX doesn't provide this information through WebSockets.

Sources: [cryptofeed/exchanges/okx.py:87-131]()

## 5. Authentication and Subscription

### 5.1 Authentication

The OKX integration supports authentication for accessing private data channels like order information. Authentication requires:

- API Key (`key_id`)
- API Secret (`key_secret`)
- Passphrase (`key_passphrase`)

The authentication flow creates a signature based on a timestamp and the API secret.

```mermaid
flowchart TD
    A["Start Authentication"] --> B["Generate Server Timestamp"]
    B --> C["Create Signature\nHMAC-SHA256(timestamp + 'GET' + '/users/self/verify', secret)"]
    C --> D["Encode Signature with Base64"]
    D --> E["Create Login Payload with\nAPI Key, Passphrase, Timestamp, Signature"]
    E --> F["Send Authentication Message"]
```

Sources: [cryptofeed/exchanges/okx.py:450-509]()

### 5.2 Subscription

The subscription process creates subscription messages for each requested channel and symbol combination:

```python
{"op": "subscribe", "args": [
  {"channel": "books", "instId": "BTC-USDT"},
  {"channel": "trades", "instId": "ETH-USDT"}
]}
```

Different channel types require different subscription formats:

- Standard channels: `{"channel": channel, "instId": instrument_id}`
- Position/Order channels: Include `instType` parameter
- Candle channels: Include candle interval in channel name

Sources: [cryptofeed/exchanges/okx.py:438-449](), [cryptofeed/exchanges/okx.py:463-474]()

## 6. Special Considerations

### 6.1 Candle Intervals

OKX supports various candle intervals, which are mapped in the `valid_candle_intervals` and `candle_interval_map` class variables:

```
'1M', '1W', '1D', '12H', '6H', '4H', '2H', '1H', '30m', '15m', '5m', '3m', '1m'
```

Sources: [cryptofeed/exchanges/okx.py:32-33]()

### 6.2 Instrument Types

OKX uses slightly different terminology for instrument types compared to the standardized Cryptofeed types. The integration handles this conversion:

| OKX Term | Cryptofeed Term |
|----------|----------------|
| SPOT | SPOT |
| SWAP | PERPETUAL |
| FUTURES | FUTURES |
| OPTION | OPTION |

Sources: [cryptofeed/exchanges/okx.py:475-485]()

### 6.3 Error Handling

The integration includes error handling for:
- WebSocket connection issues
- Message parsing errors
- Order book checksum validation failures

```mermaid
flowchart TD
    A["Message Received"] --> B{"Parse JSON"}
    B -->|Success| C{"Determine\nMessage Type"}
    B -->|Failure| D["Log Error"]
    
    C -->|"Event Message"| E{"Check Event Type"}
    C -->|"Data Message"| F{"Parse Channel"}
    C -->|"Unknown"| G["Log Warning"]
    
    E -->|"Error"| H["Log Error"]
    E -->|"Subscribe"| I["Process Subscribe"]
    E -->|"Login"| J["Process Login"]
    E -->|"Other"| K["Log Warning"]
    
    F -->|"books"| L["Process Book"]
    F -->|"trades"| M["Process Trades"]
    F -->|"tickers"| N["Process Ticker"]
    F -->|"Other Channels"| O["Channel-specific\nProcessing"]
```

Sources: [cryptofeed/exchanges/okx.py:405-436]()

## 7. Usage Examples

### 7.1 Basic Usage

```python
from cryptofeed import FeedHandler
from cryptofeed.defines import L2_BOOK, TRADES, TICKER
from cryptofeed.exchanges import OKX

def main():
    f = FeedHandler()
    
    # Add OKX feed with multiple data channels
    f.add_feed(OKX(
        symbols=['BTC-USDT', 'ETH-USDT'],
        channels=[L2_BOOK, TRADES, TICKER],
        callbacks={
            L2_BOOK: book_callback,
            TRADES: trade_callback,
            TICKER: ticker_callback
        }
    ))
    
    f.run()
```

### 7.2 Authenticated Usage

```python
from cryptofeed import FeedHandler
from cryptofeed.defines import ORDER_INFO
from cryptofeed.exchanges import OKX

def main():
    f = FeedHandler()
    
    # Add OKX feed with authentication for order information
    f.add_feed(OKX(
        symbols=['BTC-USDT'],
        channels=[ORDER_INFO],
        callbacks={ORDER_INFO: order_callback},
        key_id='your_api_key',
        key_secret='your_api_secret',
        key_passphrase='your_passphrase'
    ))
    
    f.run()
```

## 8. Related Exchange Integrations

OKCoin is implemented as a subclass of OKX with different endpoints and slight modifications. If you're interested in other exchange integrations, see:

- [Binance Integration](#3.1)
- [Other Major Exchanges](#3.3)

Sources: [cryptofeed/exchanges/okcoin.py:20-45]()

---

# Page: Other Major Exchanges

# Other Major Exchanges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cryptofeed/config.py](cryptofeed/config.py)
- [cryptofeed/exchanges/bequant.py](cryptofeed/exchanges/bequant.py)
- [cryptofeed/exchanges/bitfinex.py](cryptofeed/exchanges/bitfinex.py)
- [cryptofeed/exchanges/bitflyer.py](cryptofeed/exchanges/bitflyer.py)
- [cryptofeed/exchanges/bithumb.py](cryptofeed/exchanges/bithumb.py)
- [cryptofeed/exchanges/bitstamp.py](cryptofeed/exchanges/bitstamp.py)
- [cryptofeed/exchanges/blockchain.py](cryptofeed/exchanges/blockchain.py)
- [cryptofeed/exchanges/bybit.py](cryptofeed/exchanges/bybit.py)
- [cryptofeed/exchanges/dydx.py](cryptofeed/exchanges/dydx.py)
- [cryptofeed/exchanges/exx.py](cryptofeed/exchanges/exx.py)
- [cryptofeed/exchanges/gateio.py](cryptofeed/exchanges/gateio.py)
- [cryptofeed/exchanges/gemini.py](cryptofeed/exchanges/gemini.py)
- [cryptofeed/exchanges/hitbtc.py](cryptofeed/exchanges/hitbtc.py)
- [cryptofeed/exchanges/huobi.py](cryptofeed/exchanges/huobi.py)
- [cryptofeed/exchanges/kraken.py](cryptofeed/exchanges/kraken.py)
- [cryptofeed/exchanges/kucoin.py](cryptofeed/exchanges/kucoin.py)
- [cryptofeed/exchanges/phemex.py](cryptofeed/exchanges/phemex.py)
- [cryptofeed/exchanges/probit.py](cryptofeed/exchanges/probit.py)
- [cryptofeed/exchanges/upbit.py](cryptofeed/exchanges/upbit.py)

</details>



This page documents the major cryptocurrency exchange integrations in Cryptofeed beyond the primary exchanges covered in dedicated pages. While [Binance Integration](3.1) and [OKX Integration](3.2) have their own documentation, this page covers other significant exchanges including Bybit, Kraken, Bitfinex, KuCoin, Huobi, Phemex, dYdX, Gemini, and others.

## Exchange Integration Architecture

All exchange implementations in Cryptofeed follow a common architecture pattern, inheriting from the `Feed` base class. This standardizes how exchange data is processed and normalized.

```mermaid
classDiagram
    class Feed {
        +id: str
        +websocket_endpoints: List
        +rest_endpoints: List
        +websocket_channels: Dict
        +subscribe()
        +message_handler()
        +_parse_symbol_data()
    }
    
    Feed <|-- Bybit
    Feed <|-- Kraken
    Feed <|-- KuCoin
    Feed <|-- Bitfinex
    Feed <|-- Huobi
    Feed <|-- Phemex
    Feed <|-- dYdX
    Feed <|-- Gemini
    Feed <|-- Bequant
    
    Bequant <|-- HitBTC
    
    Feed <|-- Bitstamp
    Feed <|-- Gateio
    Feed <|-- Upbit
    Feed <|-- Bithumb
    Feed <|-- Bitflyer
    Feed <|-- Probit
    
    class Bybit {
        +id = BYBIT
        +tickers: Dict
    }
    
    class Kraken {
        +id = KRAKEN
        +valid_depths: List
    }
    
    class Bitfinex {
        +id = BITFINEX
        +book_frequency: str
        +number_of_price_points: int
    }
    
    class KuCoin {
        +id = KUCOIN
        +generate_token()
    }
```

Sources: [cryptofeed/exchanges/bybit.py](cryptofeed/exchanges/bybit.py), [cryptofeed/exchanges/kraken.py](cryptofeed/exchanges/kraken.py), [cryptofeed/exchanges/bitfinex.py](cryptofeed/exchanges/bitfinex.py), [cryptofeed/exchanges/kucoin.py](cryptofeed/exchanges/kucoin.py)

## Exchange Configuration Structure

Each exchange implementation defines several key configuration points that establish how to connect to the exchange and map data channels:

```mermaid
graph TD
    Exchange["Exchange Class"] --> Endpoints["WebSocket & REST Endpoints"]
    Exchange --> Channels["Channel Mappings"]
    Exchange --> Config["Exchange Config"]
    Exchange --> Parser["Symbol Parser"]
    Exchange --> Handler["Message Handler"]
    
    Endpoints --> WSEndpoints["websocket_endpoints\n- Production URLs\n- Sandbox URLs\n- Connection Options"]
    Endpoints --> RESTEndpoints["rest_endpoints\n- URLs for Market Data\n- Symbol Information"]
    
    Channels --> ChannelMap["websocket_channels\n- Maps Standard to\n  Exchange Channels"]
    
    Config --> IntervalMap["candle_interval_map\n- Time Period Translations"]
    Config --> ValidVals["valid_candle_intervals\n- Supported Intervals"]
    
    Parser --> SymbolParse["_parse_symbol_data()\n- Exchange → Standard\n  Symbol Conversion"]
    
    Handler --> MsgHandler["message_handler()\n- Parse & Route Messages\n- Data Normalization"]
```

Sources: [cryptofeed/exchanges/bybit.py:26-50](cryptofeed/exchanges/bybit.py:26-50), [cryptofeed/exchanges/kraken.py:26-40](cryptofeed/exchanges/kraken.py:26-40), [cryptofeed/exchanges/phemex.py:25-38](cryptofeed/exchanges/phemex.py:25-38)

## Key Exchange Implementations

### Bybit

Bybit provides a comprehensive API supporting spot and perpetual futures markets with multiple data channels.

Key features:
- Supports spot, linear perpetual and futures contracts
- Real-time order book updates using sequence numbers
- Integrated ticker, trades, funding, and open interest data

The implementation handles Bybit's unique structure where spot and futures share the same symbol format but require different connection endpoints:

```python
websocket_endpoints = [
    WebsocketEndpoint('wss://stream.bybit.com/v5/public/linear', 
                     instrument_filter=('TYPE', (FUTURES, PERPETUAL)),
                     channel_filter=(...)),
    WebsocketEndpoint('wss://stream.bybit.com/v5/public/spot', 
                     instrument_filter=('TYPE', (SPOT)),
                     channel_filter=(...))
]
```

Sources: [cryptofeed/exchanges/bybit.py:41-45](cryptofeed/exchanges/bybit.py:41-45), [cryptofeed/exchanges/bybit.py:73-114](cryptofeed/exchanges/bybit.py:73-114)

### Kraken

Kraken's implementation includes support for both spot and futures markets with special handling for order book depth levels.

Key features:
- Checksum validation for order books
- Support for variable order book depths (10, 25, 100, 500, 1000)
- REST API support for historical data

Notable is Kraken's support for order book checksums for data integrity validation:

```python
if self.checksum_validation and 'c' in msg[0] and self._l2_book[pair].book.checksum() != int(msg[0]['c']):
    raise BadChecksum("Checksum validation on orderbook failed")
```

Sources: [cryptofeed/exchanges/kraken.py:33](cryptofeed/exchanges/kraken.py:33), [cryptofeed/exchanges/kraken.py:159-161](cryptofeed/exchanges/kraken.py:159-161)

### Bitfinex

Bitfinex offers extensive socket options and supports both L2 and L3 order books, with custom settings for precision and frequency.

Key features:
- Support for different order book precision levels
- Configurable update frequency
- Advanced authentication with sequence validation

Bitfinex allows fine-tuning the orderbook data through configuration parameters:

```python
def __init__(self, symbols=None, channels=None, subscription=None, 
             number_of_price_points: int = 100, book_frequency: str = 'F0', **kwargs):
    if number_of_price_points not in {1, 25, 100, 250}:
        raise ValueError("number_of_price_points should be one of 1, 25, 100, 250")
    if book_frequency not in {'F0', 'F1'}:
        raise ValueError("book_frequency should be one of F0, F1")
```

Sources: [cryptofeed/exchanges/bitfinex.py:101-107](cryptofeed/exchanges/bitfinex.py:101-107), [cryptofeed/exchanges/bitfinex.py:46-53](cryptofeed/exchanges/bitfinex.py:46-53)

### KuCoin

KuCoin has a unique connection mechanism that requires an initial REST request to receive a temporary connection token.

Key features:
- Dynamic WebSocket URL generation
- Order book snapshots with sequence number validation
- Custom timestamp normalization

KuCoin requires a dynamic token to establish a WebSocket connection:

```python
def __init__(self, **kwargs):
    address_info = self.http_sync.write('https://api.kucoin.com/api/v1/bullet-public', json=True)
    token = address_info['data']['token']
    address = address_info['data']['instanceServers'][0]['endpoint']
    address = f"{address}?token={token}"
    self.websocket_endpoints = [WebsocketEndpoint(address, options={'ping_interval': address_info['data']['instanceServers'][0]['pingInterval'] / 2000})]
```

Sources: [cryptofeed/exchanges/kucoin.py:58-66](cryptofeed/exchanges/kucoin.py:58-66)

### Phemex

Phemex has a price scaling mechanism that requires special handling for price normalization.

Key features:
- Custom price scaling for different symbols
- Limited connection capacity (5 connections with 20 subscriptions each)
- Support for both spot and perpetual contracts

Price normalization is handled through a scaling mechanism:

```python
price = Decimal(price) / Decimal(self.price_scale[symbol])
```

Sources: [cryptofeed/exchanges/phemex.py:30-31](cryptofeed/exchanges/phemex.py:30-31), [cryptofeed/exchanges/phemex.py:63](cryptofeed/exchanges/phemex.py:63), [cryptofeed/exchanges/phemex.py:106](cryptofeed/exchanges/phemex.py:106)

### dYdX

dYdX implementation supports decentralized derivatives trading with special handling for offset tracking.

Key features:
- Specialized order book update handling with offsets
- Support for both L2 and L3 order books
- REST API integration through mixins

Order book updates include offset tracking for efficient updates:

```python
async def _book(self, msg: dict, timestamp: float):
    # ...
    if msg['type'] == 'channel_data':
        updated = False
        offset = int(msg['contents']['offset'])
        for side, key in ((BID, 'bids'), (ASK, 'asks')):
            for data in msg['contents'][key]:
                # ...
                if price in self._offsets[pair] and offset < self._offsets[pair][price]:
                    continue
                updated = True
                self._offsets[pair][price] = offset
```

Sources: [cryptofeed/exchanges/dydx.py:53-71](cryptofeed/exchanges/dydx.py:53-71)

## Bequant/HitBTC Exchange Family

Bequant and HitBTC share the same implementation with HitBTC inheriting from Bequant, demonstrating Cryptofeed's object-oriented design to maximize code reuse.

```mermaid
classDiagram
    class Feed {
        +id
        +subscribe()
        +message_handler()
    }
    
    class Bequant {
        +id = BEQUANT
        +websocket_endpoints
        +rest_endpoints
        +_balances()
        +_ticker()
        +_trades()
        +_candles()
        +authenticate()
    }
    
    class HitBTC {
        +id = HITBTC
        +websocket_endpoints
        +rest_endpoints
    }
    
    Feed <|-- Bequant
    Bequant <|-- HitBTC
```

Sources: [cryptofeed/exchanges/bequant.py](cryptofeed/exchanges/bequant.py), [cryptofeed/exchanges/hitbtc.py](cryptofeed/exchanges/hitbtc.py)

## Data Processing Flow

All exchanges follow a common pattern for processing market data, though with exchange-specific implementations:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant FH as "FeedHandler"
    participant Exchange as "Exchange Class"
    participant Conn as "WebsocketConnection"
    participant API as "Exchange API"
    participant Callback as "User Callbacks"
    
    Client->>FH: add_feed(Exchange(pairs))
    Client->>FH: run()
    FH->>Exchange: subscribe()
    Exchange->>Conn: write(subscription_msg)
    Conn->>API: WebSocket Connect + Subscribe
    
    loop Message Processing
        API->>Conn: WebSocket Message
        Conn->>Exchange: message_handler(msg)
        Exchange->>Exchange: Parse Message
        Exchange->>Exchange: Parse into Standard Types
        alt Trade Message
            Exchange->>Callback: callback(TRADES, Trade)
        else Order Book Message
            Exchange->>Exchange: Update Order Book
            Exchange->>Callback: book_callback(L2_BOOK, OrderBook)
        else Ticker Message
            Exchange->>Callback: callback(TICKER, Ticker)
        else Candle Message
            Exchange->>Callback: callback(CANDLES, Candle)
        end
    end
```

Sources: [cryptofeed/exchanges/bybit.py:212-249](cryptofeed/exchanges/bybit.py:212-249), [cryptofeed/exchanges/kraken.py:199-224](cryptofeed/exchanges/kraken.py:199-224), [cryptofeed/exchanges/huobi.py:176-199](cryptofeed/exchanges/huobi.py:176-199)

## Authentication Mechanisms

Different exchanges implement authentication in various ways, but typically follow one of these patterns:

1. **HMAC-based authentication**:
   - Used by Bybit, Kraken, KuCoin, Phemex, Gemini and others
   - Involves creating signature using HMAC-SHA256/384/512 with API secret

2. **Token-based authentication**:
   - Used by KuCoin, Bequant/HitBTC
   - Requires obtaining a temporary token via REST API

3. **Header-based authentication**:
   - API key/secret passed in HTTP headers or WebSocket messages
   - Different formatting requirements per exchange

Example of HMAC-based authentication from Bybit:

```python
def _auth(self, key_id: str, key_secret: str) -> str:
    expires = int((time.time() + 60)) * 1000
    signature = str(hmac.new(bytes(key_secret, 'utf-8'), 
                    bytes(f'GET/realtime{expires}', 'utf-8'), 
                    digestmod='sha256').hexdigest())
    return json.dumps({
        'op': 'auth', 
        'args': [key_id, expires, signature]
    })
```

Sources: [cryptofeed/exchanges/bybit.py:613-618](cryptofeed/exchanges/bybit.py:613-618), [cryptofeed/exchanges/phemex.py:657-662](cryptofeed/exchanges/phemex.py:657-662), [cryptofeed/exchanges/gemini.py:171-188](cryptofeed/exchanges/gemini.py:171-188)

## Symbol Normalization

A critical function of Cryptofeed is normalizing the different symbol formats used by exchanges. Each exchange implements a `_parse_symbol_data` method that converts exchange-specific symbols to a standardized format.

```mermaid
flowchart TD
    ExchangeSymbol["Exchange Symbol\n(e.g., 'BTCUSDT', 'BTC-USDT', 'XBT/USD')"] --> ParseSymbol["_parse_symbol_data()\nExchange-specific Parser"]
    ParseSymbol --> SplitSymbol["Split into Base/Quote\n+ Handle Special Cases"]
    SplitSymbol --> CreateSymbol["Create Symbol Object\nSymbol(base, quote, type)"]
    CreateSymbol --> MapToExchange["Create Mapping\nstd_symbol → exchange_symbol"]
    MapToExchange --> ReturnMapping["Return Symbol Mappings\nand Instrument Info"]
    
    subgraph "Exchange-Specific Logic"
        ParseSymbol
        SplitSymbol
    end
    
    subgraph "Standard Processing"
        CreateSymbol
        MapToExchange
        ReturnMapping
    end
```

Example from Bybit's symbol parser:

```python
@classmethod
def _parse_symbol_data(cls, data: dict) -> Tuple[Dict, Dict]:
    ret = {}
    info = defaultdict(dict)

    for msg in data:
        if isinstance(msg['result'], dict):
            for symbol in msg['result']['list']:
                # Determine symbol type (spot, perpetual, futures)
                if 'contractType' not in symbol:
                    stype = SPOT
                elif 'contractType' in symbol:
                    if symbol['contractType'] == 'LinearPerpetual':
                        stype = PERPETUAL
                    elif symbol['contractType'] == 'LinearFutures':
                        stype = FUTURES

                base = symbol['baseCoin']
                quote = symbol['quoteCoin']
                expiry = None

                if stype is FUTURES:
                    if not symbol['symbol'].endswith(quote):
                        if '-' in symbol['symbol']:
                            expiry = symbol['symbol'].split('-')[-1]

                s = Symbol(base, quote, type=stype, expiry_date=expiry)
                
                # Handle different symbol formats for different product types
                if stype == SPOT:
                    ret[s.normalized] = f'{base}/{quote}'
                elif stype == PERPETUAL and symbol['symbol'].endswith('PERP'):
                    ret[s.normalized] = symbol['symbol']
                elif stype == PERPETUAL:
                    ret[s.normalized] = f'{base}{quote}'
                elif stype == FUTURES:
                    ret[s.normalized] = symbol['symbol']

                info['tick_size'][s.normalized] = Decimal(symbol['priceFilter']['tickSize'])
                info['instrument_type'][s.normalized] = stype
```

Sources: [cryptofeed/exchanges/bybit.py:74-120](cryptofeed/exchanges/bybit.py:74-120), [cryptofeed/exchanges/kraken.py:42-60](cryptofeed/exchanges/kraken.py:42-60), [cryptofeed/exchanges/bitfinex.py:61-99](cryptofeed/exchanges/bitfinex.py:61-99)

## Candle Data Support

Many exchanges support candle (OHLCV) data with different time intervals. Exchanges implement mappings between standardized intervals and exchange-specific formats:

| Exchange | Valid Intervals | Exchange Format Example |
|----------|----------------|-------------------------|
| Bybit    | 1m, 3m, 5m, 15m, 30m, 1h, 2h, 4h, 6h, 1d, 1w, 1M | '1' for 1m, 'D' for 1d |
| Kraken   | 1m, 5m, 15m, 30m, 1h, 4h, 1d, 1w, 15d | 1 for 1m, 1440 for 1d (minutes) |
| Huobi    | 1m, 5m, 15m, 30m, 1h, 4h, 1d, 1w, 1M, 1Y | '1min', '1day', '1week' |
| KuCoin   | 1m, 3m, 15m, 30m, 1h, 2h, 4h, 6h, 8h, 12h, 1d, 1w | '1min', '1hour', '1day' |
| Bequant  | 1m, 3m, 5m, 15m, 30m, 1h, 4h, 1d, 1w, 1M | 'M1', 'H1', 'D1' |

Sources: [cryptofeed/exchanges/bybit.py:50](cryptofeed/exchanges/bybit.py:50), [cryptofeed/exchanges/kraken.py:31-32](cryptofeed/exchanges/kraken.py:31-32), [cryptofeed/exchanges/huobi.py:30-31](cryptofeed/exchanges/huobi.py:30-31), [cryptofeed/exchanges/kucoin.py:32-33](cryptofeed/exchanges/kucoin.py:32-33), [cryptofeed/exchanges/bequant.py:33-34](cryptofeed/exchanges/bequant.py:33-34)

## Authentication and Private Data

Several exchanges support authenticated data access for private user information:

| Exchange | Supported Private Data |
|----------|------------------------|
| Bybit    | Order updates, fills, balances |
| Phemex   | Balances, account updates |
| Gemini   | Order events |
| Bequant/HitBTC | Balances, transactions, order reports |
| Bitfinex | Order updates, balances |

Example of authentication in Bequant:

```python
async def authenticate(self, conn: AsyncConnection):
    if self.requires_authentication:
        # Generate nonce and signature
        nonce = 'h'.join(random.choices(string.ascii_letters + string.digits, k=16)).encode('utf-8')
        signature = hmac.new(self.key_secret.encode('utf-8'), nonce, hashlib.sha256).hexdigest()

        auth = {
            "method": "login",
            "params": {
                "algo": "HS256",
                "pKey": self.key_id,
                "nonce": nonce.decode(),
                "signature": signature
            },
            "id": conn.uuid
        }

        await conn.write(json.dumps(auth))
```

Sources: [cryptofeed/exchanges/bybit.py:607-612](cryptofeed/exchanges/bybit.py:607-612), [cryptofeed/exchanges/bequant.py:355-375](cryptofeed/exchanges/bequant.py:355-375), [cryptofeed/exchanges/phemex.py:652-662](cryptofeed/exchanges/phemex.py:652-662)

## Summary of Supported Exchanges

The following table summarizes the key exchanges supported by Cryptofeed:

| Exchange | Spot | Futures | Perpetual | L2 Book | L3 Book | Trades | Ticker | Candles | Private Data |
|----------|------|---------|-----------|---------|---------|--------|--------|---------|--------------|
| Bybit    | ✓    | ✓       | ✓         | ✓       |         | ✓      | ✓      | ✓       | ✓            |
| Kraken   | ✓    | ✓       |           | ✓       |         | ✓      | ✓      | ✓       |              |
| Bitfinex | ✓    |         | ✓         | ✓       | ✓       | ✓      | ✓      |         | ✓            |
| KuCoin   | ✓    |         |           | ✓       |         | ✓      | ✓      | ✓       |              |
| Huobi    | ✓    |         |           | ✓       |         | ✓      | ✓      | ✓       |              |
| Phemex   | ✓    |         | ✓         | ✓       |         | ✓      |        | ✓       | ✓            |
| dYdX     | ✓    |         | ✓         | ✓       | ✓       | ✓      |        |         |              |
| Gemini   | ✓    |         |           | ✓       | ✓       | ✓      |        |         | ✓            |
| Bequant/HitBTC | ✓ |      |           | ✓       |         | ✓      | ✓      | ✓       | ✓            |

Sources: Analysis of all exchange implementation files

For integration with exchange REST APIs for historical data and account management, see [Working with Exchange REST APIs](3.4).

---

# Page: Working with Exchange REST APIs

# Working with Exchange REST APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cryptofeed/config.py](cryptofeed/config.py)
- [cryptofeed/exchanges/mixins/binance_rest.py](cryptofeed/exchanges/mixins/binance_rest.py)
- [cryptofeed/exchanges/mixins/bitfinex_rest.py](cryptofeed/exchanges/mixins/bitfinex_rest.py)
- [cryptofeed/exchanges/mixins/bitmex_rest.py](cryptofeed/exchanges/mixins/bitmex_rest.py)
- [cryptofeed/exchanges/mixins/deribit_rest.py](cryptofeed/exchanges/mixins/deribit_rest.py)
- [cryptofeed/exchanges/mixins/dydx_rest.py](cryptofeed/exchanges/mixins/dydx_rest.py)
- [cryptofeed/exchanges/mixins/gemini_rest.py](cryptofeed/exchanges/mixins/gemini_rest.py)
- [cryptofeed/exchanges/mixins/kraken_rest.py](cryptofeed/exchanges/mixins/kraken_rest.py)
- [examples/demo_check_trade_timestamps.py](examples/demo_check_trade_timestamps.py)
- [examples/demo_liquidations.py](examples/demo_liquidations.py)

</details>



This document explains how to use the Cryptofeed REST API mixins for retrieving historical market data and performing trading operations. Unlike the WebSocket feeds that provide real-time data (covered in [Core Components](#2)), REST APIs are used for historical data retrieval, executing trades, and managing account information.

## 1. REST API Architecture

Cryptofeed uses a mixin-based architecture to implement REST API functionality for various exchanges. Each exchange that supports REST APIs has a corresponding mixin class that inherits from the `RestExchange` base class.

```mermaid
classDiagram
    class RestExchange {
        +http_conn: AsyncHTTPConnection
        +key_id: str
        +key_secret: str
        +rest_channels: tuple
        +order_options: dict
        +request_limit: int
        +trades()
        +ticker()
        +candles()
        +l2_book()
        +_interval_normalize()
        +normalize_order_options()
    }

    RestExchange <|-- BinanceRestMixin
    RestExchange <|-- KrakenRestMixin
    RestExchange <|-- BitfinexRestMixin
    RestExchange <|-- GeminiRestMixin
    RestExchange <|-- BitmexRestMixin
    RestExchange <|-- DeribitRestMixin
    RestExchange <|-- dYdXRestMixin
    
    BinanceRestMixin <|-- BinanceFuturesRestMixin
    BinanceRestMixin <|-- BinanceDeliveryRestMixin
    BinanceRestMixin <|-- BinanceUSRestMixin
    BinanceRestMixin <|-- BinanceTRRestMixin
```

These REST mixins are designed to be combined with the main exchange classes, providing REST capabilities alongside WebSocket functionality. Each mixin implements exchange-specific methods for authentication, data retrieval, and trading operations.

Sources: [cryptofeed/exchanges/mixins/binance_rest.py:25-230](), [cryptofeed/exchanges/mixins/kraken_rest.py:26-316](), [cryptofeed/exchanges/mixins/bitfinex_rest.py:21-265]()

## 2. Common REST API Capabilities

Each REST mixin declares the channels it supports through the `rest_channels` class attribute. Common capabilities include:

```mermaid
graph TD
    subgraph "REST API Capabilities"
        HC["Historical Data"]
        Market["Market Operations"]
        Account["Account Operations"]
        
        HC --> TRADES["TRADES"]
        HC --> CANDLES["CANDLES"]
        HC --> L2_BOOK["L2_BOOK"]
        HC --> L3_BOOK["L3_BOOK"]
        HC --> TICKER["TICKER"]
        
        Market --> PLACE_ORDER["PLACE_ORDER"]
        Market --> CANCEL_ORDER["CANCEL_ORDER"] 
        Market --> ORDER_STATUS["ORDER_STATUS"]
        
        Account --> BALANCES["BALANCES"]
        Account --> POSITIONS["POSITIONS"]
        Account --> ORDERS["ORDERS"]
        Account --> TRADE_HISTORY["TRADE_HISTORY"]
    end
```

For example, Binance REST mixin supports the following channels:

```python
rest_channels = (
    TRADES, ORDER_STATUS, CANCEL_ORDER, PLACE_ORDER, BALANCES, ORDERS, CANDLES
)
```

Sources: [cryptofeed/exchanges/mixins/binance_rest.py:27-29](), [cryptofeed/exchanges/mixins/kraken_rest.py:28-30](), [cryptofeed/exchanges/mixins/bitfinex_rest.py:24-26]()

## 3. Authentication and Request Handling

### 3.1 Authentication Flow

REST APIs that involve account operations require authentication. Each exchange implements its own authentication method, but they follow a similar pattern:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Mixin as "REST Mixin"
    participant Exchange as "Exchange API"
    
    Client->>Mixin: Call authenticated method
    Mixin->>Mixin: Generate timestamp/nonce
    Mixin->>Mixin: Create signature with key_secret
    Mixin->>Exchange: HTTP request with auth headers
    Exchange->>Mixin: Response data
    Mixin->>Mixin: Parse and normalize data
    Mixin->>Client: Return standardized data
```

Authentication typically involves:
1. Creating a timestamp or nonce
2. Generating a signature using the API secret key
3. Including the API key and signature in the request headers

Examples of signature generation methods:

```python
# Binance signature generation
def _generate_signature(self, query_string: str):
    h = hmac.new(self.key_secret.encode('utf8'), query_string.encode('utf8'), hashlib.sha256)
    return h.hexdigest()

# Kraken signature generation
def _post_private(self, command: str, payload=None):
    payload['nonce'] = int(time.time() * 1000)
    urlpath = f'/0{command}'
    postdata = urllib.parse.urlencode(payload)
    encoded = (str(payload['nonce']) + postdata).encode('utf8')
    message = urlpath.encode() + hashlib.sha256(encoded).digest()
    signature = hmac.new(base64.b64decode(self.key_secret), message, hashlib.sha512)
    sigdigest = base64.b64encode(signature.digest())
    headers = {
        'API-Key': self.key_id,
        'API-Sign': sigdigest.decode()
    }
```

Sources: [cryptofeed/exchanges/mixins/binance_rest.py:41-43](), [cryptofeed/exchanges/mixins/kraken_rest.py:58-88](), [cryptofeed/exchanges/mixins/bitfinex_rest.py:35-50]()

### 3.2 HTTP Request Handling

Cryptofeed uses an asynchronous HTTP client to make requests to exchange APIs. The `_request`, `_get`, or `_post` methods handle creating and sending HTTP requests:

```python
# Binance request method
async def _request(self, method: str, endpoint: str, auth: bool = False, payload={}):
    # Build request with authentication if needed
    # Make HTTP request
    # Parse response
```

Sources: [cryptofeed/exchanges/mixins/binance_rest.py:45-70](), [cryptofeed/exchanges/mixins/bitfinex_rest.py:208-217]()

## 4. Historical Data Retrieval

### 4.1 Trade History

All REST mixins implement a `trades()` method to retrieve historical trade data. This method:

1. Converts the standard symbol to exchange-specific format
2. Normalizes start and end times if provided
3. Makes paginated requests to the exchange API
4. Normalizes the response data to a standard format
5. Yields batches of trades

```mermaid
flowchart TD
    A["trades(symbol, start, end)"] --> B["Convert symbol format"]
    B --> C["Normalize time interval"]
    C --> D["Build API endpoint URL"]
    D --> E["Make HTTP request"]
    E --> F["Parse JSON response"]
    F --> G["Normalize trade data"]
    G --> H["Yield batch of trades"]
    
    I["More data?"] --> |"Yes"| J["Update pagination params"]
    J --> D
    I --> |"No"| K["End"]
    
    H --> I
```

The `trades()` method typically returns data in a standard format regardless of the exchange:

```python
{
    'timestamp': float,  # Unix timestamp
    'symbol': str,       # Standard symbol format (e.g., 'BTC-USD')
    'id': str,           # Trade ID
    'feed': str,         # Exchange ID
    'side': str,         # 'buy' or 'sell'
    'amount': Decimal,   # Trade amount
    'price': Decimal     # Trade price
}
```

Sources: [cryptofeed/exchanges/mixins/binance_rest.py:72-99](), [cryptofeed/exchanges/mixins/kraken_rest.py:112-125](), [cryptofeed/exchanges/mixins/bitfinex_rest.py:93-123]()

### 4.2 Order Book Snapshots

The `l2_book()` method retrieves order book snapshots:

```python
async def l2_book(self, symbol: str, retry_count=0, retry_delay=60):
    ret = OrderBook(self.id, symbol)
    # Retrieve order book data from exchange
    # Populate ret.book.bids and ret.book.asks
    return ret
```

Sources: [cryptofeed/exchanges/mixins/kraken_rest.py:103-110](), [cryptofeed/exchanges/mixins/bitfinex_rest.py:136-180](), [cryptofeed/exchanges/mixins/dydx_rest.py:27-34]()

### 4.3 Candle Data

Some exchanges support retrieving candle (OHLCV) data:

```python
async def candles(self, symbol: str, start=None, end=None, interval='1m'):
    # Retrieve candle data for the specified time range and interval
    # Normalize and yield batches of candles
```

Sources: [cryptofeed/exchanges/mixins/binance_rest.py:113-135](), [cryptofeed/exchanges/mixins/bitfinex_rest.py:182-205]()

## 5. Trading Operations

### 5.1 Order Placement

REST mixins that support trading implement the `place_order()` method:

```python
async def place_order(self, symbol: str, side: str, order_type: str, amount: Decimal, price=None, time_in_force=None):
    # Normalize order parameters
    # Build order payload
    # Make authenticated API request
    # Return order details
```

Order types are normalized using the `order_options` mapping:

```python
order_options = {
    LIMIT: 'LIMIT',
    MARKET: 'MARKET',
    FILL_OR_KILL: 'FOK',
    IMMEDIATE_OR_CANCEL: 'IOC',
    GOOD_TIL_CANCELED: 'GTC',
}
```

Sources: [cryptofeed/exchanges/mixins/binance_rest.py:138-160](), [cryptofeed/exchanges/mixins/kraken_rest.py:198-221](), [cryptofeed/exchanges/mixins/bitfinex_rest.py:219-242]()

### 5.2 Order Management

Other common trading operations include:

1. **Cancel Order**: Cancels an existing order
   ```python
   async def cancel_order(self, order_id: str, symbol: str):
       # Make authenticated API request to cancel order
       # Return updated order status
   ```

2. **Order Status**: Retrieves the status of an order
   ```python
   async def order_status(self, order_id: str):
       # Make authenticated API request to get order status
       # Return order details
   ```

3. **List Orders**: Retrieves all open orders
   ```python
   async def orders(self, symbol: str = None):
       # Make authenticated API request to get open orders
       # Return list of orders
   ```

Sources: [cryptofeed/exchanges/mixins/binance_rest.py:162-177](), [cryptofeed/exchanges/mixins/kraken_rest.py:179-197](), [cryptofeed/exchanges/mixins/bitfinex_rest.py:243-255]()

## 6. Account Information

### 6.1 Balances

The `balances()` method retrieves account balances:

```python
async def balances(self):
    # Make authenticated API request
    # Return normalized balance data
```

Sources: [cryptofeed/exchanges/mixins/binance_rest.py:167-169](), [cryptofeed/exchanges/mixins/kraken_rest.py:156-177](), [cryptofeed/exchanges/mixins/gemini_rest.py:185-191]()

### 6.2 Positions (for Futures/Margin)

For futures exchanges, the `positions()` method retrieves current positions:

```python
async def positions(self):
    # Make authenticated API request
    # Return normalized position data
```

Sources: [cryptofeed/exchanges/mixins/binance_rest.py:194-196](), [cryptofeed/exchanges/mixins/bitfinex_rest.py:262-265]()

## 7. Usage Examples

### 7.1 Retrieving Historical Trade Data

```python
from cryptofeed.exchanges import BinanceFutures
import asyncio

async def fetch_trades():
    exchange = BinanceFutures()
    # Initialize with API keys if needed
    
    # Fetch trades for the last day
    start_time = time.time() - 86400  # 24 hours ago
    end_time = time.time()
    
    async for trades in exchange.trades('BTC-USDT', start=start_time, end=end_time):
        for trade in trades:
            print(f"Trade: {trade['price']} x {trade['amount']} at {trade['timestamp']}")

asyncio.run(fetch_trades())
```

### 7.2 Placing an Order

```python
from cryptofeed.exchanges import Binance
from cryptofeed.defines import BUY, LIMIT
from decimal import Decimal
import asyncio

async def place_limit_order():
    exchange = Binance(config={
        'key_id': 'your_api_key',
        'key_secret': 'your_api_secret'
    })
    
    # Place a limit buy order
    order = await exchange.place_order(
        symbol='BTC-USDT',
        side=BUY,
        order_type=LIMIT,
        amount=Decimal('0.001'),
        price=Decimal('20000'),
        time_in_force='GTC'
    )
    
    print(f"Order placed: {order}")

asyncio.run(place_limit_order())
```

### 7.3 Checking Account Balances

```python
from cryptofeed.exchanges import Kraken
import asyncio

async def check_balances():
    exchange = Kraken(config={
        'key_id': 'your_api_key',
        'key_secret': 'your_api_secret'
    })
    
    balances = await exchange.balances()
    for currency, balance in balances.items():
        print(f"{currency}: {balance}")

asyncio.run(check_balances())
```

## 8. Common Patterns and Best Practices

1. **Rate Limiting**: Most exchanges impose rate limits. The `request_limit` property in each REST mixin defines the maximum number of requests per second.

2. **Error Handling**: Many methods support automatic retries through `retry_count` and `retry_delay` parameters.

3. **Symbol Normalization**: Always use standard symbol formats (e.g., 'BTC-USD') in your code. The mixins handle conversion to exchange-specific formats.

4. **Data Normalization**: All data returned by REST methods is normalized to standard formats, making it consistent across exchanges.

5. **Asynchronous Usage**: All REST methods are asynchronous and should be used with `await` or `async for`.

## 9. Limitations and Considerations

1. **API Key Security**: Never hardcode API keys in your application. Use environment variables or a secure configuration system.

2. **Exchange Differences**: Not all exchanges support the same set of REST endpoints. Check the `rest_channels` attribute to see what's supported.

3. **Historical Data Limitations**: Exchanges have different limits on how far back you can retrieve historical data and how many records per request.

4. **Sandbox/Testnet Support**: Some exchanges (like Gemini and dYdX) provide sandbox APIs for testing. Use the `sandbox=True` parameter when initializing the exchange.

Sources: [cryptofeed/exchanges/mixins/gemini_rest.py:22-23](), [cryptofeed/exchanges/mixins/dydx_rest.py:21-22]()

---

# Page: Data Callbacks and Processing

# Data Callbacks and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cryptofeed/backends/aggregate.py](cryptofeed/backends/aggregate.py)
- [cryptofeed/callback.py](cryptofeed/callback.py)
- [cryptofeed/defines.py](cryptofeed/defines.py)
- [cryptofeed/feed.py](cryptofeed/feed.py)
- [cryptofeed/feedhandler.py](cryptofeed/feedhandler.py)
- [docs/auth_channels.md](docs/auth_channels.md)
- [docs/book_validation.md](docs/book_validation.md)
- [docs/callbacks.md](docs/callbacks.md)
- [examples/demo.py](examples/demo.py)
- [examples/demo_bequant_bitcoincom_hitbtc.py](examples/demo_bequant_bitcoincom_hitbtc.py)
- [examples/demo_binance_delivery.py](examples/demo_binance_delivery.py)
- [examples/demo_check_trade_timestamps.py](examples/demo_check_trade_timestamps.py)
- [examples/demo_custom_agg.py](examples/demo_custom_agg.py)
- [examples/demo_liquidations.py](examples/demo_liquidations.py)
- [examples/demo_ohlcv.py](examples/demo_ohlcv.py)
- [examples/demo_renko.py](examples/demo_renko.py)
- [examples/demo_throttle.py](examples/demo_throttle.py)

</details>



This document explains how data callbacks work in Cryptofeed, the various types of callbacks available, and how data processing is implemented. Callbacks are the primary mechanism for handling market data received from exchanges.

For information about backend systems for storing and forwarding data, see [Backend Systems](#5).

## Callback Architecture

Cryptofeed operates asynchronously, delivering market data through a callback system. After configuring the `FeedHandler` with exchange feeds, the library manages connections to exchanges, receives market data, and routes this data to user-defined callbacks.

```mermaid
flowchart TD
    subgraph "Exchange Data Flow"
        Exchange["Exchange API"]
        WSConn["AsyncConnection"]
        Feed["Feed"]
        MsgHandler["message_handler()"]
        CallbackFunc["Callback Functions"]
        Backend["Backend Storage"]
        
        Exchange -->|"Raw Data"| WSConn
        WSConn -->|"JSON Message"| Feed
        Feed -->|"Parse Message"| MsgHandler
        MsgHandler -->|"Normalized Data"| CallbackFunc
        CallbackFunc -->|"Process/Store"| Backend
        CallbackFunc -->|"Return to User"| UserCode["User Application"]
    end
    
    subgraph "Callback Registration"
        FH["FeedHandler"]
        FH -->|"add_feed()"| Feed
        UserCode -->|"Define Callbacks"| CallbackFunc
        UserCode -->|"Configure"| FH
    end
```

Sources: [cryptofeed/feedhandler.py:50-120](), [cryptofeed/feed.py:248-259](), [cryptofeed/callback.py:11-24]()

## Callback Types

Cryptofeed supports two primary types of callbacks:

1. **Raw Callbacks**: Direct processing of data in user-defined functions
2. **Backend Callbacks**: Store or forward data to external systems

### Raw Callbacks

Raw callbacks receive data objects directly from the feed and allow for immediate processing. The base `Callback` class handles both synchronous and asynchronous functions.

```mermaid
classDiagram
    class Callback {
        +callback
        +is_async: bool
        +__call__(obj, receipt_timestamp)
    }
    
    Callback <|-- TradeCallback
    Callback <|-- TickerCallback 
    Callback <|-- BookCallback
    Callback <|-- OpenInterestCallback
    Callback <|-- FundingCallback
    Callback <|-- LiquidationCallback
    Callback <|-- CandleCallback
    Callback <|-- IndexCallback
    Callback <|-- OrderInfoCallback
    Callback <|-- BalancesCallback
    Callback <|-- TransactionsCallback
    Callback <|-- UserFillsCallback
    Callback <|-- L1BookCallback
```

All callbacks follow a consistent signature with two positional arguments:
- `data`: The normalized data object (Trade, OrderBook, Ticker, etc.)
- `receipt_timestamp`: When the message was received by Cryptofeed

Sources: [cryptofeed/callback.py:1-76](), [docs/callbacks.md:1-29]()

### Backend Callbacks

Backend callbacks extend the basic callback functionality to store or forward data to external systems. These are implemented as callback wrappers that serialize the data and send it to the configured backend.

Common backend callbacks include:
- Redis
- Kafka
- InfluxDB
- MongoDB
- PostgreSQL
- ZMQ
- Sockets (TCP/UDP/UDS)
- Various time-series databases

Sources: [docs/callbacks.md:30-50]()

## Using Callbacks

Callbacks are registered when adding a feed to the `FeedHandler`. This can be done in two ways:

1. Using the `callbacks` parameter with a dictionary mapping data types to callbacks
2. Using the `subscription` parameter with a more detailed subscription model

### Basic Registration Example

```python
# Example from demo.py
async def trade(t, receipt_timestamp):
    print(f"Trade received at {receipt_timestamp}: {t}")

def main():
    f = FeedHandler()
    f.add_feed(Coinbase(symbols=['BTC-USD'], 
                        channels=[TRADES], 
                        callbacks={TRADES: trade}))
    f.run()
```

Multiple callbacks can be registered for the same data type, and they will all be called when new data arrives:

```python
# Multiple callbacks for the same data type
f.add_feed(Binance(
    symbols=['BTC-USDT'], 
    channels=[TRADES], 
    callbacks={TRADES: [trade_callback_1, trade_callback_2, trade_callback_3]}
))
```

Sources: [examples/demo.py:28-48](), [cryptofeed/feed.py:141-147]()

### Callback Execution Flow

When data is received from an exchange:

1. The message is parsed in the feed's `message_handler` method
2. Data is normalized into standard objects (Trade, OrderBook, etc.)
3. The feed's `callback` method is called with the normalized data
4. This method calls all registered callbacks for that data type
5. Callbacks are executed either asynchronously or via an executor

```mermaid
sequenceDiagram
    participant Exchange as Exchange API
    participant Feed as Feed
    participant Parser as message_handler()
    participant CallbackMethod as feed.callback()
    participant UserCallback as User Callbacks
    
    Exchange->>Feed: Raw WebSocket message
    Feed->>Parser: Parse message
    Parser->>Parser: Normalize data
    
    alt Book Data
        Parser->>Feed: book_callback(L2_BOOK/L3_BOOK, book, timestamp)
        Feed->>Feed: Validation checks
        Feed->>CallbackMethod: callback(book_type, book, timestamp)
    else Other Data
        Parser->>CallbackMethod: callback(data_type, data, timestamp)
    end
    
    loop For each registered callback
        CallbackMethod->>UserCallback: Run callback
        alt Async Callback
            UserCallback-->>CallbackMethod: await callback(data, timestamp)
        else Sync Callback
            UserCallback-->>CallbackMethod: run_in_executor(callback, data, timestamp)
        end
    end
```

Sources: [cryptofeed/feed.py:238-247](), [cryptofeed/feed.py:256-258](), [cryptofeed/callback.py:16-23]()

## Data Processing and Aggregation

Cryptofeed provides several built-in mechanisms for processing and aggregating data before it reaches your application.

### Aggregation Callbacks

The `aggregate.py` module includes several pre-defined aggregation callbacks:

1. **`OHLCV`**: Aggregates trades into candlestick data with configurable time windows
2. **`Throttle`**: Limits the rate of updates, allowing only one update per configured time window
3. **`RenkoFixed`**: Aggregates trades into Renko bricks with fixed size
4. **`CustomAggregate`**: Framework for defining custom aggregation logic

```mermaid
flowchart LR
    Trade["Trade Data"] --> OHLCV["OHLCV Aggregator"]
    Trade --> Throttle["Throttle Filter"]
    Trade --> Renko["Renko Aggregator"]
    Trade --> Custom["Custom Aggregator"]
    
    OHLCV --> UserCallback["User Callback"]
    Throttle --> UserCallback
    Renko --> UserCallback
    Custom --> UserCallback
    
    subgraph "AggregateCallback"
        OHLCV
        Throttle
        Renko
        Custom
    end
```

Sources: [cryptofeed/backends/aggregate.py:1-169](), [examples/demo_ohlcv.py:1-26](), [examples/demo_renko.py:1-29](), [examples/demo_throttle.py:1-28]()

### Example: OHLCV Aggregation

Using OHLCV to aggregate trade data into candlesticks:

```python
# From demo_ohlcv.py
from cryptofeed import FeedHandler
from cryptofeed.backends.aggregate import OHLCV
from cryptofeed.defines import TRADES
from cryptofeed.exchanges import Coinbase

async def ohlcv(data):
    print(data)

def main():
    f = FeedHandler()
    f.add_feed(Coinbase(
        symbols=['BTC-USD'], 
        channels=[TRADES], 
        callbacks={TRADES: OHLCV(ohlcv, window=10)}
    ))
    f.run()
```

The `OHLCV` aggregator will collect trades for 10 seconds, then compute open, high, low, close, and volume values before passing the aggregated data to your callback.

### Custom Aggregation

For more complex processing needs, the `CustomAggregate` class allows you to define your own aggregation logic:

```python
# From demo_custom_agg.py
def custom_agg(data, trade, receipt):
    if trade.symbol not in data:
        data[trade.symbol] = {'min': trade.price, 'max': trade.price}
    else:
        if trade.price > data[trade.symbol]['max']:
            data[trade.symbol]['max'] = trade.price
        elif trade.price < data[trade.symbol]['min']:
            data[trade.symbol]['min'] = trade.price

def init(data):
    """
    Called at start of each new interval to clear internal state
    """
    data.clear()

# Using the custom aggregator
f.add_feed(Coinbase(
    symbols=['BTC-USD'], 
    channels=[TRADES], 
    callbacks={TRADES: CustomAggregate(callback, window=30, init=init, aggregator=custom_agg)}
))
```

Sources: [examples/demo_custom_agg.py:1-44](), [cryptofeed/backends/aggregate.py:144-169]()

## Data Validation

For order book data, Cryptofeed provides several mechanisms to ensure data integrity.

### Validation Mechanisms

1. **Sequence Numbers**: Detect missing messages by checking for gaps in the sequence
2. **Checksums**: Verify the correctness of order books by comparing calculated checksums
3. **Cross Checking**: Check for crossed books (bid price ≥ ask price)

```mermaid
flowchart TD
    Feed["Feed"] -->|"Receive Book Update"| Validation["Validation Checks"]
    
    subgraph "Validation Checks"
        SeqNum["Sequence Number Validation"]
        Checksum["Checksum Validation"]
        CrossCheck["Cross Check Validation"]
    end
    
    Validation -->|"Valid"| Callback["Book Callback"]
    Validation -->|"Invalid"| Reset["Reset Book/Connection"]
    
    SeqNum -->|"Gap Detected"| Reset
    Checksum -->|"Mismatch"| Reset
    CrossCheck -->|"Crossed Book"| BidAskOverlapping["BidAskOverlapping Exception"]
```

Sources: [docs/book_validation.md:1-55](), [cryptofeed/feed.py:238-254]()

### Enabling Validation

- **Sequence number validation**: Automatically enabled on supported exchanges
- **Checksum validation**: Must be enabled with `checksum_validation=True`
- **Cross checking**: Can be enabled with `cross_check=True`

### Exchange Support for Validation

| Exchange    | Checksum | Sequence Numbers | Snapshots only |
|-------------|:--------:|:----------------:|:--------------:|
| Binance     |          | ✓                |                |
| Bitfinex    |          | ✓                |                |
| Coinbase    |          | ✓                |                |
| Kraken      | ✓        |                  |                |
| OKX         | ✓        |                  |                |
| Poloniex    |          | ✓                |                |
| Huobi       |          |                  | ✓              |
| Bitstamp    |          |                  | ✓              |

Sources: [docs/book_validation.md:8-42]()

## Performance Considerations

When implementing callbacks, consider these performance best practices:

1. **Keep callbacks lightweight**: Callbacks should quickly process data and return
2. **Offload heavy processing**: Use backend callbacks or separate processes for computationally intensive work
3. **Use async callbacks when possible**: Async callbacks are more efficient in the async architecture
4. **Consider aggregation**: For high-throughput feeds, use aggregation to reduce processing load

### Callback Implementation

The `Callback` class handles both synchronous and asynchronous functions:

```python
# From callback.py
async def __call__(self, obj, receipt_timestamp):
    if self.callback is None:
        return
    elif self.is_async:
        await self.callback(obj, receipt_timestamp)
    else:
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, self.callback, (obj, receipt_timestamp))
```

For synchronous callbacks, Cryptofeed runs them in an executor to avoid blocking the event loop.

Sources: [cryptofeed/callback.py:11-24](), [docs/callbacks.md:52-54]()

## Error Handling and Debugging

Cryptofeed provides several mechanisms for handling errors in callbacks:

1. **Exception Handling**: Supply a custom exception handler to `FeedHandler.run()`
2. **Book Validation**: Enable `cross_check=True` for debugging order book issues
3. **Logging**: Configure detailed logging to track data flow

For deeper debugging, the `log_message_on_error` parameter can be set to log raw messages when exceptions occur.

Sources: [cryptofeed/feedhandler.py:121-160](), [cryptofeed/feed.py:27-64]()

---

# Page: Data Validation

# Data Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cryptofeed/backends/aggregate.py](cryptofeed/backends/aggregate.py)
- [cryptofeed/exchanges/__init__.py](cryptofeed/exchanges/__init__.py)
- [cryptofeed/raw_data_collection.py](cryptofeed/raw_data_collection.py)
- [docs/auth_channels.md](docs/auth_channels.md)
- [docs/book_validation.md](docs/book_validation.md)
- [docs/callbacks.md](docs/callbacks.md)
- [examples/demo_bequant_bitcoincom_hitbtc.py](examples/demo_bequant_bitcoincom_hitbtc.py)
- [examples/demo_binance_delivery.py](examples/demo_binance_delivery.py)
- [examples/demo_custom_agg.py](examples/demo_custom_agg.py)
- [examples/demo_ohlcv.py](examples/demo_ohlcv.py)
- [examples/demo_renko.py](examples/demo_renko.py)
- [examples/demo_throttle.py](examples/demo_throttle.py)
- [sample_data/POLONIEX.0](sample_data/POLONIEX.0)
- [sample_data/POLONIEX.ws.1.0](sample_data/POLONIEX.ws.1.0)
- [tests/unit/test_exchange.py](tests/unit/test_exchange.py)
- [tools/generate_test_data.py](tools/generate_test_data.py)

</details>



This document covers mechanisms and approaches for validating market data integrity in Cryptofeed. Data validation is crucial for ensuring the accuracy of order books, trades, and other market data. Without proper validation, systems may operate with stale or incorrect data, potentially resulting in trading losses or incorrect analysis.

## Overview

Cryptofeed implements multiple methods to validate market data accuracy, particularly for order books where maintaining correctness is critical. Invalid order book state can lead to incorrect trading decisions, so Cryptofeed offers several mechanisms to ensure data integrity.

```mermaid
flowchart TD
    subgraph "Data Validation Mechanisms"
        A["Sequence Numbers"] -->|"Detect missing<br>messages"| D[Reset Connection]
        B["Checksums"] -->|"Detect incorrect<br>data"| D
        C["Cross Checking"] -->|"Detect crossed<br>book state"| D
        D -->|"Recover"| E["Correct Order Book State"]
    end
```

Sources: [docs/book_validation.md:1-54](docs/book_validation.md:1-54)

## Validation Mechanisms

Cryptofeed supports three primary validation mechanisms:

1. **Sequence Numbers**: Many exchanges include sequence numbers with their data messages. Cryptofeed tracks these numbers to detect missing messages. When a gap in sequence numbers is detected, the system can reset the connection or book to maintain accuracy.

2. **Checksums**: Some exchanges provide checksums of the order book state. Cryptofeed can calculate its own checksum of the local book state and compare it with the exchange-provided checksum. If they don't match, it indicates an error in the book.

3. **Cross Checking**: For additional validation, especially on exchanges without the above methods, Cryptofeed can perform "cross checks" to verify that the book state is valid (e.g., ensuring bid prices are never higher than ask prices).

### Performance Considerations

- **Sequence Number Validation**: Takes negligible processing time and is enabled by default for all supporting exchanges.
- **Checksum Validation**: More computationally intensive, taking roughly 10-100 microseconds per update (depending on exchange and book depth). This must be explicitly enabled by the user.

Sources: [docs/book_validation.md:1-54](docs/book_validation.md:1-54)

## Exchange Support

Not all exchanges support all validation mechanisms. The table below shows which exchanges support which features:

| Exchange      | Checksum      | Sequence Numbers | Snapshots only | Other |
| ------------- |:-------------:| :---------------:|:--------------:|:-----:|
| AscendEX      |               | x                |                |       |
| Bequant       |               | x                |                |       |
| Bitfinex      |               | x                |                |       |
| Bitstamp      |               |                  | x              |       |
| Blockchain.com|               | x                |                |       |
| Bybit         |               |                  |   x            |       |
| Binance       |               |   x              |                |       |
| BinanceUS     |               | x                |                |       |
| Bitflyer      |               |                  |                |       |
| Bithumb       |               |                  |                |       |
| BitMEX        |               |                  |                |       |
| Coinbase      |               |  x ¹             |                |       |
| Crypto.com    |               |                  | x              |       |
| Delta         |               |                  | x              |       |
| Deribit       |               | x                |                |       |
| dYdX          |               |                  |                | x ²   |
| EXX           |               |                  |                |       |
| FMFW.io       |               | x                |                |       |
| Gate.io       |               |                  |                |       |
| Gemini        |               |                  |                |       |
| HitBTC        |               |  x               |                |       |
| Huobi         |               |                  | x              |       |
| Huobi DM      |               |                  |  x             |       |
| Huobi Swap    |               |                  |  x             |       |
| Kraken        |    x          |                  |                |       |
| Kraken Futures|               | x                |                |       |
| KuCoin        |               | x                |                |       |
| OKCoin        |  x            |                  |                |       |
| OKX           |  x            |                  |                |       |
| Phemex        |               |                  |                |       |
| Poloniex      |               | x                |                |       |
| Probit        |               |                  |                |       |
| Upbit         |               |                  |     x          |       |

¹ Coinbase sequence number validation only works when L3 books are enabled for a symbol  
² dYdX uses offsets that monotonically increase to help ensure updates are applied in order. They are not quite the same as sequence numbers, strictly speaking.

Sources: [docs/book_validation.md:8-43](docs/book_validation.md:8-43)

## How Validation Works

```mermaid
sequenceDiagram
    participant Client as "Cryptofeed Client"
    participant Feed as "Exchange Feed"
    participant Book as "Local Order Book"
    
    Feed->>Client: Market Data with Sequence Number/Checksum
    Note over Client: Validate sequence number if supported
    
    alt Sequence number validation
        Client->>Client: Compare with expected sequence
        alt Sequence gap detected
            Client->>Feed: Reset connection
            Feed->>Client: New snapshot
            Client->>Book: Rebuild order book
        end
    end
    
    Client->>Book: Apply market data updates
    
    alt Checksum validation enabled
        Client->>Client: Calculate local book checksum
        Client->>Client: Compare with exchange checksum
        alt Checksums don't match
            Client->>Feed: Reset connection
            Feed->>Client: New snapshot
            Client->>Book: Rebuild order book
        end
    end
    
    alt Cross-check enabled
        Client->>Book: Check for crossed book state
        alt Book is crossed
            Client->>Feed: Reset connection
            Feed->>Client: New snapshot
            Client->>Book: Rebuild order book
        end
    end
```

Sources: [docs/book_validation.md:47-54](docs/book_validation.md:47-54), [cryptofeed/raw_data_collection.py:20-143](cryptofeed/raw_data_collection.py:20-143)

## Implementation Details

### Sequence Number Validation

Sequence number validation checks if message sequence numbers are in order. When a message is received:

1. The system compares the message's sequence number with the expected next sequence number
2. If there's a gap, it signifies missed messages, which could lead to an incorrect book state
3. The system then resets the connection to obtain a fresh snapshot of the order book

When testing exchanges in Cryptofeed, sequence numbers are used to verify message processing:

```python
# Example from tests
assert results['messages_processed'] == message_count
```

Sources: [tests/unit/test_exchange.py:90-91](tests/unit/test_exchange.py:90-91), [cryptofeed/raw_data_collection.py:101-104](cryptofeed/raw_data_collection.py:101-104)

### Checksum Validation

Checksum validation compares calculated checksums against exchange-provided checksums:

1. The exchange provides a checksum of the current order book state in its messages
2. Cryptofeed calculates its own checksum based on the local book state
3. If the checksums don't match, the book state is incorrect, and the system resets

You can enable checksum validation by setting the `checksum_validation` parameter to `True` when creating an exchange feed.

Sources: [docs/book_validation.md:3-4](docs/book_validation.md:3-4)

### Cross-Check Validation

Cross-checking is an additional validation method useful for exchanges without built-in validation mechanisms:

1. The system performs logical checks on the order book state after each update
2. For example, it verifies that no bid price is higher than any ask price (a "crossed" book)
3. If an invalid state is detected, the connection can be reset

This is particularly recommended for dYdX, which uses monotonically increasing offsets rather than traditional sequence numbers.

Sources: [docs/book_validation.md:47-52](docs/book_validation.md:47-52)

## Enabling Validation

### Enabling Checksum Validation

```python
from cryptofeed import FeedHandler
from cryptofeed.exchanges import Kraken, OKX

# Enable checksum validation for Kraken
f = FeedHandler()
f.add_feed(Kraken(symbols=['BTC-USD'], 
                  checksum_validation=True, 
                  callbacks={...}))

# Enable checksum validation for OKX
f.add_feed(OKX(symbols=['BTC-USDT'], 
               checksum_validation=True, 
               callbacks={...}))
```

### Enabling Cross-Check Validation

```python
from cryptofeed import FeedHandler
from cryptofeed.exchanges import dYdX

# Enable cross checking for dYdX
f = FeedHandler()
f.add_feed(dYdX(symbols=['BTC-USD'], 
                cross_check=True, 
                callbacks={...}))
```

Sources: [docs/book_validation.md:52-54](docs/book_validation.md:52-54), [examples/demo_bequant_bitcoincom_hitbtc.py:44-45](examples/demo_bequant_bitcoincom_hitbtc.py:44-45)

## Validation in Testing

Cryptofeed includes testing frameworks that use validation mechanisms to ensure the accuracy of exchange implementations:

```mermaid
flowchart TD
    A["Raw Data Collection"] -->|"Records exchange data"| B["Playback System"]
    B -->|"Simulates exchange"| C["Validation Tests"]
    C -->|"Verify message counts"| D["Assert message processing"]
    C -->|"Verify callbacks"| E["Assert callback counts"]
    
    subgraph "Testing Validation Flow"
        D
        E
    end
```

The `playback` function in `cryptofeed/raw_data_collection.py` helps test exchange implementations by:

1. Reading recorded exchange data
2. Simulating the exchange communication
3. Verifying that messages are processed correctly
4. Checking that the appropriate callbacks are triggered

Sources: [cryptofeed/raw_data_collection.py:25-143](cryptofeed/raw_data_collection.py:25-143), [tests/unit/test_exchange.py:82-101](tests/unit/test_exchange.py:82-101)

## Best Practices

1. **Enable Checksum Validation** for critical applications where order book accuracy is paramount, especially on exchanges that support it (Kraken, OKX, OKCoin).

2. **Be Aware of Performance Impact**: Checksum validation adds computational overhead. For high-frequency applications, consider the tradeoff between absolute data accuracy and performance.

3. **Use Cross-Check** for exchanges without built-in validation mechanisms or when using dYdX.

4. **Understand Exchange Limitations**: If an exchange doesn't provide sequence numbers, checksums, or only provides snapshots, there's limited guarantee of data integrity. Consider this when choosing which exchanges to use for critical applications.

5. **Testing**: For developing systems that depend on Cryptofeed, use the playback functionality to test your code with real exchange data patterns.

Sources: [docs/book_validation.md:47-54](docs/book_validation.md:47-54), [cryptofeed/raw_data_collection.py:25-143](cryptofeed/raw_data_collection.py:25-143)

## Related Pages

For information about aggregating and processing data after validation, see [Aggregation and Custom Processing](#4.2).

For information about backend systems that can store validated data, see [Backend Systems](#5).

---

# Page: Aggregation and Custom Processing

# Aggregation and Custom Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cryptofeed/backends/aggregate.py](cryptofeed/backends/aggregate.py)
- [docs/auth_channels.md](docs/auth_channels.md)
- [docs/book_validation.md](docs/book_validation.md)
- [docs/callbacks.md](docs/callbacks.md)
- [examples/demo_arctic.py](examples/demo_arctic.py)
- [examples/demo_bequant_bitcoincom_hitbtc.py](examples/demo_bequant_bitcoincom_hitbtc.py)
- [examples/demo_binance_delivery.py](examples/demo_binance_delivery.py)
- [examples/demo_custom_agg.py](examples/demo_custom_agg.py)
- [examples/demo_elastic.py](examples/demo_elastic.py)
- [examples/demo_influxdb.py](examples/demo_influxdb.py)
- [examples/demo_kafka.py](examples/demo_kafka.py)
- [examples/demo_ohlcv.py](examples/demo_ohlcv.py)
- [examples/demo_renko.py](examples/demo_renko.py)
- [examples/demo_tcp.py](examples/demo_tcp.py)
- [examples/demo_throttle.py](examples/demo_throttle.py)
- [examples/demo_udp.py](examples/demo_udp.py)
- [examples/demo_uds.py](examples/demo_uds.py)
- [examples/demo_zmq.py](examples/demo_zmq.py)

</details>



This page documents Cryptofeed's aggregation and custom processing capabilities, which allow users to transform, filter, and process market data before it reaches their application logic. These features serve as middleware between raw exchange data and backend storage or user application code, enabling use cases such as data throttling, candle generation, and custom analysis.

For information about general callback mechanisms in Cryptofeed, see [Data Callbacks and Processing](#4). For validation mechanisms that ensure data integrity, see [Data Validation](#4.1).

## Overview of Aggregation in Cryptofeed

Cryptofeed's aggregation system sits between raw data feeds and your application code, allowing you to transform market data streams before they're processed by your callbacks.

```mermaid
flowchart TD
    Exchange["Exchange API"] -->|Raw Market Data| Feed["Feed Object"]
    Feed -->|Raw Data| AC["AggregateCallback"]
    AC -->|Processed Data| App["Application Callback"]
    AC -->|Processed Data| Backend["Backend Storage"]
    
    subgraph "Aggregation Types"
        AggregateCallback["AggregateCallback (base class)"]
        Throttle["Throttle (time-based filtering)"]
        OHLCV["OHLCV (candle generation)"]
        RenkoFixed["RenkoFixed (renko charts)"]
        CustomAggregate["CustomAggregate (user-defined)"]
        
        AggregateCallback --> Throttle
        AggregateCallback --> OHLCV
        AggregateCallback --> RenkoFixed
        AggregateCallback --> CustomAggregate
    end
```

Sources: [cryptofeed/backends/aggregate.py:13-169]()

## AggregateCallback Base Class

The `AggregateCallback` class serves as the foundation for all aggregation callbacks in Cryptofeed. It wraps a handler function and optionally adopts its `start` and `stop` methods if present.

```python
class AggregateCallback:
    def __init__(self, handler):
        self.handler = handler
        if hasattr(self.handler, "__class__") and hasattr(self.handler, "start") and hasattr(self.handler, "stop"):
            setattr(self, "start", self.handler.start)
            setattr(self, "stop", self.handler.stop)
            self.__name__ = self.handler.__class__
```

Sources: [cryptofeed/backends/aggregate.py:13-19]()

## Built-in Aggregation Types

### Throttle

The `Throttle` class limits the rate at which data is passed to your callback. It allows only one update per configurable time window, dropping all others.

```mermaid
sequenceDiagram
    participant Feed as "Feed Object"
    participant Throttle as "Throttle"
    participant Callback as "User Callback"
    
    Feed->>Throttle: Data 1 (t=0s)
    Throttle->>Callback: Data 1
    Feed->>Throttle: Data 2 (t=5s)
    Note over Throttle: Dropped (window=60s)
    Feed->>Throttle: Data 3 (t=30s)
    Note over Throttle: Dropped (window=60s)
    Feed->>Throttle: Data 4 (t=61s)
    Throttle->>Callback: Data 4
```

**Usage example:**

```python
from cryptofeed import FeedHandler
from cryptofeed.backends.aggregate import Throttle
from cryptofeed.defines import L2_BOOK
from cryptofeed.exchanges import Coinbase

async def callback(data, receipt):
    print(f"Book received: {data}")

def main():
    f = FeedHandler()
    f.add_feed(Coinbase(
        symbols=['BTC-USD'], 
        channels=[L2_BOOK], 
        callbacks={L2_BOOK: Throttle(callback, window=10)}
    ))
    f.run()
```

Sources: [cryptofeed/backends/aggregate.py:22-37](), [examples/demo_throttle.py:1-28]()

### OHLCV (Candlestick Aggregation)

The `OHLCV` class aggregates trades into candlestick (Open, High, Low, Close, Volume) data over a specified time window.

```mermaid
sequenceDiagram
    participant Trade as "Trade Feed"
    participant OHLCV as "OHLCV Aggregator"
    participant Callback as "User Callback"
    
    Note over OHLCV: Initialize empty data structures
    Trade->>OHLCV: Trade 1 (price=100, amount=1)
    Note over OHLCV: open=100, high=100, low=100, volume=1
    Trade->>OHLCV: Trade 2 (price=105, amount=2)
    Note over OHLCV: high=105, volume=3
    Trade->>OHLCV: Trade 3 (price=98, amount=1)
    Note over OHLCV: low=98, volume=4
    Note over OHLCV: Window expired
    OHLCV->>Callback: {symbol: {open, high, low, close, volume, vwap}}
    Note over OHLCV: Reset data structures
```

**Usage example:**

```python
from cryptofeed import FeedHandler
from cryptofeed.backends.aggregate import OHLCV
from cryptofeed.defines import TRADES
from cryptofeed.exchanges import Coinbase

async def ohlcv_callback(data):
    print(f"OHLCV: {data}")

def main():
    f = FeedHandler()
    f.add_feed(Coinbase(
        symbols=['BTC-USD', 'ETH-USD'], 
        channels=[TRADES], 
        callbacks={TRADES: OHLCV(ohlcv_callback, window=300)}
    ))
    f.run()
```

Sources: [cryptofeed/backends/aggregate.py:40-77](), [examples/demo_ohlcv.py:1-26]()

### RenkoFixed

The `RenkoFixed` class aggregates price data into Renko bricks of fixed size. Renko charts filter out minor price movements and focus on significant price changes.

```mermaid
flowchart TD
    Trade["Trade Data"] -->|price| Renko["RenkoFixed Aggregator"]
    Renko -->|Compare to threshold| Decision{"abs(diff) >= brick_size?"}
    Decision -->|Yes| NewBrick["Create New Brick"]
    Decision -->|No| Update["Update Current Brick"]
    NewBrick --> Callback["User Callback"]
    Update --> Wait["Wait for next trade"]
```

**Usage example:**

```python
from cryptofeed import FeedHandler
from cryptofeed.backends.aggregate import RenkoFixed
from cryptofeed.defines import TRADES
from cryptofeed.exchanges import Bitmex

async def renko_callback(data):
    print(f"Renko update: {data}")

def main():
    f = FeedHandler()
    f.add_feed(Bitmex(
        symbols=['BTC-USD-PERP'], 
        channels=[TRADES], 
        callbacks={TRADES: RenkoFixed(renko_callback, brick_size=3)}
    ))
    f.run()
```

Sources: [cryptofeed/backends/aggregate.py:80-142](), [examples/demo_renko.py:1-29]()

## Custom Aggregation

The `CustomAggregate` class allows you to define your own aggregation logic. You provide an initialization function and an aggregator function that will be called for each data point.

```mermaid
flowchart TD
    Data["Exchange Data"] -->|"__call__"| CustomAgg["CustomAggregate"]
    CustomAgg -->|"Check Window"| TimeCheck{"Window Expired?"}
    TimeCheck -->|"Yes"| Handler["Call Handler with aggregated data"]
    Handler --> Init["Call init function to reset state"]
    TimeCheck -->|"No"| Aggregator["Call aggregator function"]
    Init --> Aggregator
    Aggregator -->|"Update"| State["Internal State"]
```

The custom aggregation mechanism requires three components:

1. **Handler function**: Receives the aggregated data when the time window expires
2. **Initializer function**: Called at the start of each time window to initialize or reset the internal state
3. **Aggregator function**: Called for each data point to update the internal state

**Example usage:**

```python
from cryptofeed import FeedHandler
from cryptofeed.backends.aggregate import CustomAggregate
from cryptofeed.defines import TRADES
from cryptofeed.exchanges import Coinbase

async def callback(data):
    print(f"Custom aggregation result: {data}")

def custom_agg(data, trade, receipt):
    if trade.symbol not in data:
        data[trade.symbol] = {'min': trade.price, 'max': trade.price}
    else:
        if trade.price > data[trade.symbol]['max']:
            data[trade.symbol]['max'] = trade.price
        elif trade.price < data[trade.symbol]['min']:
            data[trade.symbol]['min'] = trade.price

def init(data):
    data.clear()

def main():
    f = FeedHandler()
    f.add_feed(Coinbase(
        symbols=['BTC-USD'], 
        channels=[TRADES], 
        callbacks={
            TRADES: CustomAggregate(
                callback, 
                window=30, 
                init=init, 
                aggregator=custom_agg
            )
        }
    ))
    f.run()
```

Sources: [cryptofeed/backends/aggregate.py:144-169](), [examples/demo_custom_agg.py:1-44]()

## Practical Use Cases

### 1. Rate Limiting and Backend Integration

Aggregation callbacks can be particularly useful when used with backend storage systems to reduce the volume of data being stored:

```mermaid
flowchart LR
    Feed["Feed Object"] -->|High Frequency Data| Throttle["Throttle"]
    Throttle -->|Rate-Limited Data| Redis["Redis Backend"]
    
    Feed -->|Trade Data| OHLCV["OHLCV"]
    OHLCV -->|1-minute Candles| InfluxDB["InfluxDB Backend"]
    
    Feed -->|Price Data| Custom["CustomAggregate"]
    Custom -->|Processed Data| Kafka["Kafka Backend"]
```

### 2. Multi-step Processing

Aggregation can be part of a multi-step processing pipeline:

```mermaid
flowchart TD
    Exchange["Exchange API"] -->|Raw Trades| Feed["Feed Object"]
    Feed -->|Trades| OHLCV["OHLCV Aggregator (1min)"]
    OHLCV -->|1min Candles| Storage["Time Series DB"]
    OHLCV -->|1min Candles| Analysis["Technical Analysis"]
    Analysis -->|Signals| Strategy["Trading Strategy"]
```

Sources: [examples/demo_influxdb.py:1-33](), [examples/demo_kafka.py:1-52](), [examples/demo_zmq.py:1-51]()

## Performance Considerations

When implementing custom aggregation logic, keep these performance considerations in mind:

1. **Computation Intensity**: Ensure your aggregation functions are computationally lightweight to avoid slowing down the main event loop.

2. **Memory Management**: For long-running processes, be mindful of memory usage, especially when storing large amounts of state data.

3. **Window Size**: Smaller window sizes will result in more frequent processing and potentially higher CPU usage.

4. **Data Volume**: High-frequency feeds will call your aggregator function more often, so optimize accordingly.

Sources: [docs/callbacks.md:50-54]()

## Integration with Backend Systems

Aggregation callbacks can be used with any of Cryptofeed's backend storage systems:

| Backend | Description | Can be used with Aggregation |
|---------|-------------|------------------------------|
| Redis | In-memory data structure store | Yes |
| InfluxDB | Time-series database | Yes |
| Kafka | Distributed streaming platform | Yes |
| MongoDB | Document-oriented database | Yes |
| PostgreSQL | Relational database | Yes |
| ZMQ | Messaging library | Yes |
| Arctic | High-performance time series database | Yes |
| Elasticsearch | Distributed search and analytics engine | Yes |

To combine aggregation with a backend, pass the backend callback as the handler to the aggregation callback:

```python
from cryptofeed.backends.influxdb import TradeInflux
from cryptofeed.backends.aggregate import OHLCV

# Create a pipeline: Trade data → OHLCV aggregation → InfluxDB storage
influx_cb = TradeInflux('http://localhost:8086', 'org_name', 'bucket_name', 'token')
aggregator = OHLCV(influx_cb, window=60)  # 1-minute candles stored to InfluxDB

# Use the aggregator as the callback for trade data
f.add_feed(Coinbase(
    symbols=['BTC-USD'], 
    channels=[TRADES], 
    callbacks={TRADES: aggregator}
))
```

Sources: [examples/demo_influxdb.py:1-33](), [docs/callbacks.md:30-48]()

## Conclusion

Cryptofeed's aggregation and custom processing capabilities provide a flexible framework for transforming and filtering market data. Whether you need time-based throttling, OHLCV candle generation, Renko chart creation, or completely custom logic, the aggregation system allows you to implement these features efficiently within the Cryptofeed architecture.

By using these tools, you can significantly reduce the load on your application while still getting the processed data you need for analysis, trading strategies, or storage.

---

# Page: Backend Systems

# Backend Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cryptofeed/backends/arctic.py](cryptofeed/backends/arctic.py)
- [cryptofeed/backends/backend.py](cryptofeed/backends/backend.py)
- [cryptofeed/backends/gcppubsub.py](cryptofeed/backends/gcppubsub.py)
- [cryptofeed/backends/influxdb.py](cryptofeed/backends/influxdb.py)
- [cryptofeed/backends/kafka.py](cryptofeed/backends/kafka.py)
- [cryptofeed/backends/mongo.py](cryptofeed/backends/mongo.py)
- [cryptofeed/backends/postgres.py](cryptofeed/backends/postgres.py)
- [cryptofeed/backends/rabbitmq.py](cryptofeed/backends/rabbitmq.py)
- [cryptofeed/backends/redis.py](cryptofeed/backends/redis.py)
- [cryptofeed/backends/socket.py](cryptofeed/backends/socket.py)
- [cryptofeed/backends/zmq.py](cryptofeed/backends/zmq.py)
- [cryptofeed/exchanges/coinbase.py](cryptofeed/exchanges/coinbase.py)
- [examples/demo_arctic.py](examples/demo_arctic.py)
- [examples/demo_elastic.py](examples/demo_elastic.py)
- [examples/demo_influxdb.py](examples/demo_influxdb.py)
- [examples/demo_kafka.py](examples/demo_kafka.py)
- [examples/demo_redis.py](examples/demo_redis.py)
- [examples/demo_tcp.py](examples/demo_tcp.py)
- [examples/demo_udp.py](examples/demo_udp.py)
- [examples/demo_uds.py](examples/demo_uds.py)
- [examples/demo_zmq.py](examples/demo_zmq.py)

</details>



This page documents the backend system in Cryptofeed, which provides mechanisms for storing and forwarding market data received from exchanges. Backend systems take normalized market data from exchange feeds and persist or transmit it to various destinations including databases, message queues, and network services.

For information about data processing and callbacks in general, see [Data Callbacks and Processing](#4).

## Architecture Overview

Cryptofeed's backend system follows a consistent pattern that makes it easy to implement new backends while maintaining a uniform interface across all storage and transport mechanisms. The architecture consists of three main components:

1. **Base Backend Classes**: Foundational classes that define common functionality
2. **Backend Implementations**: Specific implementations for different storage systems and transport protocols
3. **Data Type Handlers**: Specialized classes for handling different types of market data

```mermaid
flowchart TD
    Feed["Feed"] --> |sends data| BackendCallback["BackendCallback"]
    BackendCallback --> |processes| BackendQueue["BackendQueue"]
    BackendQueue --> |writes to| Storage["Storage/Transport Systems"]
    
    BackendBookCallback["BackendBookCallback"] -.-> |inherits from| BackendCallback
    
    subgraph "Base Classes"
        BackendQueue
        BackendCallback
        BackendBookCallback
    end
    
    subgraph "Backend Implementations"
        RedisCallback["RedisCallback"] -.-> |inherits from| BackendQueue
        KafkaCallback["KafkaCallback"] -.-> |inherits from| BackendQueue
        PostgresCallback["PostgresCallback"] -.-> |inherits from| BackendQueue
        MongoCallback["MongoCallback"] -.-> |inherits from| BackendQueue
        ZMQCallback["ZMQCallback"] -.-> |inherits from| BackendQueue
        SocketCallback["SocketCallback"] -.-> |inherits from| BackendQueue
        InfluxCallback["InfluxCallback"] -.-> |inherits from| BackendQueue
        ArcticCallback["ArcticCallback"] -.-> |uses| BackendCallback
        RabbitCallback["RabbitCallback"] -.-> |uses| BackendCallback
        GCPPubSubCallback["GCPPubSubCallback"] -.-> |uses| BackendCallback
    end
    
    subgraph "Storage/Transport Systems"
        Redis[("Redis")]
        Kafka[("Kafka")]
        PostgreSQL[("PostgreSQL")]
        MongoDB[("MongoDB")]
        ZMQ[("ZeroMQ")]
        Socket[("Socket/UDP/TCP")]
        InfluxDB[("InfluxDB")]
        Arctic[("Arctic")]
        RabbitMQ[("RabbitMQ")]
        GCPPUBSUB[("GCP Pub/Sub")]
    end
    
    RedisCallback --> Redis
    KafkaCallback --> Kafka
    PostgresCallback --> PostgreSQL
    MongoCallback --> MongoDB
    ZMQCallback --> ZMQ
    SocketCallback --> Socket
    InfluxCallback --> InfluxDB
    ArcticCallback --> Arctic
    RabbitCallback --> RabbitMQ
    GCPPubSubCallback --> GCPPUBSUB
```

Sources: [cryptofeed/backends/backend.py:1-126](), [cryptofeed/backends/redis.py:1-204](), [cryptofeed/backends/kafka.py:1-159](), [cryptofeed/backends/postgres.py:1-224](), [cryptofeed/backends/mongo.py:1-89](), [cryptofeed/backends/zmq.py:1-91](), [cryptofeed/backends/socket.py:1-152](), [cryptofeed/backends/influxdb.py:1-154](), [cryptofeed/backends/arctic.py:1-93](), [cryptofeed/backends/rabbitmq.py:1-120](), [cryptofeed/backends/gcppubsub.py:1-150]()

## Core Backend Classes

The backend system is built on three core classes that provide the foundation for all backend implementations:

```mermaid
classDiagram
    class BackendQueue {
        +start(loop, multiprocess)
        +stop()
        +write(data)
        +writer()
        +read_queue()
    }
    
    class BackendCallback {
        +__call__(dtype, receipt_timestamp)
        +numeric_type
        +none_to
    }
    
    class BackendBookCallback {
        +__call__(book, receipt_timestamp)
        +_write_snapshot(book, receipt_timestamp)
        +snapshots_only
        +snapshot_interval
        +snapshot_count
    }
    
    BackendCallback --|> BackendQueue: often uses
    BackendBookCallback --|> BackendCallback: extends
```

Sources: [cryptofeed/backends/backend.py:16-126]()

### BackendQueue

The `BackendQueue` class is the foundation of most backend implementations, handling asynchronous message queuing and processing:

- Manages a queue for storing data before writing to backend systems
- Supports both in-process (asyncio queue) and multi-process (via Pipe) operation
- Provides an asynchronous context manager `read_queue()` for efficient batch processing
- Implements `writer()` method (to be overridden by subclasses) for writing data

Sources: [cryptofeed/backends/backend.py:16-89]()

### BackendCallback

The `BackendCallback` class standardizes how data types are processed:

- Converts data types to dictionaries with standard formats
- Adds receipt timestamps
- Calls the `write()` method to send data to the queue or storage system

Sources: [cryptofeed/backends/backend.py:91-98]()

### BackendBookCallback

The `BackendBookCallback` is specialized for handling order book data:

- Adds support for snapshots and deltas (changes to the order book)
- Manages snapshot intervals to periodically store complete order books
- Handles complex order book data structures with nested bids and asks

Sources: [cryptofeed/backends/backend.py:100-126]()

## Backend Implementations

Cryptofeed provides multiple backend implementations, each tailored to specific storage systems or transport protocols. Each backend implements its own version of the `writer()` method to handle data appropriately.

### Database Backends

| Backend | Type | Purpose | Key Features |
|---------|------|---------|--------------|
| Redis | In-memory database | Fast storage and retrieval | Supports ZSets, Streams and Key storage patterns |
| PostgreSQL | Relational database | Structured data storage | Supports custom table columns and SQL queries |
| MongoDB | Document database | Semi-structured data storage | Stores data as BSON documents |
| InfluxDB | Time-series database | Time-series analytics | Optimized for time-based queries |
| Arctic | Time-series database (MongoDB-based) | Time-series analytics | High-performance for financial data |

Sources: [cryptofeed/backends/redis.py:1-204](), [cryptofeed/backends/postgres.py:1-224](), [cryptofeed/backends/mongo.py:1-89](), [cryptofeed/backends/influxdb.py:1-154](), [cryptofeed/backends/arctic.py:1-93]()

### Message Queue and Transport Backends

| Backend | Type | Purpose | Key Features |
|---------|------|---------|--------------|
| Kafka | Message queue | High-throughput streaming | Supports partitioning and ordering keys |
| ZeroMQ | Message transport | Lightweight messaging | Pub-sub pattern with minimal configuration |
| RabbitMQ | Message broker | Reliable message delivery | Exchange-based routing |
| Socket | Network transport | Direct network communication | Supports TCP, UDP and Unix domain sockets |
| GCP PubSub | Cloud messaging | Cloud-native messaging | Google Cloud integration |

Sources: [cryptofeed/backends/kafka.py:1-159](), [cryptofeed/backends/zmq.py:1-91](), [cryptofeed/backends/rabbitmq.py:1-120](), [cryptofeed/backends/socket.py:1-152](), [cryptofeed/backends/gcppubsub.py:1-150]()

## Data Type Handling

Each backend supports multiple data types, with specialized classes for each combination:

```mermaid
flowchart LR
    subgraph "Data Types"
        Trade["Trade"]
        Book["Book"]
        Ticker["Ticker"]
        Funding["Funding"]
        OpenInterest["OpenInterest"]
        Liquidations["Liquidations"]
        Candles["Candles"]
        OrderInfo["OrderInfo"]
        Transactions["Transactions"]
        Balances["Balances"]
        Fills["Fills"]
    end
    
    subgraph "Backend Types"
        Redis["Redis"]
        Kafka["Kafka"]
        PostgreSQL["PostgreSQL"]
        MongoDB["MongoDB"]
        ZMQ["ZMQ"]
        Socket["Socket"]
        InfluxDB["InfluxDB"]
        Arctic["Arctic"]
        RabbitMQ["RabbitMQ"]
        GCPPubSub["GCPPubSub"]
    end
    
    Trade --> |stored in| Redis
    Trade --> |stored in| Kafka
    Trade --> |stored in| PostgreSQL
    Book --> |stored in| Redis
    Book --> |stored in| Kafka
    Book --> |stored in| PostgreSQL
    
    classDef dataType fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef backendType fill:#f9f9f9,stroke:#333,stroke-width:1px
    class Trade,Book,Ticker,Funding,OpenInterest,Liquidations,Candles,OrderInfo,Transactions,Balances,Fills dataType
    class Redis,Kafka,PostgreSQL,MongoDB,ZMQ,Socket,InfluxDB,Arctic,RabbitMQ,GCPPubSub backendType
```

For each backend and data type combination, Cryptofeed provides a specialized class (e.g., `TradeRedis`, `BookKafka`, `TickerInflux`) that inherits from both the backend-specific class and `BackendCallback` (or `BackendBookCallback` for book data).

Sources: [cryptofeed/backends/redis.py:96-204](), [cryptofeed/backends/kafka.py:111-158](), [cryptofeed/backends/postgres.py:109-223](), [cryptofeed/backends/influxdb.py:95-153]()

## Backend Configuration and Usage

To use backends, you create instance of backend callback classes and pass them to exchange feeds via the `callbacks` parameter. Here's a typical usage pattern:

```
from cryptofeed import FeedHandler
from cryptofeed.backends.redis import TradeRedis
from cryptofeed.defines import TRADES
from cryptofeed.exchanges import Coinbase

f = FeedHandler()
f.add_feed(Coinbase(channels=[TRADES], symbols=['BTC-USD'], 
           callbacks={TRADES: TradeRedis(host='127.0.0.1', port=6379)}))
f.run()
```

### Multi-processing Support

Backends can run in multi-process mode by setting the `backend_multiprocessing` configuration option:

```
config = {'log': {'filename': 'demo.log', 'level': 'INFO'}, 
          'backend_multiprocessing': True}
f = FeedHandler(config=config)
```

This runs the backend writer in a separate process, which can improve throughput for high-volume data.

Sources: [examples/demo_redis.py:1-30](), [cryptofeed/backends/backend.py:17-29]()

### Common Backend Options

Most backends share these configuration options:

| Option | Description |
|--------|-------------|
| `key` | Override the default key used in the backend (e.g., 'trades', 'book') |
| `numeric_type` | Function to convert numeric values (default: `float`) |
| `none_to` | Value to convert `None` values to (default varies by backend) |

Backend-specific options are documented in each backend's constructor.

Sources: [cryptofeed/backends/redis.py:16-31](), [cryptofeed/backends/postgres.py:19-48](), [cryptofeed/backends/kafka.py:22-47]()

## Redis Backend

Redis is one of the most versatile backends, supporting different storage patterns:

1. **ZSet Pattern** (`RedisZSetCallback`): Stores data in Redis Sorted Sets, ideal for time-series data where you need to query by time range
2. **Stream Pattern** (`RedisStreamCallback`): Uses Redis Streams for append-only logs of data
3. **Key Pattern** (`RedisKeyCallback`): Stores the latest value as a Redis key, useful for current state

```mermaid
classDiagram
    class RedisCallback {
        +__init__(host, port, socket, key, none_to, numeric_type)
        +redis
        +key
        +numeric_type
        +none_to
    }
    
    class RedisZSetCallback {
        +__init__(host, port, socket, key, numeric_type, score_key)
        +writer()
        +score_key
    }
    
    class RedisStreamCallback {
        +writer()
    }
    
    class RedisKeyCallback {
        +writer()
    }
    
    class TradeRedis {
        +default_key = "trades"
    }
    
    class BookRedis {
        +default_key = "book"
        +__init__(snapshots_only, snapshot_interval, score_key)
        +snapshots_only
        +snapshot_interval
        +snapshot_count
    }
    
    RedisCallback --|> BackendQueue: extends
    RedisZSetCallback --|> RedisCallback: extends
    RedisStreamCallback --|> RedisCallback: extends
    RedisKeyCallback --|> RedisCallback: extends
    
    TradeRedis --|> RedisZSetCallback: extends
    TradeRedis --|> BackendCallback: extends
    
    BookRedis --|> RedisZSetCallback: extends
    BookRedis --|> BackendBookCallback: extends
```

Sources: [cryptofeed/backends/redis.py:15-139]()

### Redis Example

```python
from cryptofeed import FeedHandler
from cryptofeed.backends.redis import BookRedis, TradeRedis
from cryptofeed.defines import L2_BOOK, TRADES
from cryptofeed.exchanges import Coinbase

f = FeedHandler()
f.add_feed(Coinbase(
    channels=[TRADES, L2_BOOK], 
    symbols=['BTC-USD'], 
    callbacks={
        TRADES: TradeRedis(host='127.0.0.1'), 
        L2_BOOK: BookRedis(snapshots_only=True)
    }
))
f.run()
```

Sources: [examples/demo_redis.py:8-25]()

## Kafka Backend

The Kafka backend publishes data to Kafka topics, with configurable routing and partitioning:

```mermaid
classDiagram
    class KafkaCallback {
        +__init__(key, numeric_type, none_to, **kwargs)
        +producer_config
        +producer
        +key
        +numeric_type
        +none_to
        +_connect()
        +topic(data)
        +partition_key(data)
        +partition(data)
        +writer()
    }
    
    class TradeKafka {
        +default_key = "trades"
    }
    
    class BookKafka {
        +default_key = "book"
        +__init__(snapshots_only, snapshot_interval)
        +snapshots_only
        +snapshot_interval
        +snapshot_count
    }
    
    KafkaCallback --|> BackendQueue: extends
    TradeKafka --|> KafkaCallback: extends
    TradeKafka --|> BackendCallback: extends
    BookKafka --|> KafkaCallback: extends
    BookKafka --|> BackendBookCallback: extends
```

Sources: [cryptofeed/backends/kafka.py:21-126]()

### Kafka Example

```python
from cryptofeed import FeedHandler
from cryptofeed.backends.kafka import BookKafka, TradeKafka
from cryptofeed.defines import L2_BOOK, TRADES
from cryptofeed.exchanges import Coinbase

# Kafka configuration
kafka_config = {
    'bootstrap_servers': '127.0.0.1:9092',
    'client_id': 'cryptofeed',
    'acks': 1
}

f = FeedHandler()
f.add_feed(Coinbase(
    channels=[TRADES, L2_BOOK], 
    symbols=['BTC-USD'], 
    callbacks={
        TRADES: TradeKafka(**kafka_config), 
        L2_BOOK: BookKafka(**kafka_config)
    }
))
f.run()
```

Sources: [examples/demo_kafka.py:8-47]()

## PostgreSQL Backend

The PostgreSQL backend stores data in tables with configurable column mapping:

```mermaid
classDiagram
    class PostgresCallback {
        +__init__(host, user, pw, db, port, table, custom_columns, none_to, numeric_type)
        +conn
        +table
        +custom_columns
        +numeric_type
        +none_to
        +insert_statement
        +_connect()
        +format(data)
        +_custom_format(data)
        +writer()
        +write_batch(updates)
    }
    
    class TradePostgres {
        +default_table = "trades"
        +format(data)
    }
    
    class BookPostgres {
        +default_table = "book"
        +__init__(snapshots_only, snapshot_interval)
        +snapshots_only
        +snapshot_interval
        +snapshot_count
        +format(data)
    }
    
    PostgresCallback --|> BackendQueue: extends
    TradePostgres --|> PostgresCallback: extends
    TradePostgres --|> BackendCallback: extends
    BookPostgres --|> PostgresCallback: extends
    BookPostgres --|> BackendBookCallback: extends
```

Sources: [cryptofeed/backends/postgres.py:18-207]()

## Socket Backends

Socket backends send data over network sockets using various protocols:

```mermaid
classDiagram
    class SocketCallback {
        +__init__(addr, port, none_to, numeric_type, key, mtu)
        +conn_type
        +conn
        +protocol
        +addr
        +port
        +mtu
        +numeric_type
        +none_to
        +key
        +writer()
        +connect()
    }
    
    class TradeSocket {
        +default_key = "trades"
    }
    
    class BookSocket {
        +default_key = "book"
        +__init__(snapshots_only, snapshot_interval)
        +snapshots_only
        +snapshot_interval
        +snapshot_count
    }
    
    SocketCallback --|> BackendQueue: extends
    TradeSocket --|> SocketCallback: extends
    TradeSocket --|> BackendCallback: extends
    BookSocket --|> SocketCallback: extends
    BookSocket --|> BackendBookCallback: extends
```

Socket backends support three connection types:
- TCP: `tcp://host:port`
- UDP: `udp://host:port`
- Unix Domain Socket: `uds:///path/to/socket`

Sources: [cryptofeed/backends/socket.py:42-152]()

## InfluxDB Backend

The InfluxDB backend stores data in InfluxDB's time-series format:

```mermaid
classDiagram
    class InfluxCallback {
        +__init__(addr, org, bucket, token, key)
        +addr
        +headers
        +session
        +key
        +numeric_type
        +none_to
        +format(data)
        +writer()
    }
    
    class TradeInflux {
        +default_key = "trades"
        +format(data)
    }
    
    class BookInflux {
        +default_key = "book"
        +__init__(snapshots_only, snapshot_interval)
        +snapshots_only
        +snapshot_interval
        +snapshot_count
        +format(data)
    }
    
    InfluxCallback --|> HTTPCallback: extends
    TradeInflux --|> InfluxCallback: extends
    TradeInflux --|> BackendCallback: extends
    BookInflux --|> InfluxCallback: extends
    BookInflux --|> BackendBookCallback: extends
```

Sources: [cryptofeed/backends/influxdb.py:19-121]()

## Performance Considerations

When choosing a backend, consider these performance factors:

1. **Data Volume**: High-volume data like order books may require optimized backends
2. **Query Requirements**: Different backends have different query capabilities
3. **Throughput vs. Latency**: Some backends prioritize throughput over latency or vice versa
4. **Multi-processing**: For high-throughput applications, enabling multi-processing can improve performance

For order book data specifically:
- The `snapshots_only` parameter reduces data volume by only storing complete snapshots
- The `snapshot_interval` controls how frequently complete snapshots are stored

Sources: [cryptofeed/backends/redis.py:112-139](), [cryptofeed/backends/postgres.py:180-207](), [cryptofeed/backends/backend.py:17-29]()

## Advanced Configuration

### Custom Data Formatting

Most backends allow customizing how data is formatted:

- **PostgreSQL**: `custom_columns` parameter to map Cryptofeed fields to database columns
- **Kafka**: Customizing `topic()`, `partition_key()`, and `partition()` methods
- **Redis**: Using different Redis data structures (ZSet, Stream, Key)

### Error Handling

Backends implement various error handling strategies:

- **Kafka**: Handles connection errors and retries
- **PostgreSQL**: Handles duplicate key violations
- **Socket**: Manages connection losses

Sources: [cryptofeed/backends/kafka.py:88-107](), [cryptofeed/backends/postgres.py:98-106](), [cryptofeed/backends/socket.py:31-39]()

## Example: Complete Backend Configuration

Here's a more complete example showing multiple backends:

```python
from cryptofeed import FeedHandler
from cryptofeed.backends.redis import TradeRedis, BookRedis
from cryptofeed.backends.influxdb import TradeInflux
from cryptofeed.backends.kafka import TradeKafka
from cryptofeed.defines import TRADES, L2_BOOK
from cryptofeed.exchanges import Coinbase, Binance

# Configure multiple backends
f = FeedHandler({'backend_multiprocessing': True})

# Coinbase data to Redis and InfluxDB
f.add_feed(Coinbase(
    channels=[TRADES, L2_BOOK],
    symbols=['BTC-USD'],
    callbacks={
        TRADES: [
            TradeRedis(host='redis.example.com'),
            TradeInflux(addr='http://influx.example.com:8086', 
                        org='crypto', bucket='market_data', token='TOKEN')
        ],
        L2_BOOK: BookRedis(snapshots_only=True)
    }
))

# Binance data to Kafka
kafka_config = {'bootstrap_servers': 'kafka.example.com:9092'}
f.add_feed(Binance(
    channels=[TRADES],
    symbols=['BTC-USDT'],
    callbacks={TRADES: TradeKafka(**kafka_config)}
))

f.run()
```

This example demonstrates:
1. Using multiple backends for the same data type
2. Different backends for different exchanges
3. Backend-specific configuration options
4. Multi-processing for improved performance

Sources: [examples/demo_redis.py:1-30](), [examples/demo_influxdb.py:1-33](), [examples/demo_kafka.py:1-52]()

---

# Page: Redis Backend

# Redis Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cryptofeed/backends/backend.py](cryptofeed/backends/backend.py)
- [cryptofeed/backends/postgres.py](cryptofeed/backends/postgres.py)
- [cryptofeed/backends/redis.py](cryptofeed/backends/redis.py)
- [cryptofeed/exchanges/coinbase.py](cryptofeed/exchanges/coinbase.py)
- [examples/demo_arctic.py](examples/demo_arctic.py)
- [examples/demo_elastic.py](examples/demo_elastic.py)
- [examples/demo_influxdb.py](examples/demo_influxdb.py)
- [examples/demo_kafka.py](examples/demo_kafka.py)
- [examples/demo_redis.py](examples/demo_redis.py)
- [examples/demo_tcp.py](examples/demo_tcp.py)
- [examples/demo_udp.py](examples/demo_udp.py)
- [examples/demo_uds.py](examples/demo_uds.py)
- [examples/demo_zmq.py](examples/demo_zmq.py)

</details>



## Overview

The Redis Backend in Cryptofeed provides functionality to store cryptocurrency market data in Redis. Redis is a popular in-memory data structure store that can be used as a database, cache, or message broker. The Redis Backend in Cryptofeed supports multiple storage strategies including Sorted Sets (ZSets), Streams, and simple key-value pairs, allowing for flexible data storage and retrieval patterns.

For information about other backend systems, see [Backend Systems](#5) and [Time-Series Backends](#5.2).

Sources: [cryptofeed/backends/redis.py:1-24](), [examples/demo_redis.py:1-10]()

## Architecture

The Redis Backend implementation follows a hierarchical class structure that builds on Cryptofeed's backend framework. It provides specialized classes for different data types and storage strategies.

```mermaid
classDiagram
    class BackendQueue {
        +start()
        +stop()
        +write()
        +read_queue()
        +writer()
    }
    
    class BackendCallback {
        +__call__()
    }
    
    class BackendBookCallback {
        +_write_snapshot()
        +__call__()
    }
    
    class RedisCallback {
        +redis
        +key
        +numeric_type
        +none_to
        +running
    }
    
    class RedisZSetCallback {
        +score_key
        +writer()
    }
    
    class RedisStreamCallback {
        +writer()
    }
    
    class RedisKeyCallback {
        +writer()
    }
    
    BackendQueue <|-- RedisCallback
    RedisCallback <|-- RedisZSetCallback
    RedisCallback <|-- RedisStreamCallback
    RedisCallback <|-- RedisKeyCallback
    
    BackendCallback -- RedisZSetCallback : combines with
    BackendCallback -- RedisStreamCallback : combines with
    BackendCallback -- RedisKeyCallback : combines with
    
    BackendBookCallback -- RedisZSetCallback : combines with
    BackendBookCallback -- RedisStreamCallback : combines with
    BackendBookCallback -- RedisKeyCallback : combines with
    
    note for RedisCallback "Base class for Redis backends"
    note for RedisZSetCallback "Stores data in Redis Sorted Sets"
    note for RedisStreamCallback "Stores data in Redis Streams"
    note for RedisKeyCallback "Stores latest data as key-value"
```

Sources: [cryptofeed/backends/redis.py:15-31](), [cryptofeed/backends/backend.py:16-125]()

## Redis Storage Strategies

Cryptofeed's Redis Backend implements three primary storage strategies:

### 1. Sorted Sets (ZSet)

Stores data in Redis Sorted Sets with timestamps (or other numeric values) as scores, enabling time-ordered retrieval and range queries.

```mermaid
flowchart TD
    subgraph "ZSet Storage Strategy"
        A["TradeData"] --> B["RedisZSetCallback.writer()"]
        B --> C["Redis ZSet"]
        C -->|"Format"| D["key-exchange-symbol: {data as JSON string} scored by timestamp"]
    end
```

Sources: [cryptofeed/backends/redis.py:34-56](), [cryptofeed/backends/redis.py:96-98]()

### 2. Redis Streams

Utilizes Redis Streams (available since Redis 5.0) for time-series data, providing efficient appending and range queries with automatic ID generation.

```mermaid
flowchart TD
    subgraph "Stream Storage Strategy"
        A["TradeData"] --> B["RedisStreamCallback.writer()"]
        B --> C["Redis Stream"]
        C -->|"Format"| D["key-exchange-symbol: {field1: value1, field2: value2, ...}"]
    end
```

Sources: [cryptofeed/backends/redis.py:59-78](), [cryptofeed/backends/redis.py:100-102]()

### 3. Simple Key-Value

Stores only the latest data point for each symbol-exchange pair, useful for current state tracking.

```mermaid
flowchart TD
    subgraph "Key-Value Storage Strategy"
        A["BookData"] --> B["RedisKeyCallback.writer()"]
        B --> C["Redis Key-Value"]
        C -->|"Format"| D["key-exchange-symbol: {data as JSON string}"]
    end
```

Sources: [cryptofeed/backends/redis.py:81-93](), [cryptofeed/backends/redis.py:132-139]()

## Implementation Details

### Base Classes

#### RedisCallback

The foundational class for all Redis backends in Cryptofeed:

```python
RedisCallback(BackendQueue):
    # Initializes Redis connection parameters
    # key: prefix for Redis keys (overridable, defaults set in subclasses)
    # none_to: value to convert None to
    # numeric_type: type to convert numbers to (e.g., float, Decimal)
```

Sources: [cryptofeed/backends/redis.py:15-31]()

#### RedisZSetCallback

```python
RedisZSetCallback(RedisCallback):
    # Initializes with score_key parameter (default: 'timestamp')
    # writer(): Implementation of the writer method from BackendQueue
    #           Connects to Redis and adds data to ZSets
```

Sources: [cryptofeed/backends/redis.py:34-56]()

#### RedisStreamCallback

```python
RedisStreamCallback(RedisCallback):
    # writer(): Implementation for Redis Streams
    #           Handles special data types (book, delta) by JSON serializing them
```

Sources: [cryptofeed/backends/redis.py:59-78]()

#### RedisKeyCallback

```python
RedisKeyCallback(RedisCallback):
    # writer(): Implementation for key-value storage
    #           Only stores the latest update
```

Sources: [cryptofeed/backends/redis.py:81-93]()

### Data Type-Specific Classes

Cryptofeed provides specialized Redis backend classes for each market data type:

| Data Type | ZSet Implementation | Stream Implementation | Key Implementation |
|-----------|---------------------|------------------------|-------------------|
| Trades | TradeRedis | TradeStream | - |
| Funding | FundingRedis | FundingStream | - |
| Order Book | BookRedis | BookStream | BookSnapshotRedisKey |
| Ticker | TickerRedis | TickerStream | - |
| Open Interest | OpenInterestRedis | OpenInterestStream | - |
| Liquidations | LiquidationsRedis | LiquidationsStream | - |
| Candles | CandlesRedis | CandlesStream | - |
| Order Info | OrderInfoRedis | OrderInfoStream | - |
| Transactions | TransactionsRedis | TransactionsStream | - |
| Balances | BalancesRedis | BalancesStream | - |
| Fills | FillsRedis | FillsStream | - |

Sources: [cryptofeed/backends/redis.py:96-204]()

## Integration with Cryptofeed

The Redis Backend integrates with Cryptofeed's core system through the callback mechanism. When market data is received and processed, it is passed to the appropriate callback, which then writes the data to Redis.

```mermaid
sequenceDiagram
    participant Exchange as "Exchange Feed"
    participant FeedHandler as "FeedHandler"
    participant DataType as "Data Type (Trade, Book, etc.)"
    participant RedisCallback as "Redis Callback"
    participant Redis as "Redis Database"
    
    Exchange->>FeedHandler: Send market data
    FeedHandler->>DataType: Parse and normalize data
    DataType->>RedisCallback: Pass to callback
    RedisCallback->>RedisCallback: Convert to dict format
    RedisCallback->>Redis: Write to Redis using appropriate strategy
    
    note over RedisCallback,Redis: Data is stored using keys in format<br>"{type}-{exchange}-{symbol}"
```

Sources: [cryptofeed/backends/backend.py:91-125](), [cryptofeed/backends/redis.py:34-93]()

## Configuration and Usage

### Basic Configuration

The Redis Backend can be configured with the following parameters:

```python
RedisCallback(
    host='127.0.0.1',     # Redis server host
    port=6379,            # Redis server port
    socket=None,          # Unix socket path (alternative to host/port)
    key=None,             # Override the default key prefix
    none_to='None',       # Value to convert None to
    numeric_type=float    # Type for numeric values
)
```

Sources: [cryptofeed/backends/redis.py:16-31]()

### Example Usage

Here's how to use the Redis Backend with Cryptofeed:

```python
from cryptofeed import FeedHandler
from cryptofeed.backends.redis import TradeRedis, BookStream, BookRedis
from cryptofeed.defines import TRADES, L2_BOOK
from cryptofeed.exchanges import Coinbase, Binance

# Create FeedHandler with multiprocessing enabled
config = {'backend_multiprocessing': True}
f = FeedHandler(config=config)

# Add feeds with Redis callbacks
f.add_feed(Coinbase(
    channels=[TRADES, L2_BOOK],
    symbols=['BTC-USD'],
    callbacks={
        TRADES: TradeRedis(),                     # Store trades in Redis ZSet
        L2_BOOK: BookStream()                     # Store order books in Redis Stream
    }
))

f.add_feed(Binance(
    max_depth=10,
    symbols=['BTC-USDT'],
    channels=[L2_BOOK],
    callbacks={
        L2_BOOK: BookRedis(snapshots_only=True)   # Store only book snapshots in Redis ZSet
    }
))

# Run the feed handler
f.run()
```

Sources: [examples/demo_redis.py:13-25]()

## Special Features

### Order Book Handling

Order book data can be stored in three different ways:

1. **Full Updates and Deltas (Default)**: Stores both full snapshots and incremental updates
2. **Snapshots Only**: Stores only full order book snapshots
3. **Latest Snapshot Only**: Stores only the most recent snapshot as a key-value pair

Configuration options:

```python
BookRedis(
    snapshots_only=False,       # Store only snapshots (not deltas)
    snapshot_interval=1000,     # Store a snapshot every 1000 updates
    score_key='receipt_timestamp' # Score by receipt time instead of exchange time
)
```

Sources: [cryptofeed/backends/redis.py:112-139]()

### ZSet Score Key

For ZSet storage, you can specify which field to use as the score:

```python
TradeRedis(score_key='timestamp')  # Default is 'timestamp'
CandlesRedis(score_key='start')    # For candles, use the start time as score
```

Sources: [cryptofeed/backends/redis.py:35-43](), [examples/demo_redis.py:21]()

## Redis Data Format and Retrieval

### Data Format

Data in Redis is stored with the following key patterns:

- For all storage types: `{data_type}-{exchange}-{symbol}`
  - Example: `trades-COINBASE-BTC-USD`

Data values are stored differently depending on the storage strategy:

- **ZSet**: JSON-encoded strings as members, with timestamps as scores
- **Stream**: Field-value pairs with automatically generated IDs
- **Key-Value**: JSON-encoded strings

Sources: [cryptofeed/backends/redis.py:45-92]()

### Example Data Retrieval

Using Redis CLI or client libraries:

```
# Get trades for BTC-USD from Coinbase (ZSet)
ZRANGE trades-COINBASE-BTC-USD 0 -1 WITHSCORES

# Get order book updates from Coinbase (Stream)
XRANGE book-COINBASE-BTC-USD - +

# Get latest order book snapshot for BTC-USDT from Binance (Key)
GET book-BINANCE-BTC-USDT
```

## Performance Considerations

1. **Multiprocessing**: Enable with `backend_multiprocessing: True` in config for improved performance
2. **Snapshots vs. Deltas**: For order books, consider using `snapshots_only=True` if you don't need every update
3. **Connection Pooling**: Redis connections are efficiently managed and reused

Sources: [examples/demo_redis.py:14](), [cryptofeed/backends/redis.py:112-129]()

## Integration with Other Systems

The Redis Backend serves as an efficient intermediate storage solution that can be integrated with other systems:

```mermaid
flowchart LR
    subgraph "Cryptofeed Ecosystem"
        A["Exchange Data Sources"] --> B["FeedHandler"]
        B --> C["Data Processing"]
        C --> D["Redis Backend"]
        
        D --> E["Real-time Applications"]
        D --> F["Analytics Systems"]
        D --> G["Data Warehouses"]
        
        E -->|"Subscribe to streams"| H["Trading Algorithms"]
        E -->|"Monitor latest data"| I["Dashboards"]
        F -->|"Process historical data"| J["Backtesting"]
        G -->|"Archive data"| K["Long-term Storage"]
    end
```

Sources: [cryptofeed/backends/redis.py:1-204](), [examples/demo_redis.py:1-29]()

---

# Page: Time-Series Backends

# Time-Series Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS.md](AUTHORS.md)
- [INSTALL.md](INSTALL.md)
- [cryptofeed/backends/arctic.py](cryptofeed/backends/arctic.py)
- [cryptofeed/backends/gcppubsub.py](cryptofeed/backends/gcppubsub.py)
- [cryptofeed/backends/influxdb.py](cryptofeed/backends/influxdb.py)
- [cryptofeed/backends/kafka.py](cryptofeed/backends/kafka.py)
- [cryptofeed/backends/mongo.py](cryptofeed/backends/mongo.py)
- [cryptofeed/backends/quasardb.py](cryptofeed/backends/quasardb.py)
- [cryptofeed/backends/rabbitmq.py](cryptofeed/backends/rabbitmq.py)
- [cryptofeed/backends/socket.py](cryptofeed/backends/socket.py)
- [cryptofeed/backends/zmq.py](cryptofeed/backends/zmq.py)
- [examples/demo_arctic.py](examples/demo_arctic.py)
- [examples/demo_elastic.py](examples/demo_elastic.py)
- [examples/demo_influxdb.py](examples/demo_influxdb.py)
- [examples/demo_kafka.py](examples/demo_kafka.py)
- [examples/demo_quasardb.py](examples/demo_quasardb.py)
- [examples/demo_tcp.py](examples/demo_tcp.py)
- [examples/demo_udp.py](examples/demo_udp.py)
- [examples/demo_uds.py](examples/demo_uds.py)
- [examples/demo_zmq.py](examples/demo_zmq.py)
- [pyproject.toml](pyproject.toml)

</details>



## Introduction

This page documents the time-series database backends available in Cryptofeed. Time-series databases are optimized for storing and querying time-indexed data, making them ideal for cryptocurrency market data storage, analysis, and visualization. For information about message queue backends like Kafka and ZeroMQ, see [Message Queue Backends](#5.3).

The time-series backends in Cryptofeed include:
- InfluxDB
- Arctic (MongoDB-based)
- QuasarDB

These backends provide persistent storage optimized for time-series data while maintaining consistency with Cryptofeed's callback architecture.

## Architecture Overview

Time-series backends in Cryptofeed inherit from the base `BackendCallback` class which handles the standard callback interface and data type conversions. Each backend implements specific methods for formatting and writing data to their respective database systems.

### Time-Series Backend Architecture

```mermaid
flowchart TD
    FH["FeedHandler"] --> Feeds["Exchange Feeds"]
    Feeds --> Callbacks["Callbacks"]
    
    Callbacks --> B["BackendCallback"]
    
    B --> IB["InfluxDB Backends"]
    B --> AB["Arctic Backends"]
    B --> QB["QuasarDB Backends"]
    
    IB --> TI["TradeInflux"]
    IB --> FI["FundingInflux"]
    IB --> BI["BookInflux"]
    IB --> OII["OpenInterestInflux"]
    
    AB --> TA["TradeArctic"]
    AB --> FA["FundingArctic"]
    AB --> TIA["TickerArctic"]
    AB --> OIA["OpenInterestArctic"]
    
    QB --> TQ["TradeQuasar"]
    QB --> FQ["FundingQuasar"]
    QB --> BQ["BookQuasar"]
    QB --> OIQ["OpenInterestQuasar"]
```

Sources: [cryptofeed/backends/influxdb.py](), [cryptofeed/backends/arctic.py](), [cryptofeed/backends/quasardb.py]()

### Backend Class Hierarchy

```mermaid
classDiagram
    class BackendCallback {
        +write(data)
        +__call__(data)
    }
    class BackendQueue {
        +start()
        +stop()
        +write()
        +read_queue()
        +writer()
    }
    class HTTPCallback {
        +http_write()
    }
    
    BackendCallback <|-- ArcticCallback
    BackendCallback <|-- QuasarCallback
    BackendQueue <|-- HTTPCallback
    HTTPCallback <|-- InfluxCallback
    
    InfluxCallback <|-- TradeInflux
    InfluxCallback <|-- FundingInflux
    InfluxCallback <|-- BookInflux
    InfluxCallback <|-- TickerInflux
    
    ArcticCallback <|-- TradeArctic
    ArcticCallback <|-- FundingArctic
    ArcticCallback <|-- TickerArctic
    
    QuasarCallback <|-- TradeQuasar
    QuasarCallback <|-- FundingQuasar
    QuasarCallback <|-- BookQuasar
    QuasarCallback <|-- TickerQuasar
```

Sources: [cryptofeed/backends/influxdb.py](), [cryptofeed/backends/arctic.py](), [cryptofeed/backends/quasardb.py]()

## InfluxDB Backend

InfluxDB is a high-performance time-series database designed to handle high write and query loads. The Cryptofeed InfluxDB backend uses the HTTP API to write data to InfluxDB.

### Implementation Details

The InfluxDB backend is implemented in [cryptofeed/backends/influxdb.py](). The base class is `InfluxCallback`, which inherits from `HTTPCallback`. Specialized classes are provided for each data type:

| Class | Data Type | Default Key |
|-------|-----------|-------------|
| `TradeInflux` | Trades | 'trades' |
| `FundingInflux` | Funding | 'funding' |
| `BookInflux` | Order Books | 'book' |
| `TickerInflux` | Tickers | 'ticker' |
| `OpenInterestInflux` | Open Interest | 'open_interest' |
| `LiquidationsInflux` | Liquidations | 'liquidations' |
| `CandlesInflux` | Candles | 'candles' |

The InfluxDB schema uses the following structure:
- **Measurement**: Data Feed-Exchange (e.g., "trades-COINBASE")
- **Tags**: symbol
- **Fields**: timestamp, amount, price, and other data-specific fields

### Configuration

The InfluxDB backend requires the following parameters:

```python
InfluxCallback(
    addr: str,       # InfluxDB server address (e.g., "http://localhost:8086")
    org: str,        # Organization name
    bucket: str,     # Bucket name
    token: str,      # Authentication token
    key=None,        # Optional key override (default uses class-specific key)
    **kwargs         # Additional options
)
```

For order books, additional options are available:
```python
BookInflux(
    # ... basic parameters
    snapshots_only=False,      # Whether to store only snapshots
    snapshot_interval=1000     # Interval between snapshots
)
```

### Usage Example

```python
from cryptofeed import FeedHandler
from cryptofeed.backends.influxdb import TradeInflux, BookInflux, TickerInflux
from cryptofeed.defines import TRADES, L2_BOOK, TICKER
from cryptofeed.exchanges import Coinbase

INFLUX_ADDR = 'http://localhost:8086'
ORG = 'cryptofeed'
BUCKET = 'crypto'
TOKEN = 'YOUR_TOKEN'

f = FeedHandler()
f.add_feed(Coinbase(
    channels=[TRADES, L2_BOOK, TICKER], 
    symbols=['BTC-USD'], 
    callbacks={
        TRADES: TradeInflux(INFLUX_ADDR, ORG, BUCKET, TOKEN),
        L2_BOOK: BookInflux(INFLUX_ADDR, ORG, BUCKET, TOKEN),
        TICKER: TickerInflux(INFLUX_ADDR, ORG, BUCKET, TOKEN)
    }
))
f.run()
```

Sources: [cryptofeed/backends/influxdb.py](), [examples/demo_influxdb.py]()

## Arctic Backend

Arctic is a high-performance datastore for time series and tick data built on top of MongoDB. It's specifically designed for financial market data and provides versioning capabilities.

### Implementation Details

The Arctic backend is implemented in [cryptofeed/backends/arctic.py](). The base class is `ArcticCallback`, and specialized classes are provided for different data types:

| Class | Data Type | Default Key |
|-------|-----------|-------------|
| `TradeArctic` | Trades | 'trades' |
| `FundingArctic` | Funding | 'funding' |
| `TickerArctic` | Tickers | 'ticker' |
| `OpenInterestArctic` | Open Interest | 'open_interest' |
| `LiquidationsArctic` | Liquidations | 'liquidations' |
| `CandlesArctic` | Candles | 'candles' |

Note that order book backends are intentionally omitted because Arctic is not suitable for high-throughput data like order books. As noted in the code comments at [cryptofeed/backends/arctic.py:6-9]():

```
Book backends are intentionally left out here - Arctic cannot handle high throughput
data like book data. Arctic is best used for writing large datasets in batches.
```

The Arctic backend stores data as pandas DataFrames with a datetime index:
```python
df = pd.DataFrame({key: [value] for key, value in data.items()})
df['date'] = pd.to_datetime(df.timestamp, unit='s')
df['receipt_timestamp'] = pd.to_datetime(df.receipt_timestamp, unit='s')
df.set_index(['date'], inplace=True)
```

### Configuration

The Arctic backend requires the following parameters:

```python
ArcticCallback(
    library: str,          # Arctic library name
    host='127.0.0.1',      # MongoDB host
    key=None,              # Optional key override
    none_to=None,          # Value to replace None with
    numeric_type=float,    # Type for numeric values
    quota=0,               # Library quota (0 = unlimited)
    ssl=False,             # Use SSL for connection
    **kwargs               # Additional options including lib_type
)
```

### Usage Example

```python
from cryptofeed import FeedHandler
from cryptofeed.backends.arctic import TradeArctic, FundingArctic
from cryptofeed.defines import TRADES, FUNDING
from cryptofeed.exchanges import Bitmex

f = FeedHandler()
f.add_feed(Bitmex(
    channels=[TRADES, FUNDING], 
    symbols=['BTC-USD-PERP'], 
    callbacks={
        TRADES: TradeArctic('cryptofeed-data'),
        FUNDING: FundingArctic('cryptofeed-data')
    }
))
f.run()
```

Sources: [cryptofeed/backends/arctic.py](), [examples/demo_arctic.py]()

## QuasarDB Backend

QuasarDB is a distributed time-series database that provides high performance for large-scale time-series data storage and analytics.

### Implementation Details

The QuasarDB backend is implemented in [cryptofeed/backends/quasardb.py](). The base class is `QuasarCallback`, with specialized classes for different data types:

| Class | Data Type | Default Key |
|-------|-----------|-------------|
| `TradeQuasar` | Trades | 'trades' |
| `FundingQuasar` | Funding | 'funding' |
| `BookQuasar` | Order Books | 'book' |
| `TickerQuasar` | Tickers | 'ticker' |
| `OpenInterestQuasar` | Open Interest | 'open_interest' |
| `LiquidationsQuasar` | Liquidations | 'liquidations' |
| `CandlesQuasar` | Candles | 'candles' |

A unique feature of the QuasarDB backend is the table creation using custom queries for each data type. For example, the ticker table is created with:

```python
def _create_query(self):
    self.query = f'CREATE TABLE "{self.table}" (exchange SYMBOL(exchange), symbol SYMBOL(symbol), bid DOUBLE, ask DOUBLE, receipt_timestamp TIMESTAMP) SHARD_SIZE = {self.shard_size}'
```

The QuasarDB backend also has special handling for book data, storing only the best bid and ask prices and amounts rather than the full order book.

### Configuration

The QuasarDB backend requires the following parameters:

```python
QuasarCallback(
    uri="qdb://127.0.0.1:2836",   # QuasarDB server URI
    username="",                  # Authentication username
    private_key="",               # Authentication private key
    public_key="",                # Authentication public key
    none_to=None,                 # Value to replace None with
    shard_size=timedelta(minutes=15)  # Size of time shards
)
```

### Usage Example

```python
from cryptofeed import FeedHandler
from cryptofeed.backends.quasardb import TradeQuasar, TickerQuasar
from cryptofeed.defines import TRADES, TICKER
from cryptofeed.exchanges import Binance, Coinbase

f = FeedHandler()
f.add_feed(Binance(
    channels=[TICKER], 
    symbols=['BTC-USDT'], 
    callbacks={TICKER: TickerQuasar()}
))
f.add_feed(Coinbase(
    channels=[TRADES], 
    symbols=['BTC-USD'], 
    callbacks={TRADES: TradeQuasar()}
))
f.run()
```

Sources: [cryptofeed/backends/quasardb.py](), [examples/demo_quasardb.py]()

## Data Processing Flow

The following diagram illustrates how data flows from exchanges through Cryptofeed to time-series backends:

```mermaid
sequenceDiagram
    participant Exchange as "Exchange API"
    participant Feed as "Exchange Feed"
    participant FH as "FeedHandler"
    participant CB as "BackendCallback"
    participant DB as "Time-Series Database"
    
    Exchange->>Feed: Market data event
    Feed->>Feed: Normalize data
    Feed->>CB: Call callback with data
    CB->>CB: Format data for specific backend
    CB->>DB: Write data to database
    
    Note over CB,DB: Each backend implements its own formatting and writing logic
```

Sources: [cryptofeed/backends/influxdb.py](), [cryptofeed/backends/arctic.py](), [cryptofeed/backends/quasardb.py]()

## Comparative Analysis

When choosing a time-series backend for your application, consider these key differences:

| Feature | InfluxDB | Arctic | QuasarDB |
|---------|----------|--------|----------|
| **Underlying Storage** | Purpose-built time-series database | MongoDB | Distributed time-series database |
| **Best For** | High write throughput, flexible querying | Financial data, versioning | Large distributed datasets |
| **Order Book Support** | Yes | No (not recommended) | Yes (best bid/ask only) |
| **Data Format** | Line protocol | Pandas DataFrame | QuasarDB tables |
| **Query Language** | Flux, InfluxQL | Pandas/Python | SQL-like |
| **Sharding/Partitioning** | Built-in | Via MongoDB | Built-in (shard_size) |

## Installation

To use time-series backends, you need to install their dependencies:

```bash
# For InfluxDB
pip install cryptofeed[influx]

# For Arctic
pip install cryptofeed[arctic]

# For QuasarDB
pip install cryptofeed[quasardb]

# Or install all dependencies at once
pip install cryptofeed[all]
```

Sources: [INSTALL.md:30-54]()

## Best Practices

1. **Choose the right backend for your use case**:
   - InfluxDB: For high-throughput data with flexible querying needs
   - Arctic: For financial analysis with versioning requirements
   - QuasarDB: For distributed deployments and large datasets

2. **Consider data volume and retention**:
   - Set appropriate retention policies
   - For very high-frequency data like full order books, consider using snapshots

3. **Performance considerations**:
   - For InfluxDB, use appropriate indexing with tags
   - For Arctic, be aware of its limitations with high-throughput data
   - For all backends, batch operations when possible

4. **Error handling**:
   - Implement proper error handling for database connectivity issues
   - Consider using a message queue as a buffer for critical data

---

# Page: Message Queue Backends

# Message Queue Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cryptofeed/backends/arctic.py](cryptofeed/backends/arctic.py)
- [cryptofeed/backends/gcppubsub.py](cryptofeed/backends/gcppubsub.py)
- [cryptofeed/backends/influxdb.py](cryptofeed/backends/influxdb.py)
- [cryptofeed/backends/kafka.py](cryptofeed/backends/kafka.py)
- [cryptofeed/backends/mongo.py](cryptofeed/backends/mongo.py)
- [cryptofeed/backends/rabbitmq.py](cryptofeed/backends/rabbitmq.py)
- [cryptofeed/backends/socket.py](cryptofeed/backends/socket.py)
- [cryptofeed/backends/zmq.py](cryptofeed/backends/zmq.py)
- [examples/demo_arctic.py](examples/demo_arctic.py)
- [examples/demo_elastic.py](examples/demo_elastic.py)
- [examples/demo_influxdb.py](examples/demo_influxdb.py)
- [examples/demo_kafka.py](examples/demo_kafka.py)
- [examples/demo_tcp.py](examples/demo_tcp.py)
- [examples/demo_udp.py](examples/demo_udp.py)
- [examples/demo_uds.py](examples/demo_uds.py)
- [examples/demo_zmq.py](examples/demo_zmq.py)

</details>



## Purpose and Scope

This document details the message queue backends available in Cryptofeed for publishing market data to various message broker systems. Message queue backends provide a way to distribute market data to multiple consumers in a scalable and reliable manner. This document covers Kafka, ZeroMQ (ZMQ), RabbitMQ, Socket-based solutions (UDP/TCP/UDS), and Google Cloud Pub/Sub backends.

For information about time-series database backends like InfluxDB and Arctic, see [Time-Series Backends](#5.2).

## Overview

Message queue backends in Cryptofeed enable efficient distribution of market data from various exchanges to downstream applications that need to process this data. These backends implement a publisher-subscriber pattern, where Cryptofeed acts as the publisher of market data, and external systems can subscribe to receive this data.

```mermaid
flowchart TD
    subgraph "Cryptofeed"
        FH["FeedHandler"]
        Feed["Exchange Feed"]
        Callbacks["Data Callbacks"]
        BackendQueue["BackendQueue"]
    end
    
    subgraph "Message Queue Backends"
        Kafka["KafkaCallback"]
        ZMQ["ZMQCallback"]
        RabbitMQ["RabbitCallback"] 
        Socket["SocketCallback"]
        GCP["GCPPubSubCallback"]
    end
    
    subgraph "External Systems"
        Consumers["Data Consumers"]
    end
    
    Exchange["Exchange APIs"] --> Feed
    Feed --> Callbacks
    Callbacks --> BackendQueue
    BackendQueue --> Kafka
    BackendQueue --> ZMQ
    BackendQueue --> RabbitMQ
    BackendQueue --> Socket
    BackendQueue --> GCP
    
    Kafka --> Consumers
    ZMQ --> Consumers
    RabbitMQ --> Consumers
    Socket --> Consumers
    GCP --> Consumers
```

Sources: [cryptofeed/backends/kafka.py:21-108](), [cryptofeed/backends/zmq.py:16-38](), [cryptofeed/backends/rabbitmq.py:16-72](), [cryptofeed/backends/socket.py:42-102](), [cryptofeed/backends/gcppubsub.py:27-99]()

## Backend Architecture

All message queue backends in Cryptofeed share a common inheritance structure and pattern. They inherit from `BackendQueue` and implement specific interfaces for different data types.

```mermaid
classDiagram
    class BackendQueue {
        +read_queue()
        +start()
        +stop()
        +write()
        +writer()
    }
    
    class BackendCallback {
        +__call__(dtype, data)
    }
    
    class BackendBookCallback {
        +__call__(dtype, data)
    }
    
    BackendQueue <|-- KafkaCallback
    BackendQueue <|-- ZMQCallback
    BackendQueue <|-- SocketCallback
    BackendCallback <|-- RabbitCallback
    BackendBookCallback <|-- RabbitCallback
    BackendCallback <|-- GCPPubSubCallback
    BackendBookCallback <|-- GCPPubSubCallback
    
    KafkaCallback <|-- TradeKafka
    KafkaCallback <|-- FundingKafka
    KafkaCallback <|-- BookKafka
    KafkaCallback <|-- TickerKafka
    KafkaCallback <|-- OpenInterestKafka
    
    ZMQCallback <|-- TradeZMQ
    ZMQCallback <|-- FundingZMQ
    ZMQCallback <|-- BookZMQ
    ZMQCallback <|-- TickerZMQ
    
    SocketCallback <|-- TradeSocket
    SocketCallback <|-- BookSocket
    SocketCallback <|-- TickerSocket
```

Sources: [cryptofeed/backends/kafka.py:21-158](), [cryptofeed/backends/zmq.py:16-91](), [cryptofeed/backends/rabbitmq.py:16-119](), [cryptofeed/backends/socket.py:42-151](), [cryptofeed/backends/gcppubsub.py:27-149]()

## Common Backend Queue Mechanism

All message queue backends in Cryptofeed use an asynchronous queue mechanism for processing and forwarding data. The `BackendQueue` class provides a common interface with methods such as `read_queue()`, `start()`, `stop()`, and `writer()`. Each backend implements its own `writer()` method to handle the specifics of connecting to and writing data to the respective message queue system.

The typical flow of data through a backend queue is:

```mermaid
sequenceDiagram
    participant Exchange as Exchange Data
    participant Feed as Cryptofeed Feed
    participant Callback as Callback Function
    participant Queue as Backend Queue
    participant MQ as Message Queue System
    participant Consumer as Data Consumer
    
    Exchange->>Feed: Raw market data
    Feed->>Feed: Process & normalize data
    Feed->>Callback: Call data callback
    Callback->>Queue: Write data to queue
    Queue->>Queue: Format data for queue system
    Queue->>MQ: Write data to message queue
    MQ->>Consumer: Deliver data to consumers
```

Sources: [cryptofeed/backends/kafka.py:88-108](), [cryptofeed/backends/zmq.py:25-37](), [cryptofeed/backends/socket.py:74-102]()

## Kafka Backend

Kafka is a distributed streaming platform that provides high-throughput, fault-tolerant, publish-subscribe messaging. The `KafkaCallback` class in Cryptofeed uses the `aiokafka` library to connect to and publish data to a Kafka cluster.

### Configuration

The `KafkaCallback` accepts configuration options to be passed to the `AIOKafkaProducer`. These options include:

- `bootstrap_servers`: Comma-separated list of Kafka brokers
- `client_id`: Client identifier for Kafka connection
- `acks`: Number of acknowledgments needed before considering a message as sent
- `value_serializer`: Optional function to serialize message values (default is JSON)

### Key Methods

- `_connect()`: Establishes connection to Kafka cluster
- `topic()`: Determines the Kafka topic based on data (default: `{key}-{exchange}-{symbol}`)
- `partition_key()`: Optional key for message partitioning
- `writer()`: Main method for reading from queue and publishing to Kafka

### Example Usage

Here's how to use the Kafka backend with Cryptofeed:

```python
from cryptofeed import FeedHandler
from cryptofeed.backends.kafka import BookKafka, TradeKafka
from cryptofeed.defines import L2_BOOK, TRADES
from cryptofeed.exchanges import Coinbase

# Kafka configuration
kafka_config = {
    'bootstrap_servers': '127.0.0.1:9092',
    'acks': 1,
    'request_timeout_ms': 10000
}

# Create callbacks
callbacks = {
    TRADES: TradeKafka(client_id='Coinbase Trades', **kafka_config),
    L2_BOOK: BookKafka(client_id='Coinbase Book', **kafka_config)
}

# Add feed with callbacks
f = FeedHandler()
f.add_feed(Coinbase(channels=[TRADES, L2_BOOK], symbols=['BTC-USD'], callbacks=callbacks))
f.run()
```

Sources: [cryptofeed/backends/kafka.py:21-158](), [examples/demo_kafka.py:35-47]()

## ZeroMQ (ZMQ) Backend

ZeroMQ is a high-performance asynchronous messaging library. The `ZMQCallback` class in Cryptofeed uses the ZeroMQ PUB-SUB pattern to publish data that can be consumed by ZeroMQ subscribers.

### Configuration

The `ZMQCallback` accepts the following parameters:

- `host`: ZMQ host (default: `127.0.0.1`)
- `port`: ZMQ port (default: `5555`)
- `dynamic_key`: Whether to include exchange and symbol in the message key (default: `True`)

### Key Methods

- `writer()`: Connects to ZMQ socket and publishes data in the format `{key} {json_data}` or `{exchange}-{key}-{symbol} {json_data}` if `dynamic_key` is `True`

### Example Usage

```python
from cryptofeed import FeedHandler
from cryptofeed.backends.zmq import BookZMQ, TickerZMQ
from cryptofeed.defines import L2_BOOK, TICKER
from cryptofeed.exchanges import Coinbase, Kraken

f = FeedHandler()
f.add_feed(Kraken(channels=[L2_BOOK], symbols=['ETH-USD'], 
           callbacks={L2_BOOK: BookZMQ(port=5678)}))
f.add_feed(Coinbase(channels=[TICKER], symbols=['BTC-USD'], 
           callbacks={TICKER: TickerZMQ(port=5678)}))
f.run()
```

ZMQ subscribers can then listen for messages using:

```python
import zmq
ctx = zmq.Context.instance()
socket = ctx.socket(zmq.SUB)
socket.setsockopt(zmq.SUBSCRIBE, b'')  # Subscribe to all messages
socket.bind("tcp://127.0.0.1:5678")
```

Sources: [cryptofeed/backends/zmq.py:16-91](), [examples/demo_zmq.py:17-31]()

## RabbitMQ Backend

RabbitMQ is a message broker that implements the Advanced Message Queuing Protocol (AMQP). The `RabbitCallback` class in Cryptofeed uses the `aio_pika` library to connect to and publish data to a RabbitMQ server.

### Configuration

The `RabbitCallback` accepts the following parameters:

- `host`: RabbitMQ host (default: `localhost`)
- `queue_name`: RabbitMQ queue name (default: `cryptofeed`)
- `exchange_mode`: Whether to use exchange mode (default: `False`)
- `exchange_name`: Exchange name (default: `amq.topic`)
- `exchange_type`: Exchange type (default: `topic`)
- `routing_key`: Routing key for messages (default: `cryptofeed`)

### Key Methods

- `connect()`: Establishes connection to RabbitMQ server
- `write()`: Publishes data to RabbitMQ queue or exchange

Unlike other backends, `RabbitCallback` inherits directly from `BackendCallback` and not from `BackendQueue`, which means it uses a different pattern for publishing data.

Sources: [cryptofeed/backends/rabbitmq.py:16-119]()

## Socket Backend

The Socket backend allows publishing data over various socket protocols: UDP, TCP, and Unix Domain Sockets (UDS). The `SocketCallback` class provides a common interface for all socket types.

### Configuration

The `SocketCallback` accepts the following parameters:

- `addr`: Socket address in the format `<protocol>://<address>` (e.g., `tcp://127.0.0.1`, `udp://127.0.0.1`, `uds:///tmp/crypto.uds`)
- `port`: Port number (not required for UDS)
- `mtu`: Maximum transmission unit for UDP (default: `1400`)

### Key Methods

- `connect()`: Establishes connection based on socket type
- `writer()`: Reads from queue and writes to socket

### Example Usage

```python
from cryptofeed import FeedHandler
from cryptofeed.backends.socket import TradeSocket, BookSocket
from cryptofeed.defines import L2_BOOK, TRADES
from cryptofeed.exchanges import Coinbase

f = FeedHandler()
f.add_feed(Coinbase(
    channels=[L2_BOOK, TRADES], 
    symbols=['BTC-USD'],
    callbacks={
        TRADES: TradeSocket('tcp://127.0.0.1', port=8080),
        L2_BOOK: BookSocket('udp://127.0.0.1', port=5555)
    }
))
f.run()
```

Sources: [cryptofeed/backends/socket.py:42-151](), [examples/demo_udp.py:19-38](), [examples/demo_tcp.py:19-37](), [examples/demo_uds.py:20-38]()

## Google Cloud Pub/Sub Backend

Google Cloud Pub/Sub is a fully-managed real-time messaging service. The `GCPPubSubCallback` class in Cryptofeed uses the `gcloud.aio.pubsub` library for asynchronous publishing to Google Cloud Pub/Sub.

### Configuration

The `GCPPubSubCallback` accepts the following parameters:

- `topic`: Pub/Sub topic name (default: `cryptofeed-{key}`)
- `service_file`: Path to Google Cloud service account file
- `ordering_key`: Key for ordered delivery of messages

### Key Methods

- `get_topic()`: Creates or retrieves the Pub/Sub topic
- `get_client()`: Gets or creates a Pub/Sub client
- `write()`: Publishes data to the Pub/Sub topic

### Environment Requirements

To use this backend, you need to set the following environment variables:
- `GCP_PROJECT`: Google Cloud project ID
- `GOOGLE_APPLICATION_CREDENTIALS`: Path to service account key file (if not provided as parameter)

Sources: [cryptofeed/backends/gcppubsub.py:27-149]()

## Comparison of Message Queue Backends

| Backend | Library Used | Serialization | Use Cases | Configuration Complexity |
|---------|--------------|--------------|-----------|--------------------------|
| Kafka | aiokafka | JSON (default) | High-throughput, distributed systems | Medium-High |
| ZeroMQ | zmq.asyncio | JSON | Low-latency, in-memory messaging | Low |
| RabbitMQ | aio_pika | JSON | Reliable message delivery, complex routing | Medium |
| Socket | asyncio | JSON | Simple integration, custom protocols | Low |
| GCP Pub/Sub | gcloud.aio.pubsub | JSON | Cloud-native applications, global distribution | Medium-High |

## Book Data Handling

All message queue backends provide a specialized class for handling order book data (`BookXXX` classes). These classes inherit from `BackendBookCallback` and provide additional functionality for handling book snapshots and deltas:

- `snapshots_only`: Option to only send full book snapshots (default: `False`)
- `snapshot_interval`: Number of updates between full snapshots (default: `1000`)
- `snapshot_count`: Counter for tracking update count

This allows consumers to receive either all order book updates or periodic snapshots, depending on their requirements.

Sources: [cryptofeed/backends/kafka.py:119-127](), [cryptofeed/backends/zmq.py:51-58](), [cryptofeed/backends/rabbitmq.py:82-87](), [cryptofeed/backends/socket.py:112-119](), [cryptofeed/backends/gcppubsub.py:110-117]()

## Data Types Supported

All message queue backends in Cryptofeed support the following data types:

- Trades
- Funding
- Order Books
- Tickers
- Open Interest
- Liquidations
- Candles
- Order Information
- Transactions
- Balances
- Fills (some backends)
- Positions (some backends)

Each data type has a corresponding backend class (e.g., `TradeKafka`, `FundingZMQ`, `BookSocket`) that handles the specifics of formatting and publishing that type of data.

Sources: [cryptofeed/backends/kafka.py:111-158](), [cryptofeed/backends/zmq.py:39-91](), [cryptofeed/backends/rabbitmq.py:74-119](), [cryptofeed/backends/socket.py:104-151](), [cryptofeed/backends/gcppubsub.py:102-149]()

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.md](CHANGES.md)
- [README.md](README.md)
- [cryptofeed/exchanges/__init__.py](cryptofeed/exchanges/__init__.py)
- [cryptofeed/raw_data_collection.py](cryptofeed/raw_data_collection.py)
- [examples/demo_arctic.py](examples/demo_arctic.py)
- [examples/demo_elastic.py](examples/demo_elastic.py)
- [examples/demo_influxdb.py](examples/demo_influxdb.py)
- [examples/demo_kafka.py](examples/demo_kafka.py)
- [examples/demo_tcp.py](examples/demo_tcp.py)
- [examples/demo_udp.py](examples/demo_udp.py)
- [examples/demo_uds.py](examples/demo_uds.py)
- [examples/demo_zmq.py](examples/demo_zmq.py)
- [sample_data/POLONIEX.0](sample_data/POLONIEX.0)
- [sample_data/POLONIEX.ws.1.0](sample_data/POLONIEX.ws.1.0)
- [setup.py](setup.py)
- [tests/unit/test_exchange.py](tests/unit/test_exchange.py)
- [tools/generate_test_data.py](tools/generate_test_data.py)

</details>



This page covers advanced functionality and techniques for users who are already familiar with Cryptofeed's basic operations. Here you'll find information about sophisticated features that enable more complex use cases, performance optimization, and integration with other systems. For information about testing and playback, see [Testing and Playback](#6.1); for configuration management details, see [Configuration Management](#6.2).

## Raw Data Collection and Replay

Cryptofeed provides powerful capabilities for recording and replaying market data, which is invaluable for testing, development, and backtesting trading strategies without connecting to live exchanges.

### Recording Raw Exchange Data

You can record raw exchange data using the `AsyncFileCallback` class:

```python
from cryptofeed import FeedHandler
from cryptofeed.raw_data_collection import AsyncFileCallback
from cryptofeed.exchanges import Binance

# Initialize FeedHandler with raw data collection
fh = FeedHandler(raw_data_collection=AsyncFileCallback("./data_directory"))

# Add exchanges and configure as normal
fh.add_feed(Binance(symbols=['BTC-USDT'], channels=['trades', 'book']))
fh.run()
```

This will create files in the specified directory containing all raw messages from the exchange in a format that can be replayed later.

Sources: [cryptofeed/raw_data_collection.py:146-216](), [tools/generate_test_data.py:27-82]()

### Replaying Recorded Data

The `playback` function allows you to replay previously recorded data:

```python
from cryptofeed.raw_data_collection import playback
from cryptofeed.defines import BINANCE, L2_BOOK, TRADES

# Your callbacks
def trade_callback(t):
    print(f"Trade: {t}")

def book_callback(b):
    print(f"Book: {b}")

# Replay the data with your callbacks
results = playback(
    BINANCE, 
    ["./data_directory/binance.0", "./data_directory/binance.ws.0"], 
    callbacks={TRADES: trade_callback, L2_BOOK: book_callback}
)
```

This is extremely useful for:
- Testing trading strategies with real market data
- Developing and debugging code without live exchange connections
- Comparing algorithm performance with historical data

Sources: [cryptofeed/raw_data_collection.py:25-143](), [tests/unit/test_exchange.py:82-101]()

## Managing Multiple Exchange Feeds

In production environments, you'll often need to collect data from multiple exchanges simultaneously. Cryptofeed makes this straightforward but requires some understanding of resource management.

### Diagram: Multiple Exchange Configuration

```mermaid
graph TD
    User["Application Code"] -->|creates| FH["FeedHandler"]
    FH -->|manages| BN["Binance Feed"]
    FH -->|manages| CB["Coinbase Feed"]
    FH -->|manages| KR["Kraken Feed"]
    
    BN --> BNW["Binance\nWebSocket Connections"]
    CB --> CBW["Coinbase\nWebSocket Connections"]
    KR --> KRW["Kraken\nWebSocket Connections"]
    
    BNW -->|data| BNC["Callbacks\n(Trades, Books, etc.)"]
    CBW -->|data| CBC["Callbacks\n(Trades, Books, etc.)"]
    KRW -->|data| KRC["Callbacks\n(Trades, Books, etc.)"]
    
    BNC -->|processed data| BE["Backend Storage\nor Processing"]
    CBC -->|processed data| BE
    KRC -->|processed data| BE
```

Sources: [examples/demo_influxdb.py:20-28](), [examples/demo_zmq.py:33-43]()

### Example: Configuring Multiple Exchanges

```python
from cryptofeed import FeedHandler
from cryptofeed.exchanges import Binance, Coinbase, Kraken
from cryptofeed.defines import TRADES, L2_BOOK, TICKER

# Initialize callbacks
# ...

# Create FeedHandler and add multiple exchanges
f = FeedHandler()

# Add Binance with one set of symbols and channels
f.add_feed(Binance(
    symbols=['BTC-USDT', 'ETH-USDT'],
    channels=[L2_BOOK, TRADES],
    callbacks={
        L2_BOOK: book_callback_binance,
        TRADES: trade_callback_binance
    }
))

# Add Coinbase with different symbols
f.add_feed(Coinbase(
    symbols=['BTC-USD', 'ETH-USD'],
    channels=[TICKER, TRADES],
    callbacks={
        TICKER: ticker_callback,
        TRADES: trade_callback_coinbase
    }
))

# Add Kraken with yet another configuration
f.add_feed(Kraken(
    symbols=['XBT-USD', 'ETH-USD'],
    channels=[L2_BOOK],
    callbacks={
        L2_BOOK: book_callback_kraken
    }
))

f.run()
```

### Resource Considerations

When working with multiple exchanges:

1. **Connection Limits**: Some exchanges limit the number of concurrent connections from a single IP.
2. **Symbol Limits**: Exchanges often limit the number of symbols per connection.
3. **Memory Usage**: Order books for many symbols across multiple exchanges can consume significant memory.
4. **CPU Usage**: Processing high-frequency updates from multiple exchanges increases CPU load.

To manage these concerns, consider:

- Adding a delay between exchange startup to avoid rate limits:
```python
f.add_feed(Binance(..., startup_delay=5))  # 5 second delay before connecting
```

- Distributing feeds across multiple processes or machines for very large deployments.
- Using selective subscriptions (only subscribe to data you need).

Sources: [cryptofeed/exchanges/__init__.py:52-94](), [README.md:52-75]()

## Advanced Backend Usage

Cryptofeed supports numerous backends for storing and processing data. Beyond basic usage, you can customize these backends for specific needs or create your own.

### Diagram: Backend Data Flow

```mermaid
graph TD
    Feed["Exchange Feed"] -->|Raw Data| CB["Callback Handler"]
    CB -->|Processed Data| BQ["BackendQueue"]
    BQ -->|Writes to| BE["Storage Backend"]
    
    subgraph "Backend Implementations"
        Redis["Redis Backend"]
        Kafka["Kafka Backend"]
        ZMQ["ZeroMQ Backend"]
        Socket["Socket Backend"]
        InfluxDB["InfluxDB Backend"]
        Elastic["Elasticsearch Backend"]
        Postgres["PostgreSQL Backend"]
        Mongo["MongoDB Backend"]
        Arctic["Arctic Backend"]
        QuestDB["QuestDB Backend"]
    end
    
    BQ --> Redis
    BQ --> Kafka
    BQ --> ZMQ
    BQ --> Socket
    BQ --> InfluxDB
    BQ --> Elastic
    BQ --> Postgres
    BQ --> Mongo
    BQ --> Arctic
    BQ --> QuestDB
```

Sources: [examples/demo_influxdb.py:1-32](), [examples/demo_kafka.py:1-51](), [examples/demo_zmq.py:1-50](), [examples/demo_udp.py:1-59](), [examples/demo_tcp.py:1-52](), [examples/demo_uds.py:1-53](), [examples/demo_elastic.py:1-36](), [examples/demo_arctic.py:1-22]()

### Custom Backend Callbacks

You can create custom backend callbacks by extending the base callback classes:

```python
from cryptofeed.backends.kafka import TradeKafka
from typing import Optional

class CustomTradeKafka(TradeKafka):
    def topic(self, data: dict) -> str:
        # Customize topic based on exchange
        return f"{self.key}-{data['exchange']}"

    def partition_key(self, data: dict) -> Optional[bytes]:
        # Use symbol as partition key
        return f"{data['symbol']}".encode('utf-8')
```

This allows for customization of how data is routed and formatted before being sent to the backend.

Sources: [examples/demo_kafka.py:27-32]()

### Backend Queue Management

Most backends use an asynchronous queue system for better performance. You can configure queue behavior:

```python
from cryptofeed import FeedHandler
from cryptofeed.backends.redis import TradeRedis
from cryptofeed.defines import TRADES
from cryptofeed.exchanges import Coinbase

f = FeedHandler()
# Configure Redis backend with queue settings
f.add_feed(Coinbase(
    symbols=['BTC-USD'],
    channels=[TRADES],
    callbacks={
        TRADES: TradeRedis(
            host='127.0.0.1',
            port=6379,
            # Backend queue options
            sleep_interval=0.1,  # How often to check queue
            max_queue_size=10000,  # Max items before blocking
        )
    }
))
f.run()
```

Advanced queue options allow you to balance:
- Memory usage (larger queues use more memory)
- Performance (larger queues reduce blocking)
- Latency (how quickly data is written to the backend)

### Backend-Specific Features

Different backends offer unique capabilities:

#### Redis
- Option for streaming (XADD) or sorted sets (ZADD)
- Key customization and TTL settings
- Storing snapshots vs. deltas for order books

#### Kafka
- Topic naming strategies 
- Partition key configuration
- Producer configuration control
- Batching settings

```python
# Kafka advanced configuration
common_kafka_config = {
    'bootstrap_servers': '127.0.0.1:9092',
    'acks': 1,
    'request_timeout_ms': 10000,
    'connections_max_idle_ms': 20000,
}

callbacks = {
    TRADES: TradeKafka(client_id='Trades', **common_kafka_config)
}
```

#### InfluxDB
- Measurement naming
- Field customization
- Numeric type control
- Bucket management

#### ZeroMQ
- Pub/Sub pattern configuration 
- Port and binding options
- Message formatting

Sources: [examples/demo_zmq.py:17-31](), [examples/demo_kafka.py:35-42]()

## Multi-Connection and Performance Optimization

For high-performance applications, understanding Cryptofeed's connection management is crucial.

### Diagram: Connection Management Architecture

```mermaid
graph TD
    Feed["Exchange Feed"] -->|creates| CH["ConnectionHandler"]
    
    CH -->|manages| C1["Connection 1\n(symbols subset 1)"]
    CH -->|manages| C2["Connection 2\n(symbols subset 2)"]
    CH -->|manages| CN["Connection N\n(symbols subset N)"]
    
    C1 -->|subscribes to| WS1["WebSocket\nEndpoint"]
    C2 -->|subscribes to| WS2["WebSocket\nEndpoint"]
    CN -->|subscribes to| WSN["WebSocket\nEndpoint"]
    
    WS1 -->|data| MH["Message\nHandler"]
    WS2 -->|data| MH
    WSN -->|data| MH
    
    MH -->|processed\nevents| CB["Callbacks"]
```

Sources: [cryptofeed/raw_data_collection.py:48-56](), [cryptofeed/raw_data_collection.py:80-103]()

### Exchange Connection Limits

Many exchanges impose limits on:
- Number of connections from a single IP
- Number of subscriptions per connection
- Update frequency per connection

Cryptofeed automatically manages these limits by:
- Creating multiple connections when needed
- Distributing symbols across connections
- Handling subscription batching

For example, Binance limits 1024 streams per connection, so Cryptofeed will create additional connections when needed:

```python
# This will automatically create multiple connections if needed
f.add_feed(Binance(
    symbols=['BTC-USDT', 'ETH-USDT', ...200+ more symbols...],
    channels=[TRADES, L2_BOOK]
))
```

### Connection Monitoring and Recovery

Cryptofeed includes built-in connection monitoring that:
- Detects disconnections and stalled feeds
- Automatically reconnects when issues occur
- Implements exponential backoff for retry attempts

You can customize this behavior:

```python
from cryptofeed import FeedHandler
from cryptofeed.exchanges import Binance

f = FeedHandler()
f.add_feed(Binance(
    symbols=['BTC-USDT'],
    channels=['trades'],
    # Connection resilience settings
    timeout=120,           # Connection timeout in seconds
    retries=30,            # Number of retry attempts
    delay=10,              # Initial delay between retries
    retry_delay=10,        # Additional delay added per retry
))
f.run()
```

### Book Delta Processing

For order book updates, Cryptofeed offers delta processing to reduce bandwidth and CPU usage:

```python
from cryptofeed import FeedHandler
from cryptofeed.backends.redis import BookRedis
from cryptofeed.defines import L2_BOOK
from cryptofeed.exchanges import Coinbase

f = FeedHandler()
f.add_feed(Coinbase(
    symbols=['BTC-USD'],
    channels=[L2_BOOK],
    callbacks={
        L2_BOOK: BookRedis(
            host='127.0.0.1',
            # Book settings
            snapshots_only=False,      # Store delta updates, not just snapshots
            snapshot_interval=1000,    # Store a full snapshot every 1000 updates
        )
    }
))
f.run()
```

This allows for efficient storage and reconstruction of order books.

Sources: [CHANGES.md:105-106](), [CHANGES.md:207-209]()

## Integration with External Systems

Integrating Cryptofeed with external systems often requires custom processing logic and data transformations.

### Diagram: Integration Patterns

```mermaid
graph LR
    CF["Cryptofeed"] -->|Raw or\nProcessed Data| Int["Integration Layer"]
    Int -->|Transformed Data| Ext["External Systems"]
    
    subgraph "Integration Options"
        CB["Custom Callbacks"]
        BE["Backend Integration"]
        TP["Third-party Libraries"]
    end
    
    Int --> CB
    Int --> BE
    Int --> TP
    
    subgraph "External Systems"
        TS["Trading System"]
        DA["Data Analysis"]
        ML["Machine Learning"]
        DB["Databases"]
        MQ["Message Queues"]
    end
    
    Ext --> TS
    Ext --> DA
    Ext --> ML
    Ext --> DB
    Ext --> MQ
```

### Custom Data Transformations

When integrating with external systems, you often need to transform data:

```python
from cryptofeed import FeedHandler
from cryptofeed.defines import TRADES
from cryptofeed.exchanges import Coinbase
from datetime import datetime

# Custom callback that transforms trade data
def transform_trade(trade):
    # Transform to format needed by external system
    transformed = {
        'instrument_id': trade.symbol,
        'price': float(trade.price),
        'size': float(trade.amount),
        'side': trade.side,
        'trade_id': trade.id,
        'exchange_time': trade.timestamp,
        'received_time': trade.receipt_timestamp,
        'local_time': datetime.utcnow().timestamp()
    }
    
    # Send to external system...
    send_to_external_system(transformed)

# Set up feed with custom callback
f = FeedHandler()
f.add_feed(Coinbase(
    symbols=['BTC-USD'],
    channels=[TRADES],
    callbacks={TRADES: transform_trade}
))
f.run()
```

### Combining Multiple Backends

For complex applications, you may need to send the same data to multiple destinations:

```python
from cryptofeed import FeedHandler
from cryptofeed.backends.redis import TradeRedis
from cryptofeed.backends.influxdb import TradeInflux
from cryptofeed.defines import TRADES
from cryptofeed.exchanges import Binance

# Custom callback for real-time processing
def process_trade(trade):
    # Real-time processing logic
    print(f"Processing trade: {trade}")

# Set up multiple callbacks for the same data
f = FeedHandler()
f.add_feed(Binance(
    symbols=['BTC-USDT'],
    channels=[TRADES],
    callbacks={
        TRADES: [
            # Store in Redis
            TradeRedis(host='127.0.0.1'),
            # Store in InfluxDB
            TradeInflux('http://localhost:8086', 'org', 'bucket', 'token'),
            # Real-time processing
            process_trade
        ]
    }
))
f.run()
```

### Integration with asyncio Event Loop

For advanced applications, you might need to integrate Cryptofeed with an existing asyncio event loop:

```python
import asyncio
from cryptofeed import FeedHandler
from cryptofeed.exchanges import Coinbase

async def other_async_task():
    while True:
        print("Performing other async task...")
        await asyncio.sleep(1)

# Create and configure FeedHandler
f = FeedHandler()
f.add_feed(Coinbase(...))

# Get event loop
loop = asyncio.get_event_loop()

# Add other task to loop
loop.create_task(other_async_task())

# Run feed in existing loop
f.run(start_loop=False)
loop.run_forever()
```

This approach allows Cryptofeed to coexist with other async components in your application.

Sources: [README.md:177-179]()

## Working with REST APIs

While Cryptofeed primarily focuses on websocket feeds, it also provides REST API integration for historical data and other operations.

### Synchronous and Asynchronous REST Methods

Each exchange class provides both synchronous and asynchronous REST methods:

```python
from cryptofeed.exchanges import Binance

# Synchronous usage
candles = Binance.candles_sync('BTC-USDT', start='2023-01-01', end='2023-01-02')

# Asynchronous usage
async def get_candles():
    candles = await Binance.candles('BTC-USDT', start='2023-01-01', end='2023-01-02')
    return candles
```

Synchronous methods end with `_sync` while asynchronous methods don't have this suffix.

### REST API Authentication

For authenticated API calls, provide credentials in the exchange constructor:

```python
from cryptofeed.exchanges import Binance

binance = Binance(api_key="your_api_key", api_secret="your_api_secret")

# Use authenticated REST endpoints
await binance.place_order(symbol='BTC-USDT', side='BUY', order_type='LIMIT', 
                         amount='0.001', price='20000')
```

This allows you to use the same exchange instance for both websocket feeds and REST API calls.

Sources: [README.md:172-175](), [CHANGES.md:230-242]()

## Conclusion

This overview of advanced Cryptofeed usage covers the most important features for building sophisticated applications. For specific implementation details, refer to the relevant subsections in the documentation and the example code provided in the repository.

Remember that Cryptofeed is designed to be extended and customized, so don't hesitate to adapt the library to your specific needs by subclassing existing components or creating custom callbacks.

---

# Page: Testing and Playback

# Testing and Playback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cryptofeed/exchanges/__init__.py](cryptofeed/exchanges/__init__.py)
- [cryptofeed/raw_data_collection.py](cryptofeed/raw_data_collection.py)
- [examples/demo_check_trade_timestamps.py](examples/demo_check_trade_timestamps.py)
- [examples/demo_liquidations.py](examples/demo_liquidations.py)
- [sample_data/POLONIEX.0](sample_data/POLONIEX.0)
- [sample_data/POLONIEX.ws.1.0](sample_data/POLONIEX.ws.1.0)
- [tests/unit/test_exchange.py](tests/unit/test_exchange.py)
- [tools/generate_test_data.py](tools/generate_test_data.py)

</details>



This document describes Cryptofeed's testing infrastructure and the playback system for recording and replaying market data. The playback system enables deterministic testing of exchange integrations and provides a mechanism for backtesting trading strategies against historical market data.

## Overview

Cryptofeed's playback system consists of two main components:

1. **Data Recording**: Captures raw WebSocket and HTTP messages exchanged between Cryptofeed and exchanges
2. **Data Playback**: Replays recorded messages through the same processing pipeline as live data

This approach allows for consistent, reproducible testing and helps ensure that changes to the codebase don't break existing exchange integrations.

```mermaid
flowchart TD
    subgraph "Recording Phase"
        E1["Exchange APIs"] -->|"Real market data"| R["AsyncFileCallback"]
        R -->|"Write messages"| RF["Data Files"]
    end
    
    subgraph "Playback Phase"
        RF -->|"Read messages"| P["playback() function"]
        P -->|"Simulated data"| FH["FeedHandler"]
        FH -->|"Process data"| CB["Callbacks"]
    end
    
    style R fill:#f5f5f5,stroke:#333,stroke-width:1px
    style P fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [cryptofeed/raw_data_collection.py:25-143](), [tools/generate_test_data.py:1-85]()

## Playback System Architecture

The playback system simulates the behavior of real exchange connections by replacing the network layer with pre-recorded data files.

```mermaid
classDiagram
    class playback {
        +feed: str
        +filenames: list
        +callbacks: dict
        +config: str
        +Returns: dict
    }
    
    class FakeWS {
        +conn_type: str
        +uuid: str
        +cache: defaultdict
        +write()
        +read()
    }
    
    class AsyncFileCallback {
        +path: str
        +length: int
        +rotate: int
        +data: defaultdict
        +write()
        +__call__()
        +sync_callback()
    }
    
    playback --> FakeWS : creates
    AsyncFileCallback --> "Files" : writes to
    FakeWS --> "Files" : reads from
```

Sources: [cryptofeed/raw_data_collection.py:25-143]()

### Key Components

1. **`playback()` function**: The main entry point for replaying recorded market data
2. **`FakeWS` class**: An internal class that simulates a WebSocket connection
3. **`AsyncFileCallback` class**: Records WebSocket messages to files during data collection

The playback system intercepts both WebSocket and HTTP requests to fully simulate the exchange's behavior.

Sources: [cryptofeed/raw_data_collection.py:25-143]()

## Recording Market Data

The `AsyncFileCallback` class is used to record market data for later playback. This callback captures all WebSocket messages, HTTP requests/responses, and other relevant information.

### Using AsyncFileCallback

To record market data, you need to initialize the `FeedHandler` with the `AsyncFileCallback`:

```python
from cryptofeed import FeedHandler
from cryptofeed.raw_data_collection import AsyncFileCallback

# Initialize FeedHandler with raw data collection
fh = FeedHandler(raw_data_collection=AsyncFileCallback("./data_directory/"))

# Add feeds as usual
fh.add_feed(...)

# Run the feedhandler
fh.run()
```

### Data Format

The recorded data is stored in files with the following naming convention:
- Exchange connection data: `{exchange}.{count}`
- WebSocket messages: `{exchange}.ws.{count}`
- HTTP requests/responses: `{exchange}.http.{count}`

Each line in these files follows a specific format:
1. For WebSocket messages: `{timestamp}: {message}`
2. For HTTP requests: `{endpoint} -> {timestamp}: {data} [header: {header}]`
3. For WebSocket connections: `{endpoint} <-> {timestamp}`

A simplified example from a data file:

```
wss://ws.poloniex.com/ws/public <-> 1661123517.095489
wss://ws.poloniex.com/ws/public <- 1661123517.636833: {"event":"subscribe","channel":["trades"],"symbols":[...]}
1661123517.853288: {"event":"subscribe","channel":"trades","symbols":[...]}
```

Sources: [cryptofeed/raw_data_collection.py:146-216](), [sample_data/POLONIEX.ws.1.0:1-306]()

## Replaying Market Data

The `playback()` function simulates a real-time feed by replaying recorded messages.

### Using the Playback Function

```python
from cryptofeed.raw_data_collection import playback

# List of data files to replay
filenames = ["BINANCE.0", "BINANCE.ws.1", "BINANCE.http.1"]

# Optional custom callbacks
callbacks = {
    "TRADES": my_trade_callback,
    "L2_BOOK": my_book_callback
}

# Replay the data
results = playback("BINANCE", filenames, callbacks, config="config.yaml")

# Inspect results
print(f"Messages processed: {results['messages_processed']}")
print(f"Callbacks executed: {results['callbacks']}")
```

### How Playback Works

The playback process follows these steps:

1. Create a `FakeWS` instance that simulates a WebSocket connection
2. Parse the exchange subscription data from the files
3. Initialize the appropriate exchange feed with the subscription data
4. Connect the feed to the fake WebSocket
5. Feed recorded messages through the exchange's message handler
6. Track callback execution for validation

```mermaid
sequenceDiagram
    participant User as "Test Code"
    participant PB as "playback()"
    participant FakeWS as "FakeWS"
    participant Feed as "Exchange Feed"
    participant CB as "Callbacks"
    
    User->>PB: playback(exchange, files, callbacks)
    PB->>FakeWS: create
    PB->>Feed: initialize with subscription
    PB->>Feed: connect()
    Feed->>FakeWS: subscribe()
    
    loop For each message in files
        PB->>FakeWS: read message from file
        PB->>Feed: handler(message, timestamp)
        Feed->>Feed: parse message
        Feed->>CB: process data
        CB-->>PB: increment callback counter
    end
    
    PB->>User: return statistics
```

Sources: [cryptofeed/raw_data_collection.py:25-143]()

## Writing Tests with Playback

The playback system is extensively used in Cryptofeed's test suite to validate exchange integrations.

### Test Example

A typical test using the playback system looks like this:

```python
def test_exchange_playback(exchange):
    # Clear any cached symbol data
    Symbols.clear()
    
    # Find sample data files for the exchange
    pcap = glob.glob(f"sample_data/{exchange}.*")
    
    # Replay the data
    results = playback(exchange, pcap, config="tests/config_test.yaml")
    
    # Count the total messages in the files
    message_count = get_message_count(pcap)
    
    # Validate that all messages were processed
    assert results['messages_processed'] == message_count
    
    # Validate that the expected callbacks were executed
    assert lookup_table[exchange] == results['callbacks']
```

The test framework uses a lookup table to verify that the correct number of callbacks were executed for each data type (L2_BOOK, TRADES, etc.). This ensures that the exchange integration correctly processes all message types.

Sources: [tests/unit/test_exchange.py:82-101]()

## Generating Test Data

Cryptofeed includes tools for generating test data for all supported exchanges.

### The Sample Data Generation Tool

The `generate_test_data.py` script connects to exchanges, collects sample data, and verifies the data integrity:

1. It establishes connections to each exchange
2. Subscribes to relevant channels for a small set of symbols
3. Records data for a short period (typically 30 seconds)
4. Validates the recorded data files

This process creates a comprehensive set of test data that covers all supported exchanges and data types.

```mermaid
flowchart LR
    G["generate_test_data.py"] -->|"Connect to"| E["Exchange APIs"]
    G -->|"Configure"| FH["FeedHandler"]
    FH -->|"Initialize"| AFC["AsyncFileCallback"]
    E -->|"Send data"| FH
    FH -->|"Process data"| AFC
    AFC -->|"Write"| F["Sample Data Files"]
    G -->|"Verify"| F
```

Sources: [tools/generate_test_data.py:1-85]()

## Running Tests against Sample Data

The Cryptofeed test suite automatically runs tests against the sample data for all supported exchanges. This ensures that:

1. All exchange integrations work correctly
2. Changes to the codebase don't break existing exchange integrations
3. Message parsing is correct for all data types

The combination of data recording, playback, and automated testing provides a robust framework for maintaining and expanding Cryptofeed's exchange support.

Sources: [tests/unit/test_exchange.py:1-101]()

## Summary

Cryptofeed's testing and playback system provides:

1. A way to record real exchange data for testing
2. A mechanism to deterministically replay that data
3. Tools for validating exchange integrations 
4. A framework for backtesting trading strategies

This infrastructure is critical for ensuring the reliability of Cryptofeed's exchange integrations and provides valuable tools for developing and testing trading strategies against historical market data.

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.md](CHANGES.md)
- [README.md](README.md)
- [cryptofeed/__init__.py](cryptofeed/__init__.py)
- [cryptofeed/config.py](cryptofeed/config.py)
- [setup.py](setup.py)

</details>



This document explains how Cryptofeed's configuration system works and how to customize the behavior of the library. It covers global settings, exchange-specific options, and various ways to provide configuration data to Cryptofeed components.

## Configuration System Overview

Cryptofeed uses a flexible configuration system that allows settings to be provided via YAML files, Python dictionaries, or environment variables. The central component is the `Config` class defined in [cryptofeed/config.py:39-78](), which processes configuration inputs and makes them available throughout the system.

Configuration can affect the behavior of:
- Global system settings like logging and event loop selection
- Exchange-specific behaviors and connectivity options
- Backend data processing and storage options

```mermaid
graph TD
    User["User Application"] --> FileConfig["YAML Config File"]
    User --> DictConfig["Python Dictionary"]
    User --> EnvConfig["Environment Variable CRYPTOFEED_CONFIG"]
    
    FileConfig --> ConfigClass["Config(filepath)"]
    DictConfig --> ConfigClass["Config(dict)"]
    EnvConfig --> ConfigClass["Config()"]
    
    ConfigClass --> AttrDictClass["AttrDict"]
    AttrDictClass --> FeedHandler["FeedHandler"]
    FeedHandler --> Feeds["Feed Instances"]
    Feeds --> Exchanges["Exchange Classes"]
    FeedHandler --> Backends["Backend Systems"]
```

Sources: [cryptofeed/config.py:39-78](), [cryptofeed/__init__.py:7]()

## Configuration Processing

The `Config` class handles different types of inputs with the following behavior:

1. If a string is provided, it's treated as a file path to a YAML configuration file
2. If a dictionary is provided, it's used directly as configuration
3. If another `Config` object is provided, its configuration is copied
4. If nothing is provided, it checks for the `CRYPTOFEED_CONFIG` environment variable
5. If none of the above provides configuration, default values are used

The configuration is stored in an `AttrDict` object [cryptofeed/config.py:15-36](), which allows both dictionary-style access (`config['key']`) and attribute-style access (`config.key`).

```mermaid
sequenceDiagram
    participant User as "User Application"
    participant Config as "Config Class"
    participant AttrDict as "AttrDict Class"
    participant YAML as "YAML Parser"
    
    User->>Config: Config("config.yaml")
    activate Config
    Config->>YAML: safe_load(file)
    YAML-->>Config: parsed_yaml_data
    Config->>AttrDict: AttrDict(parsed_yaml_data)
    AttrDict-->>Config: config_object
    Config-->>User: config_object
    deactivate Config
    
    User->>Config: Config(dict_config)
    activate Config
    Config->>AttrDict: AttrDict(dict_config)
    AttrDict-->>Config: config_object
    Config-->>User: config_object
    deactivate Config
    
    User->>Config: Config()
    activate Config
    Config->>Config: Check CRYPTOFEED_CONFIG env var
    alt CRYPTOFEED_CONFIG exists
        Config->>YAML: safe_load(env_file)
        YAML-->>Config: parsed_yaml_data
        Config->>AttrDict: AttrDict(parsed_yaml_data)
    else No environment variable
        Config->>AttrDict: AttrDict(_default_config)
    end
    AttrDict-->>Config: config_object
    Config-->>User: config_object
    deactivate Config
```

Sources: [cryptofeed/config.py:39-78]()

## Configuration Options

### Default Configuration

Cryptofeed includes the following default configuration options:

```python
_default_config = {
    'uvloop': True, 
    'log': {
        'filename': 'feedhandler.log', 
        'level': 'WARNING'
    }
}
```

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `uvloop` | Boolean | `True` | Enables or disables uvloop for improved performance |
| `log.filename` | String | `'feedhandler.log'` | Name of the log file |
| `log.level` | String | `'WARNING'` | Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL) |

Sources: [cryptofeed/config.py:12]()

### Additional Configuration Options

The following options are supported based on the changelog entries:

| Option | Type | Description | Introduced in Version |
|--------|------|-------------|----------------------|
| `invalid_symbols` | Boolean | Allows subscription to symbols that might not be officially supported | 2.2.2 |
| `http_proxy` | String | Specifies HTTP proxy for feed connections | 1.9.3 |
| `timeout` | Number | Connection timeout settings | Various |
| `sandbox`/`testnet` | Boolean | Enable test environments for certain exchanges | Various |

Sources: [CHANGES.md:89-90](), [CHANGES.md:62-66](), [CHANGES.md:130-134](), [CHANGES.md:272-273]()

## Configuring Cryptofeed

### Using a YAML File

You can provide a YAML file path to the `Config` class:

```python
from cryptofeed.config import Config

config = Config("config.yaml")
```

Example YAML file:

```yaml
uvloop: true
log:
  filename: custom_logfile.log
  level: INFO
http_proxy: http://proxy.example.com:8080
```

Sources: [cryptofeed/config.py:44-48]()

### Using Environment Variables

Set the `CRYPTOFEED_CONFIG` environment variable to the path of a YAML configuration file:

```bash
export CRYPTOFEED_CONFIG=/path/to/config.yaml
```

Then create a `Config` object without arguments:

```python
from cryptofeed.config import Config

config = Config()  # Will use the file specified in CRYPTOFEED_CONFIG
```

Sources: [cryptofeed/config.py:57-61]()

### Using a Dictionary

Provide a dictionary to the `Config` class:

```python
from cryptofeed.config import Config

config_dict = {
    'uvloop': True,
    'log': {
        'filename': 'custom_log.log',
        'level': 'INFO'
    }
}

config = Config(config_dict)
```

Sources: [cryptofeed/config.py:51-53]()

## Using Configuration with Cryptofeed Components

### With FeedHandler

Pass configuration to the FeedHandler when initializing:

```python
from cryptofeed import FeedHandler
from cryptofeed.config import Config

config = Config("config.yaml")
fh = FeedHandler(config=config)
```

### With Exchange Feeds

Pass configuration to exchange feeds:

```python
from cryptofeed import FeedHandler
from cryptofeed.exchanges import Binance
from cryptofeed.defines import TRADES
from cryptofeed.config import Config

config = Config("config.yaml")
fh = FeedHandler(config=config)
fh.add_feed(Binance(
    symbols=['BTC-USDT'], 
    channels=[TRADES], 
    config=config
))
```

## Configuration Examples

### Basic Configuration Example

```python
from cryptofeed import FeedHandler
from cryptofeed.exchanges import Coinbase, Binance
from cryptofeed.defines import TRADES
from cryptofeed.config import Config

# Create a configuration with custom log settings
config = Config({
    'log': {
        'filename': 'crypto_feed.log',
        'level': 'INFO'
    }
})

# Function to handle trade data
def trade_callback(t):
    print(f"Trade: {t}")

# Create a feed handler with the configuration
fh = FeedHandler(config=config)

# Add exchange feeds
fh.add_feed(Coinbase(symbols=['BTC-USD'], channels=[TRADES], callbacks={TRADES: trade_callback}))
fh.add_feed(Binance(symbols=['BTC-USDT'], channels=[TRADES], callbacks={TRADES: trade_callback}))

# Run the feed handler
fh.run()
```

### Exchange-specific Configuration

```python
from cryptofeed import FeedHandler
from cryptofeed.exchanges import Binance
from cryptofeed.defines import TRADES
from cryptofeed.config import Config

# Create exchange-specific configuration
config = Config({
    'invalid_symbols': True,  # Allow potentially invalid symbols
    'http_proxy': 'http://proxy.example.com:8080'  # Use a proxy for connections
})

def trade_callback(t):
    print(f"Trade: {t}")

fh = FeedHandler(config=config)
fh.add_feed(Binance(
    symbols=['CUSTOM-SYMBOL-USDT'],
    channels=[TRADES],
    callbacks={TRADES: trade_callback},
    config=config
))

fh.run()
```

### Backend-specific Configuration

```python
from cryptofeed import FeedHandler
from cryptofeed.exchanges import Coinbase
from cryptofeed.defines import TRADES
from cryptofeed.backends.redis import TradeRedis
from cryptofeed.config import Config

# Configure Redis backend settings
config = Config({
    'redis': {
        'host': 'redis-server',
        'port': 6379,
        'db': 0
    }
})

fh = FeedHandler(config=config)
fh.add_feed(Coinbase(
    symbols=['BTC-USD'],
    channels=[TRADES],
    callbacks={TRADES: TradeRedis(config=config)}
))

fh.run()
```

## Environment Variable Overrides

Some Cryptofeed options can be overridden with environment variables regardless of the configuration:

| Environment Variable | Purpose |
|---------------------|---------|
| `CRYPTOFEED_CONFIG` | Path to a YAML configuration file |
| `CRYPTOFEED_LOG_LEVEL` | Override the log level setting |
| `CRYPTOFEED_LOG_FILENAME` | Override the log filename setting |

Sources: [cryptofeed/config.py:57-61](), [CHANGES.md:167]()

## Backend-specific Configuration

Each backend may support additional configuration options specific to its requirements. For example:

- Redis: host, port, db, password
- Kafka: bootstrap_servers, topic_prefix
- MongoDB: host, port, db_name
- PostgreSQL: host, port, db_name, user, password
- InfluxDB: host, port, username, password

For details on backend-specific configuration, refer to the documentation for each backend in the cryptofeed/backends directory.