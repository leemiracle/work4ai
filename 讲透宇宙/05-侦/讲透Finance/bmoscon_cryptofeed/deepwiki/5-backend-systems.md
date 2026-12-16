<!-- source: DeepWiki mcp.deepwiki.com · repo bmoscon/cryptofeed · page 5 Backend Systems · fetched 2026-11-12 -->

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

