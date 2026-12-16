<!-- source: DeepWiki mcp.deepwiki.com · repo nautechsystems/nautilus_trader · page 3 Data System · fetched 2026-11-12 -->

# Data System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/backtest/src/data_client.rs](crates/backtest/src/data_client.rs)
- [crates/common/src/actor/data_actor.rs](crates/common/src/actor/data_actor.rs)
- [crates/common/src/actor/tests.rs](crates/common/src/actor/tests.rs)
- [crates/common/src/msgbus/switchboard.rs](crates/common/src/msgbus/switchboard.rs)
- [crates/common/src/python/actor.rs](crates/common/src/python/actor.rs)
- [crates/data/src/client.rs](crates/data/src/client.rs)
- [crates/data/src/engine/book.rs](crates/data/src/engine/book.rs)
- [crates/data/src/engine/mod.rs](crates/data/src/engine/mod.rs)
- [crates/system/src/trader.rs](crates/system/src/trader.rs)
- [crates/trading/src/python/algorithm.rs](crates/trading/src/python/algorithm.rs)
- [crates/trading/src/python/strategy.rs](crates/trading/src/python/strategy.rs)
- [crates/trading/src/strategy/config.rs](crates/trading/src/strategy/config.rs)
- [crates/trading/src/strategy/core.rs](crates/trading/src/strategy/core.rs)
- [crates/trading/src/strategy/mod.rs](crates/trading/src/strategy/mod.rs)
- [docs/concepts/custom_data.md](docs/concepts/custom_data.md)
- [docs/concepts/data/bar.md](docs/concepts/data/bar.md)
- [docs/concepts/data/funding_rate_update.md](docs/concepts/data/funding_rate_update.md)
- [docs/concepts/data/index.md](docs/concepts/data/index.md)
- [docs/concepts/data/index_price_update.md](docs/concepts/data/index_price_update.md)
- [docs/concepts/data/instrument_close.md](docs/concepts/data/instrument_close.md)
- [docs/concepts/data/instrument_status.md](docs/concepts/data/instrument_status.md)
- [docs/concepts/data/mark_price_update.md](docs/concepts/data/mark_price_update.md)
- [docs/concepts/data/option_greeks.md](docs/concepts/data/option_greeks.md)
- [docs/concepts/data/order_book_delta.md](docs/concepts/data/order_book_delta.md)
- [docs/concepts/data/order_book_deltas.md](docs/concepts/data/order_book_deltas.md)
- [docs/concepts/data/quote_tick.md](docs/concepts/data/quote_tick.md)
- [python/nautilus_trader/common/__init__.pyi](python/nautilus_trader/common/__init__.pyi)
- [python/nautilus_trader/trading/__init__.pyi](python/nautilus_trader/trading/__init__.pyi)
- [python/tests/unit/backtest/test_backtest_engine_exec_algorithms.py](python/tests/unit/backtest/test_backtest_engine_exec_algorithms.py)
- [python/tests/unit/common/test_actor.py](python/tests/unit/common/test_actor.py)
- [python/tests/unit/trading/test_trading.py](python/tests/unit/trading/test_trading.py)

</details>



The Data System in NautilusTrader manages all aspects of market data ingestion, processing, aggregation, storage, and retrieval. It provides a unified architecture that supports both live streaming market data and historical backtesting through consistent interfaces. The system orchestrates the flow of data from external data sources such as exchanges, data providers, and historical files, through processing pipelines, and finally to consumers including strategies, actors, and indicators.

This data infrastructure is critical for providing timely, accurate, and enriched market information upon which trading strategies and execution components depend. It integrates tightly with the broader platform, aligning with the message bus, caching layers, and persistence backends.

For related systems, refer to the [Execution System](#5) for order management and execution, the [Trading Components](#4) for strategy logic consuming data, and the [Backtesting System](#6) for historical simulation.

---

## Architecture Overview

At a high level, the Data System utilizes the `DataEngine` as the central orchestrator, which manages data clients connecting to data providers, routes data and subscription commands, processes aggregation and order book updates, and publishes processed data via the message bus to subscribers.

### Component Interaction Diagram

```mermaid
graph TB
    subgraph "Data Sources"
        LiveDataClient["LiveDataClient (crates/data/src/client.rs)"]
        BacktestDataClient["BacktestMarketDataClient (crates/backtest/src/data_client.rs)"]
        ParquetCatalog["ParquetDataCatalog (crates/persistence/src/backend/catalog.rs)"]
    end

    subgraph "Core Data Engine"
        DataEngineRust["DataEngine (crates/data/src/engine/mod.rs)"]
        DataEngineCython["DataEngine (nautilus_trader/data/engine.pyx)"]
    end

    subgraph "Processing Components"
        BarAggregator["BarAggregator (crates/data/src/aggregation.rs & nautilus_trader/data/aggregation.pyx)"]
        OrderBook["OrderBook Management (crates/model/src/data/orderbook.rs)"]
    end

    subgraph "Messaging and State"
        MessageBus["MessageBus (crates/common/src/msgbus/switchboard.rs)"]
        Cache["Cache (crates/common/src/cache.rs)"]
    end

    subgraph "Consumers"
        ActorRust["DataActor (crates/common/src/actor/data_actor.rs)"]
        ActorPython["Actor (nautilus_trader/common/actor.pyx)"]
        Strategy["Strategy (crates/trading/src/strategy.rs)"]
        Indicator["Indicator (crates/indicator/src/lib.rs)"]
    end

    LiveDataClient --> DataEngineRust
    BacktestDataClient --> DataEngineRust
    ParquetCatalog --> BacktestDataClient

    DataEngineRust --> BarAggregator
    DataEngineRust --> OrderBook
    BarAggregator --> MessageBus
    OrderBook --> MessageBus
    DataEngineRust --> MessageBus
    MessageBus --> Cache

    MessageBus --> ActorRust
    MessageBus --> ActorPython
    MessageBus --> Strategy
    MessageBus --> Indicator
```

This diagram shows data entering the system primarily via live market data clients or backtest clients (which may load data from the Parquet-backed catalog). The `DataEngine` orchestrates data flow and commands, relying on aggregators and order book updaters for processing. The processed data and events are published on the message bus, with the cache maintaining an internal snapshot of known state. Consumers including actors, strategies, and indicators subscribe to the bus for market updates.

**Sources:** [crates/data/src/engine/mod.rs:16-170](), [crates/data/src/client.rs:58-91](), [crates/common/src/actor/data_actor.rs:1-300](), [crates/common/src/msgbus/switchboard.rs:1-150](), [crates/persistence/src/backend/catalog.rs:15-35](), [nautilus_trader/data/engine.pyx:16-30]()

---

## DataEngine - Central Orchestrator

The `DataEngine` is the heart of the Data System, implemented primarily in Rust for performance and concurrency. It manages an internal set of `DataClientAdapter`s—each adapter wrapping a subscription-capable data client—and routes `DataCommand` messages for subscriptions, unsubscriptions, and requests to the appropriate client. It processes incoming `DataResponse` events such as trades, quotes, bars, order book deltas, and custom data.

The engine adopts a fan-in/fan-out messaging pattern to handle commands and responses efficiently, maintaining internal subscription registries, routing maps keyed by venue, and managing aggregates such as bars and order books [crates/data/src/engine/mod.rs:16-170](). 

An older Python/Cython `DataEngine` implementation also exists for backward compatibility but the Rust-native engine is the recommended production path offering better scalability and reliability.

Detailed design covering queue processing, subscription management, and routing is documented in [DataEngine Architecture](#3.1).

**Sources:** [crates/data/src/engine/mod.rs:16-170](), [nautilus_trader/data/engine.pyx:143-260]()

---

## Data Client and Adapter Framework

Data clients encapsulate protocols for connecting and subscribing to market data sources. The `DataClientAdapter` manages a dynamic client instance implementing the base `DataClient` trait, tracking active subscriptions across multiple market data types and forwarding `SubscribeCommand` or `UnsubscribeCommand` messages.

Typical client types include:

- `LiveDataClient` connecting to live venues via WebSocket or REST,
- `BacktestMarketDataClient` simulating historical streams,
- Venue adapters implementing exchange-specific feeding and normalization logic.

Clients support subscribing to data streams like trades, quotes, order book deltas/snapshots, bars, option chains, funding rates, and custom data [crates/data/src/client.rs:60-155](). The `DataEngine` directs client commands based on routing maps by venue and client ID.

The framework ensures consistent subscription lifecycle handling and data response construction usable by the rest of the system.

For full interface and extension details, see [Data Client and Adapter Framework](#3.2).

**Sources:** [crates/data/src/client.rs:50-155]()

---

## Actors and Component Lifecycle

Actors represent modular, event-driven components that consume market data and potentially emit signals or commands. Built on the actor model, the `DataActor` and `DataActorCore` classes in Rust provide efficient implementations with comprehensive data subscription APIs, lifecycle hooks, and indicator registration [crates/common/src/actor/data_actor.rs:150-300]().

Python bindings enable usage of actors in Python with fully integrated command and event handling [crates/common/src/python/actor.rs:10-200]().

Actors receive data events such as trades, quotes, bars, order book updates, and custom data, reacting with internal state changes, signal generation, or further subscriptions. Lifecycle management supports states like registered, started, stopped, and removed, aligning with the component state machine used across NautilusTrader.

This model facilitates building reusable data processing or signal generation components independent of trading logic.

For actor creation, lifecycle, and integration, see [Actors and Component Lifecycle](#3.3).

**Sources:** [crates/common/src/actor/data_actor.rs:100-300](), [crates/common/src/python/actor.rs:10-200]()

---

## Bar Aggregation System

The bar aggregation subsystem converts tick-level market data into aggregated bar representations for analysis and trading signals. Aggregation types include:

- Tick bars,
- Volume bars,
- Value bars,
- Time bars,
- Imbalance bars (tick, volume, value),
- Runs bars (price movements).

Implementations exist in Rust (with aggregators like `TickBarAggregator`, `VolumeBarAggregator`, `RenkoBarAggregator`) offering high-performance streaming aggregation [crates/data/src/aggregation.rs:138-190]() as well as in Cython for legacy or Python-based workflows [nautilus_trader/data/aggregation.pyx](). This dual implementation enables flexible deployment scenarios.

The `BarBuilder` holds intermediate aggregation state (open, high, low, close, volume, etc.) and updates bars with incoming tick data. Continuous futures adjustment modes (e.g., backward spread, forward ratio) are supported to ensure smooth bar values across contract rollovers [crates/data/src/engine/requests.rs:118-130]().

For detailed aggregation mechanics, typologies, and custom aggregation support, see [Bar Aggregation System](#3.4).

**Sources:** [crates/data/src/aggregation.rs:130-190](), [crates/data/src/engine/requests.rs:118-130](), [nautilus_trader/data/aggregation.pyx]()

---

## Order Book Management

The system maintains live order book state with implementations supporting Level 1 (top-of-book), Level 2 (market by price), and Level 3 (market by order) order books [crates/model/src/data/orderbook.rs:10-100](). Incremental updates are received as `OrderBookDelta` messages representing insertions, updates, and removals in the order book.

Snapshot management uses bitmask flags to mark last updates and boundaries (`F_LAST`, `F_SNAPSHOT`) ensuring correct state reconstruction [crates/model/src/data/mod.rs:44-44](). 

An `OwnOrderBook` tracks user-specific orders separately to aid strategy decision making and execution logic.

For delta semantics, snapshot boundaries, and reconstruction techniques underlying order book updates, see [Order Book Management](#3.5).

**Sources:** [crates/model/src/data/orderbook.rs:10-100](), [crates/model/src/data/mod.rs:40-50]()

---

## Data Catalog and Parquet Storage

Historical and persistent data storage is managed by the Data Catalog subsystem, built around Apache Parquet file storage optimized for analytics and efficient retrieval [crates/persistence/src/backend/catalog.rs:15-35]().

Data is organized in a hierarchical structure on object storage or file systems:

```
data/
├── quotes/
│   └── INSTRUMENT_ID/
│       └── start_ts-end_ts.parquet
├── trades/
│   └── INSTRUMENT_ID/
│       └── start_ts-end_ts.parquet
└── bars/
    └── INSTRUMENT_ID/
        └── start_ts-end_ts.parquet
```

Key catalog features include:

- Integration with object store backends (local, S3/MinIO, etc.),
- Data consolidation merges to reduce file counts,
- Data validation on load ensuring timestamp ordering and interval disjointness,
- Serialization through Apache Arrow, with additional support for Cap'n Proto (Capnp) and Simple Binary Encoding (SBE) formats,
- Custom data type support with Python `@customdataclass_pyo3` and Rust `#[custom_data]` macros [crates/persistence/src/backend/catalog_operations.rs:10-120]().

The catalog supports both loading data for backtesting and persisting live market data streams, tightly coupled with the `DataEngine` orchestrator.

For detailed design, file layouts, query interfaces, and persistence backend internals, see [Data Catalog and Parquet Storage](#3.6).

**Sources:** [crates/persistence/src/backend/catalog.rs:15-35](), [crates/persistence/src/backend/catalog_operations.rs:10-120]()

---

# Summary of Data System Subpages

| Subpage | Description |
|---------|-------------|
| [DataEngine Architecture](#3.1) | Detailed design of the `DataEngine`: fan-in/fan-out message routing, queue processing, subscription management, and routing across Rust and Python implementations. |
| [Data Client and Adapter Framework](#3.2) | Interfaces, base classes, and lifecycle of data clients and adapters, including live and backtest data clients and venue-specific protocols. |
| [Actors and Component Lifecycle](#3.3) | Actor base classes with data event handling, signal publishing, indicator registration, lifecycle management, for Rust and Python actors. |
| [Bar Aggregation System](#3.4) | Description of various bar aggregation types and mechanisms, continuous futures price adjustments, implementations in Rust and Cython. |
| [Order Book Management](#3.5) | Order book types (L1/L2/L3), order book delta processing, snapshot semantics, `OwnOrderBook` for user-side tracking, and reconstruction techniques. |
| [Data Catalog and Parquet Storage](#3.6) | ParquetDataCatalog design, Arrow and Capnp/SBE serialization formats, object store integration, data consolidation, custom datatype support, and Rust persistence backend. |

Each subpage provides deep technical content on its respective subsystem, supporting modular exploration.

---

# Bridging System and Code Entities

## Core Data System Components to Code Modules

```mermaid
graph TD
    DataSystem["Data System"]

    DataSystem --> DataEngine["DataEngine (crates/data/src/engine/mod.rs)"]
    DataSystem --> DataClients["DataClientAdapter (crates/data/src/client.rs)"]
    DataSystem --> Actors["DataActor / Actor (crates/common/src/actor/data_actor.rs / nautilus_trader/common/actor.pyx)"]
    DataSystem --> BarAgg["BarAggregator (crates/data/src/aggregation.rs)"]
    DataSystem --> OrderBook["OrderBook & OrderBookDelta (crates/model/src/data/orderbook.rs & crates/model/src/data/mod.rs)"]
    DataSystem --> DataCatalog["ParquetDataCatalog (crates/persistence/src/backend/catalog.rs)"]

    DataEngine -.-> DataClients
    DataEngine -.-> BarAgg
    DataEngine -.-> OrderBook
    DataEngine -.-> DataCatalog

    Actors --> DataEngine
    Actors --> DataClients

    BarAgg --> DataEngine
    OrderBook --> DataEngine
    DataCatalog --> DataEngine
```

This association shows system components with their primary implementation modules and crates, facilitating codebase navigation.

---

## Subscription Command Workflow

```mermaid
sequenceDiagram
    participant StrategyActor as "Actor/Strategy (common/actor.rs)"
    participant MsgBus as "MessageBus (common/msgbus)"
    participant DataEngine as "DataEngine (data/src/engine/mod.rs)"
    participant ClientAdapter as "DataClientAdapter (data/src/client.rs)"
    participant Venue as "Exchange/Venue"

    StrategyActor->>MsgBus: subscribe_trades(instrument_id)
    MsgBus->>DataEngine: Receive SubscribeTrades command
    DataEngine->>DataEngine: Process subscription, update routing & aggregators
    DataEngine->>ClientAdapter: Forward subscribe_trades call
    ClientAdapter->>Venue: Venue-specific subscription protocol
    Venue->>ClientAdapter: Market data stream
    ClientAdapter->>DataEngine: Deliver trade ticks
    DataEngine->>MsgBus: Publish trades topic
    MsgBus->>StrategyActor: on_trade_tick event
```

This sequence shows a typical subscription lifecycle: a strategy issues a subscription through the message bus, which the `DataEngine` processes and routes to the appropriate client adapter and venue. Market data flows back through the reverse path as events triggering strategy callbacks.

---

# Conclusion

The Data System is a foundational high-performance subsystem responsible for ingesting, processing, aggregating, and storing market data within NautilusTrader. Its modular design separates concerns among the core `DataEngine`, data clients, actors, aggregators, order book management, and persistent storage layers. It supports flexible deployment modes from live trading to backtesting and historical data analysis.

By unifying data flows through consistent interfaces, the system provides a robust and extensible platform for strategies, risk engines, and execution components to operate on high-quality, timely market information.

Detailed exploration of each subsystem is available in the linked child pages.

---

**Sources:**

- `crates/data/src/engine/mod.rs:1-180`
- `crates/data/src/client.rs:10-155`
- `crates/common/src/actor/data_actor.rs:100-300`
- `crates/common/src/python/actor.rs:10-200`
- `crates/data/src/aggregation.rs:130-190`
- `crates/model/src/data/orderbook.rs:10-100`
- `crates/model/src/data/mod.rs:40-50`
- `crates/persistence/src/backend/catalog.rs:15-160`
- `crates/persistence/src/backend/catalog_operations.rs:10-120`
- `crates/common/src/msgbus/switchboard.rs:1-150`
- `nautilus_trader/data/engine.pyx:16-260`
- `nautilus_trader/common/actor.pyx:100-150`
- `nautilus_trader/data/aggregation.pyx`

---

