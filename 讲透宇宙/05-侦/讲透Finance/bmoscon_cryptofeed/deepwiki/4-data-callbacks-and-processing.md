<!-- source: DeepWiki mcp.deepwiki.com · repo bmoscon/cryptofeed · page 4 Data Callbacks and Processing · fetched 2026-11-12 -->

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

