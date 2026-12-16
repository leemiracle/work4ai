<!-- source: DeepWiki mcp.deepwiki.com · repo bmoscon/cryptofeed · page 6 Advanced Usage · fetched 2026-11-12 -->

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

