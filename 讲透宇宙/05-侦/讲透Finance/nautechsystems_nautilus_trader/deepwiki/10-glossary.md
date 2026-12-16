<!-- source: DeepWiki mcp.deepwiki.com · repo nautechsystems/nautilus_trader · page 10 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MIGRATION_V2.md](MIGRATION_V2.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [crates/model/src/enums.rs](crates/model/src/enums.rs)
- [crates/model/src/ffi/enums.rs](crates/model/src/ffi/enums.rs)
- [crates/model/src/identifiers/account_id.rs](crates/model/src/identifiers/account_id.rs)
- [crates/model/src/identifiers/client_id.rs](crates/model/src/identifiers/client_id.rs)
- [crates/model/src/identifiers/client_order_id.rs](crates/model/src/identifiers/client_order_id.rs)
- [crates/model/src/identifiers/component_id.rs](crates/model/src/identifiers/component_id.rs)
- [crates/model/src/identifiers/exec_algorithm_id.rs](crates/model/src/identifiers/exec_algorithm_id.rs)
- [crates/model/src/identifiers/instrument_id.rs](crates/model/src/identifiers/instrument_id.rs)
- [crates/model/src/identifiers/mod.rs](crates/model/src/identifiers/mod.rs)
- [crates/model/src/identifiers/option_series_id.rs](crates/model/src/identifiers/option_series_id.rs)
- [crates/model/src/identifiers/order_list_id.rs](crates/model/src/identifiers/order_list_id.rs)
- [crates/model/src/identifiers/position_id.rs](crates/model/src/identifiers/position_id.rs)
- [crates/model/src/identifiers/strategy_id.rs](crates/model/src/identifiers/strategy_id.rs)
- [crates/model/src/identifiers/symbol.rs](crates/model/src/identifiers/symbol.rs)
- [crates/model/src/identifiers/trader_id.rs](crates/model/src/identifiers/trader_id.rs)
- [crates/model/src/identifiers/venue.rs](crates/model/src/identifiers/venue.rs)
- [crates/model/src/identifiers/venue_order_id.rs](crates/model/src/identifiers/venue_order_id.rs)
- [crates/model/src/python/defi/data.rs](crates/model/src/python/defi/data.rs)
- [crates/model/src/python/defi/types.rs](crates/model/src/python/defi/types.rs)
- [crates/model/src/python/enums.rs](crates/model/src/python/enums.rs)
- [crates/model/src/python/mod.rs](crates/model/src/python/mod.rs)
- [crates/model/src/venues.rs](crates/model/src/venues.rs)
- [docs/concepts/actors.md](docs/concepts/actors.md)
- [docs/concepts/adapters.md](docs/concepts/adapters.md)
- [docs/concepts/architecture.md](docs/concepts/architecture.md)
- [docs/concepts/backtesting/index.md](docs/concepts/backtesting/index.md)
- [docs/concepts/behavioral_models.md](docs/concepts/behavioral_models.md)
- [docs/concepts/index.md](docs/concepts/index.md)
- [docs/concepts/live.md](docs/concepts/live.md)
- [docs/concepts/overview.md](docs/concepts/overview.md)
- [docs/concepts/positions.md](docs/concepts/positions.md)
- [docs/concepts/reports.md](docs/concepts/reports.md)
- [docs/concepts/strategies.md](docs/concepts/strategies.md)
- [docs/developer_guide/adapters.md](docs/developer_guide/adapters.md)
- [docs/developer_guide/coding_standards.md](docs/developer_guide/coding_standards.md)
- [docs/developer_guide/design_principles.md](docs/developer_guide/design_principles.md)
- [docs/developer_guide/docs.md](docs/developer_guide/docs.md)
- [docs/developer_guide/environment_setup.md](docs/developer_guide/environment_setup.md)
- [docs/developer_guide/index.md](docs/developer_guide/index.md)
- [docs/developer_guide/rust.md](docs/developer_guide/rust.md)
- [docs/developer_guide/testing.md](docs/developer_guide/testing.md)
- [docs/getting_started/installation.md](docs/getting_started/installation.md)
- [docs/integrations/index.md](docs/integrations/index.md)
- [python/nautilus_trader/model/__init__.pyi](python/nautilus_trader/model/__init__.pyi)
- [python/tests/unit/model/test_defi.py](python/tests/unit/model/test_defi.py)
- [python/tests/unit/model/test_enums.py](python/tests/unit/model/test_enums.py)
- [python/tests/unit/model/test_pricing.py](python/tests/unit/model/test_pricing.py)
- [python/tests/unit/model/test_reports.py](python/tests/unit/model/test_reports.py)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used throughout NautilusTrader. It serves as a comprehensive technical reference to onboard engineers, explaining the mapping between trading concepts, system components, adapter patterns, and their implementations across the hybrid Python/Rust architecture.

---

## System Architecture Terms

### NautilusKernel
The **`NautilusKernel`** acts as the core dependency injection container and orchestrator in NautilusTrader. It initializes and holds references to essential engines and infrastructure components such as:

- DataEngine  
- ExecutionEngine  
- RiskEngine  
- MessageBus  
- Cache  
- Clock (LiveClock or TestClock)

It enables components to locate and interact with each other during system startup phases (`build`, `start`, `run`).

- **Implementation:** `NautilusKernel` in [crates/system/src/lib.rs:1-30]()

Sources: [crates/system/src/lib.rs:1-30]()

---

### MessageBus
The **`MessageBus`** is the message broker enabling event-driven, topic-based pub/sub communication system-wide. It routes messages such as order events, market data feed updates, and system commands to registered subscribers.

- Supports **pattern matching** on topics for selective message delivery.
- Offers streaming extensions through external brokers like Redis.
- Supports multiple serialization formats including SBE and Cap’n Proto, crucial for Rust-native clients and adapters.
- Maintains **correlation IDs** to enable tracing through complex asynchronous flows.

- **Implementation:** [crates/common/src/lib.rs:1-60]()

Sources: [crates/common/src/lib.rs:1-60]()

---

### Cache
The **`Cache`** manages in-memory and persistent state for orders, positions, instruments, and accounts. It interfaces with backing stores including Redis and PostgreSQL to support:

- Fast query and update of orderbook and position information  
- Durable storage across live restarts  
- Integration with the MessageBus to update state reactively.

- **CacheDatabase** interface abstracts backing implementations.  
- Redis and SQL cache backends exist.  
- PostgreSQL database schema files are located under `schema/sql/`.

- **Implementation:** [crates/system/src/cache.rs:1-50]()

Sources: [crates/system/src/cache.rs:1-50]()

---

### Actor
An extensible component designed to produce and consume messages on the MessageBus during runtime. Includes strategies, indicators, and data processors acting reactively on events.

- Supports lifecycle states (PRE_INITIALIZED, READY, RUNNING, STOPPED, DISPOSED).
- Rust actors are implemented with the `nautilus_actor!` macro and trait `DataActorCore`.
- Python actors derive from the base `Actor` class.

- **Implementation:** Rust actor macros and traits in [crates/system/src/actor.rs:1-40]()  
- Python actor class in [python/nautilus_trader/base.py:10-40]()

Sources: [crates/system/src/actor.rs:1-40](), [python/nautilus_trader/base.py:10-40]()

---

### Strategy
Defines trading logic that reacts to market data and order events. Uses the Actor lifecycle to start, receive bar/tick data, process signals, submit orders, and manage risk.

- Can be developed in Python using the `Strategy` base class or in Rust with the `nautilus_strategy!` macro.
- Strategies handle lifecycle events like `on_start`, `on_bar`, `on_order_event`.

- **Implementation:** [crates/trading/src/strategy.rs:1-50](), [python/nautilus_trader/strategy.py:5-80]()

Sources: [crates/trading/src/strategy.rs:1-50](), [python/nautilus_trader/strategy.py:5-80]()

---

### ExecAlgorithm
Framework for implementing execution algorithms such as TWAP and VWAP. Manages granular order slicing and timing.

- Handles contingencies like dynamic order rebalancing and event-triggered submission.
- Works heavily with the `OrderManager` for conditional orders and order list management.

- **Implementation:** [crates/execution/src/algorithms.rs:1-75]()

Sources: [crates/execution/src/algorithms.rs:1-75]()

---

### Component State Machine
Defines the lifecycle of major system components via these states:

| State           | Description                                             |
|-----------------|---------------------------------------------------------|
| PRE_INITIALIZED  | Component instantiated but dependencies not wired.     |
| READY           | Dependencies injected, component ready to start.       |
| RUNNING         | Component actively processing events/messages.          |
| STOPPED         | Component stopped gracefully, not processing messages. |
| DISPOSED        | Component resources released, no longer usable.         |

Components follow this FSM for orderly startup and shutdown.

- **Implementation:** `ComponentState` enum in [crates/common/src/lib.rs:10-30]()

Sources: [crates/common/src/lib.rs:10-30]()

---

## Trading & Domain Concepts

### OMS (Order Management System) Type
Determines position tracking semantics:

- **HEDGING OMS:** Each trade produces its own position. Multiple positions may exist for the same instrument concurrently. Used for strategies requiring independent hedging.
- **NETTING OMS:** Trades in the same instrument for a strategy are combined into a single net position. Position IDs typically formatted as `{instrument_id}-{strategy_id}`.

State recovery supports netting OMS snapshots to resume portfolio state after restarts.

- **References:** [RELEASES.md:35-35]()

Sources: [RELEASES.md:35-35]()

---

### InstrumentId
A unique identifier representing tradable financial instruments such as currency pairs, futures, equities, options, synthetic instruments, or betting contracts.

- Supports a hierarchical instrument taxonomy supporting extensible financial products.
- Instrument lookup methods throw `CurrencyLookupError`, `InstrumentLookupError`, or `OrderLookupError` on failures.
  
- **Implementation:** Types in [crates/model/src/instruments/mod.rs:1-60]()

Sources: [crates/model/src/instruments/mod.rs:1-60]()

---

### BarAggregation
Defines types of bar aggregations supported by bar builders and aggregators:

- Tick, Volume, Value, Time, Imbalance, Runs, and Custom aggregates
- Continuous futures adjustment types to handle contracts with rollovers:
  - `BACKWARD_SPREAD`, `FORWARD_SPREAD`, `BACKWARD_RATIO`, `FORWARD_RATIO`
- Facilitates both Rust and Python-driven aggregation workflows.

- **Implementation:** [crates/data/src/aggregation.rs:1-75]()

Sources: [crates/data/src/aggregation.rs:1-75]()

---

### High-Precision Mode
An optional mode using 128-bit fixed-point arithmetic for price, quantity, and monetary values to avoid precision loss, with 16 decimal places fixed scale.

- **Standard mode:** Uses 64-bit with 9 decimal places.
- Controlled by `HIGH_PRECISION` environment variable and build flags.
- Not supported on Windows platforms due to ABI limitations.

- **Implementation:** Core types in [crates/model/src/types/fixed.rs:1-90](), build config in [build.py:52-62]()

Sources: [crates/model/src/types/fixed.rs:1-90](), [build.py:52-62]()

---

## Execution & Simulation Terms

### OrderEmulator
Simulates venue-side conditional orders locally, such as stop, trailing stops, and complex triggers not natively supported by every venue.

- Uses the **MatchingCore** for deterministic trade matching logic.
- Synchronizes with live or backtest engines for realistic simulation.

- **Implementation:** [crates/execution/src/emulator.rs:10-90]()

Sources: [crates/execution/src/emulator.rs:10-90]()

---

### MatchingCore
Rust-native order matching engine that forms the basis of both the backtest matching engine and the order emulator.

- Supports limit, market, stop, and other order types.
- Tracks queue positions and liquidity consumption.
- Ensures deterministic, single-threaded simulation of fills.

- **Implementation:** [crates/execution/src/matching_core.rs:1-150]()

Sources: [crates/execution/src/matching_core.rs:1-150]()

---

### RiskEngine
Performs pre-trade risk and validity checks before an order is sent out to the venue.

- Validations include order properties, margin limits, position limits, trading states, and rate limiting using a throttler.
- Shields against re-entrancy and avoids blocking message processing.

- **Implementation:** [crates/risk/src/lib.rs:1-60]()

Sources: [crates/risk/src/lib.rs:1-60]()

---

### RecordFlag (F_LAST / F_SNAPSHOT)
Flags used in data streams and snapshots to indicate event semantics:

- **F_LAST:** Marks the last event in a batch sequence, signaling boundary conditions.
- **F_SNAPSHOT:** Marks events that belong to the initial snapshot sync phase rather than real-time incremental updates.

- **Implementation:** Constants in [crates/data/src/constants.rs:1-20]()

Sources: [crates/data/src/constants.rs:1-20]()

---

## Adapter & Networking Terms

### Environment Enum
Replaces legacy boolean flags (`is_sandbox`, `is_testnet`) with a unified enum for all adapters to represent the runtime target environment (`Production`, `Sandbox`, `Test`).

- Used across Binance, Bybit, OKX, and others for consistent configuration semantics.

- **Implementation:** Common enum in [crates/common/src/environment.rs:1-30]()

Sources: [crates/common/src/environment.rs:1-30]()

---

### bon::Builder Config Pattern
The **`bon`** crate provides a declarative builder macro used extensively in Rust for type-safe, ergonomic, and strict configuration struct generation.

- Enforces strict unknown-field rejection.
- Encodes semantic absence with `Option` types.
- Widely used for all engine, adapter, and strategy configurations.

- **Documentation:** [bon crate documentation](https://docs.rs/bon)

Sources: [docs/developer_guide/adapters.md:1-100]()

---

### HIP-3
Short for High-Precision (HIP) Mode version 3; a feature enabling 128-bit decimal fixed-point precision across the codebase, improving arithmetic correctness in trading calculations.

- Enabled selectively due to Windows ABI constraints.
- Supported by value types Price, Quantity, and Money.

- **Implementation:** [build.py:52-62]()

Sources: [build.py:52-62]()

---

### MCM (Market Crypto Model) & EIP-712
- **MCM:** Refers to the cryptographic framework around order signing and verification for venues like Hyperliquid.
- **EIP-712:** Ethereum typed structured data signing standard. Used by several DeFi/Dex adapters to sign orders and messages using typed domain-specific schemas.

- **Implementation:** Adapter signing code in [crates/adapters/hyperliquid/src/auth.rs:1-60](), [crates/adapters/derive/src/signing.rs:1-80]()

Sources: [crates/adapters/hyperliquid/src/auth.rs:1-60](), [crates/adapters/derive/src/signing.rs:1-80]()

---

## Data Terms

### DBN (Databento Binary Encoding)
A custom high-performance binary file format for storing historical tick, trade, and bar data. Used by the Databento adapter for efficient data playback.

- Enables fast random access and replay.
  
- **Implementation:** Adapter code in [crates/adapters/databento/src/lib.rs:1-68]()

Sources: [crates/adapters/databento/src/lib.rs:1-68]()

---

### ParquetDataCatalog
Persisted data layer using Apache Parquet format and Arrow columnar memory model.

- Supports schema evolution, custom data types, and optimized query interfaces.
- Uses the Rust `datafusion` crate as compiler layer.

- **Implementation:** [crates/persistence/src/catalog.rs:1-110]()

Sources: [crates/persistence/src/catalog.rs:1-110]()

---

### DST (Deterministic Simulation Testing)
A test methodology using `turmoil` network simulation framework to validate concurrent processes in NautilusTrader against deterministic outcomes.

- Used heavily to automate stress and integration tests for complex event-driven flows.

- **Implementation:** Integration in [crates/testkit/src/dst.rs:1-70]()

Sources: [crates/testkit/src/dst.rs:1-70]()

---

### IdsGenerator & TradeId Parity
Components responsible for generating unique identifiers for trades and orders in the system, ensuring parity between simulated backtests and live executions.

- **TradeId parity** ensures consistent trade identity between venue orders, simulation, and data.

- **Implementation:** [crates/common/src/ids_generator.rs:1-40]()

Sources: [crates/common/src/ids_generator.rs:1-40]()

---

## DeFi & Blockchain Terms

### HyperSync
A high-performance client for ingesting blockchain data (events and transactions) in real-time.

- Supports event filtering and chain re-org handling.

- **Implementation:** [crates/adapters/hypersync/src/lib.rs:1-80]()

Sources: [crates/adapters/hypersync/src/lib.rs:1-80]()

---

### AMM (Automated Market Maker) & DEX (Decentralized Exchange)
Nautilus supports decentralized exchange concepts where liquidity pools are managed programmatically.

- **PoolProfiler** performs exact analysis without storing all swap history, reconstructing pool states efficiently.
- Supports normalized **DefiData** events.

- **Implementation:** [crates/adapters/blockchain/src/amm.rs:1-60]()

Sources: [crates/adapters/blockchain/src/amm.rs:1-60]()

---

### Lighter L2 Signer (ECgFp5)
A high-performance Schnorr signature scheme implementation for Layer 2 zero-knowledge rollups, used by the **Lighter** adapter as a signer to create exchange orders in a ZK-rollup environment.

- **ECgFp5**: Implements the elliptic curve group used for Schnorr signatures in the lighter adapter.

- **Implementation:** [crates/adapters/lighter/src/signature.rs:1-50]()

Sources: [crates/adapters/lighter/src/signature.rs:1-50]()

---

### Derive Chain
A decentralized derivatives trading chain using Ethereum's EIP-712 signing standard.

- The Derive adapter manages client-side EIP-712 signing, order routing, and cross-chain interactions.

- **Implementation:** [crates/adapters/derive/src/lib.rs:1-68]()

Sources: [crates/adapters/derive/src/lib.rs:1-68]()

---

### ZK-rollup
Layer 2 scaling technology leveraging zero-knowledge proofs to handle many transactions off-chain with cryptographic validity.

- Nautilus supports ZK-rollup exchanges via the lighter adapter.

Sources: [docs/integrations/index.md:1-28]()

---

## Event Store & Persistence Terms

### BusCaptureAdapter
A specialized adapter subscribing to the MessageBus capturing all messages and forwarding them to the durable event store.

### EventStoreWriter
Component responsible for writing serialized events to persistent storage.

### RedbBackend
Embedded key-value store backend optimized for the event store.

### seq, run, entry, high-watermark
- **seq:** monotonically increasing sequence numbers assigning total order to events.
- **run:** logical division of event store data into execution lifecycles.
- **entry:** a serialized message with metadata stored in the event log.
- **high-watermark:** highest `seq` persisted to backend, used for recovery and verification.

### Verifier
Utility to scan and verify event store completeness and detect corruptions or gaps.

- **Implementation:** [crates/event_store/src/lib.rs:1-90]()

Sources: [crates/event_store/src/lib.rs:1-90]()

---

## Networking Terms

### HttpClient & WebSocketClient
Shared client implementations for HTTP and WebSocket protocols with integrated support for:

- Rate limiting using token bucket quotas.
- Connection reuse and pooling.
- Heartbeat and liveness detection (`heartbeat_timeout_secs`).
- Reconnect control and dead-peer detection.
- TCP keepalive and Linux-specific socket options (`TCP_USER_TIMEOUT`).
- Support for the **Sockudo** WebSocket backend providing HTTP CONNECT proxy tunneling.

- **Implementation:**  
  - HTTP client: [crates/network/src/http/client.rs:1-70]()  
  - WebSocket client: [crates/network/src/websocket/client.rs:1-180]()

Sources: [crates/network/src/http/client.rs:1-70](), [crates/network/src/websocket/client.rs:1-180]()

---

### RateLimiter
Implements token-bucket quotas on outgoing requests and messages to avoid overloading venues or adapters.

- Uses monotonic clocks for timing and enforcement.

- **Implementation:** [crates/network/src/ratelimiter.rs:1-40]()

Sources: [crates/network/src/ratelimiter.rs:1-40]()

---

### Dead-Peer Detection & TCP Keepalive
Transports detect silent disconnects using configured heartbeat liveness windows and TCP socket keepalive options:

- Heartbeat timeout typically set to three heartbeat intervals.
- TCP keepalive probes to detect half-open connections within approximately one minute.
- Enables reconnect attempts promptly after dead-peer detection.

- **References:** [RELEASES.md:12-25]()

Sources: [RELEASES.md:12-25]()

---

## New & Noteworthy Terms

| Term                          | Description |
|-------------------------------|-------------|
| **nautilus-plugin**            | Crate supporting runtime loading of Rust `cdylib` plugins with ABI versioning, metadata in `PluginManifest`, and customizable engine extension points. |
| **PluginManifest**             | Defines plugin metadata, ABI version, and entry points for dynamic linking. |
| **ABI versioning**             | Protocol ensuring loaded plugins are compatible with the host engine's memory layouts and API expectations. |
| **ContinuousFutureAdjustmentType** | Enumeration defining methods for adjusting futures contract price time series, used in continuous futures bar aggregation. |
| **PortfolioSnapshot**          | Snapshot structure recording portfolio state for recovery and reporting. |
| **v1 / v2 / v2-PyO3 implementation paths** | Three build and deployment paths: legacy Cython package v1, new pure-Rust v2, and Rust with PyO3 bindings v2-PyO3 which is the primary path post v1.231.0 release. |
| **pyo3-stub-gen patch**        | Vendored patch to PyO3 stub generator ensuring compatible dual-path stub generation for both v1 Cython and v2 PyO3 codebases. |
| **mimalloc allocator**         | Microsoft mimalloc allocator used in Rust builds for performance and memory usage optimizations. |
| **DST seed**                   | Seed used to initialize deterministic simulation testing to ensure reproducible event sequences. |
| **turmoil network simulation**| Network simulation framework integrated with async tests for simulating socket behavior under controlled faults and concurrency. |
| **AggressorSide Buy/Sell rename** | Renaming from legacy `Buyer`/`Seller` enum variants to `Buy`/`Sell` for clarity and consistency after removing Cython-era limitations. |
| **LiveNodeHandle, NodeState, run_async** | New Rust-native `LiveNode` runtime APIs introduced for caller-owned event loops and async control, replacing legacy `LiveNode.poll()` and `start()`. |
| **SocketStateChanged**         | Event emitted on socket and WebSocket connection loss or recovery, facilitating more transparent transport health monitoring. |
| **compute_effective_deltas**  | Polymarket adapter configuration flag to emit net delta changes in book snapshots instead of absolute quantities. |

Sources: [RELEASES.md:1-90]()

---

## Natural Language Domain to Code Entity Mapping

Diagram: "Natural Language Domain to Code Entity Mapping"
```mermaid
graph TD
    subgraph "Natural_Language_Domain_Space"
        TS["Trading Strategy"]
        EX["Exchange Connection"]
        RE["Risk Management"]
        MD["Market Data Feed"]
        DS["Historical Data Storage"]
        ES["Event Store"]
        ADP["Adapter Infrastructure"]
    end

    subgraph "Code_Entity_Space"
        Strategy["Strategy (crates/trading/src/strategy.rs)"]
        ExecutionEngine["ExecutionEngine (crates/execution/src/lib.rs)"]
        RiskEngine["RiskEngine (crates/risk/src/lib.rs)"]
        DataEngine["DataEngine (crates/data/src/lib.rs)"]
        ParquetCatalog["ParquetDataCatalog (crates/persistence/src/catalog.rs)"]
        EventStore["EventStoreWriter (crates/event_store/src/lib.rs)"]
        AdapterNet["HttpClient & WebSocketClient (crates/network/src/http/client.rs & websocket/client.rs)"]
    end

    TS --> Strategy
    EX --> ExecutionEngine
    EX --> AdapterNet
    RE --> RiskEngine
    MD --> DataEngine
    DS --> ParquetCatalog
    ES --> EventStore
    ADP --> AdapterNet
```
Sources: [crates/trading/src/strategy.rs:1-50](), [crates/execution/src/lib.rs:1-100](), [crates/risk/src/lib.rs:1-60](), [crates/persistence/src/catalog.rs:1-110](), [crates/event_store/src/lib.rs:1-90](), [crates/network/src/http/client.rs:1-70](), [crates/network/src/websocket/client.rs:1-180]()

---

## Trading Execution Data Flow

Diagram: "Trading Execution Data Flow Sequence"
```mermaid
sequenceDiagram
    participant S as "Strategy (crates/trading/src/strategy.rs)"
    participant EE as "ExecutionEngine (crates/execution/src/lib.rs)"
    participant RE as "RiskEngine (crates/risk/src/lib.rs)"
    participant EC as "ExecutionClient (crates/execution/src/client.rs)"
    participant V as "Venue / Exchange"

    S->>EE: SubmitOrder (TradingCommand)
    EE->>RE: Pre-trade Risk Checks
    RE-->>EE: Risk Approval
    EE->>EC: Send Order to Venue
    EC->>V: REST/WS API Request
    V-->>EC: Execution Report
    EC->>EE: OrderFilled Event
    EE->>S: on_order_filled Callback
```
Sources: [crates/trading/src/strategy.rs:1-50](), [crates/execution/src/lib.rs:1-100](), [crates/risk/src/lib.rs:1-60]()

---

## Execution Algorithm Architecture

Diagram: "Execution Algorithm Architecture Components"
```mermaid
graph LR
    ExecAlgo["ExecAlgorithm Framework"]
    OM["OrderManager"]
    OE["OrderEmulator"]
    MC["MatchingCore"]
    RE["RiskEngine"]
    EC["ExecutionClient"]

    ExecAlgo --> OM
    OM --> OE
    OE --> MC
    ExecAlgo --> RE
    ExecAlgo --> EC
```
Sources: [crates/execution/src/algorithms.rs:1-75](), [crates/execution/src/emulator.rs:10-90](), [crates/execution/src/matching_core.rs:1-150]()

---

## Event Store Write Path

Diagram: "Event Store Write Path Pipeline"
```mermaid
graph TD
    MB[MessageBus]
    BCA[BusCaptureAdapter]
    ESW[EventStoreWriter]
    RB[RedbBackend]

    MB -- publish events --> BCA
    BCA -- capture forward --> ESW
    ESW -- persist entries --> RB
```
Sources: [crates/event_store/src/lib.rs:1-90]()

---

## Glossary Table of Selected Terms

| Term                          | Description                                                                                                           | Code Pointer                                     |
|-------------------------------|-----------------------------------------------------------------------------------------------------------------------|-------------------------------------------------|
| NautilusKernel                | Central DI container and orchestrator for engines and components                                                    | `crates/system/src/lib.rs:1-30`                  |
| MessageBus                   | Event-driven pub/sub messaging backbone                                                                              | `crates/common/src/lib.rs:1-60`                   |
| Cache                        | In-memory and persistent state storage interface                                                                     | `crates/system/src/cache.rs:1-50`                 |
| Actor                        | Base component for publish/subscribe message interaction                                                             | `crates/system/src/actor.rs:1-40`                 |
| Strategy                     | Trading logic component                                                                                               | `crates/trading/src/strategy.rs:1-50`             |
| ExecAlgorithm                | Automated execution algorithm framework                                                                               | `crates/execution/src/algorithms.rs:1-75`         |
| OMS Type                     | Order Management System types: HEDGING or NETTING                                                                     | [RELEASES.md:35-35]()                              |
| Fixed-Point Precision        | 64-bit or 128-bit decimal fixed-point price and quantity typing                                                        | `crates/model/src/types/fixed.rs:1-90`             |
| InstrumentId                 | Unique identifier for tradeable instruments                                                                           | `crates/model/src/instruments/mod.rs:1-60`         |
| OrderEmulator                | Local conditional order simulator                                                                                      | `crates/execution/src/emulator.rs:10-90`           |
| MatchingCore                 | Core matching engine logic                                                                                            | `crates/execution/src/matching_core.rs:1-150`      |
| RiskEngine                   | Pre-trade validation component                                                                                        | `crates/risk/src/lib.rs:1-60`                       |
| Environment Enum             | Adapter environment (prod/sandbox/test) enumeration                                                                   | `crates/common/src/environment.rs:1-30`            |
| bon::Builder                 | Rust configuration builder enforcing strict schemas and immutability                                                  | Used across configs (various crates)               |
| DBN                         | High-performance Databento binary format                                                                               | `crates/adapters/databento/src/lib.rs:1-100`       |
| HyperSync                   | Blockchain event ingestion client                                                                                      | `crates/adapters/hypersync/src/lib.rs:1-80`         |
| Lighter L2 Signer (ECgFp5)  | Schnorr-based signature scheme for ZK-rollup exchanges                                                                | `crates/adapters/lighter/src/signature.rs:1-50`    |
| Derive Chain                | Decentralized derivatives venue with EIP-712 signing                                                                   | `crates/adapters/derive/src/lib.rs:1-80`            |
| BusCaptureAdapter           | MessageBus adapter capturing and forwarding events to event store                                                     | `crates/event_store/src/bus_capture_adapter.rs`     |
| EventStoreWriter            | Writer component persisting events                                                                                     | `crates/event_store/src/lib.rs:1-90`                |
| RedbBackend                 | Embedded persistent backend for event storage                                                                          | `crates/event_store/src/redb_backend.rs`            |
| HttpClient / WebSocketClient| Networking clients with rate limiting, heartbeat, reconnect, and dead-peer detection support                            | `crates/network/src/http/client.rs`, `websocket/client.rs` |
| RateLimiter                 | Implements token-bucket bandwidth quotaing                                                                             | `crates/network/src/ratelimiter.rs:1-40`            |
| SocketStateChanged          | Event indicating transport connectivity changes                                                                        | [RELEASES.md:26-27]()                               |
| LiveNodeHandle & run_async  | New Rust-native LiveNode runtime APIs for async control                                                                | [RELEASES.md:21-22]()                               |

Sources: [crates/system/src/lib.rs:1-30](), [crates/common/src/lib.rs:1-60](), [crates/system/src/cache.rs:1-50](), [crates/system/src/actor.rs:1-40](), [crates/trading/src/strategy.rs:1-50](), [crates/execution/src/algorithms.rs:1-75](), [RELEASES.md:21-35](), [crates/model/src/types/fixed.rs:1-90](), [crates/model/src/instruments/mod.rs:1-60](), [crates/execution/src/emulator.rs:10-90](), [crates/execution/src/matching_core.rs:1-150](), [crates/risk/src/lib.rs:1-60](), [crates/common/src/environment.rs:1-60](), [crates/adapters/databento/src/lib.rs:1-68](), [crates/adapters/hypersync/src/lib.rs:1-80](), [crates/adapters/lighter/src/signature.rs:1-50](), [crates/adapters/derive/src/lib.rs:1-68](), [crates/event_store/src/lib.rs:1-90](), [crates/network/src/http/client.rs:1-70](), [crates/network/src/websocket/client.rs:1-180](), [crates/network/src/ratelimiter.rs:1-40]()

---

## References and Further Reading

* Release notes for v2.0.0rc3: [RELEASES.md]()  
* Cargo Workspace and dependencies overview: [Cargo.toml]()  
* Core architecture crates system: [crates/system/src/lib.rs]()  
* Execution engine and matching core: [crates/execution/src/lib.rs]()  
* Strategy implementations: [crates/trading/src/strategy.rs]()  
* Network client implementations: [crates/network/src/websocket/client.rs](), [crates/network/src/http/client.rs]()  
* Event store internals: [crates/event_store/src/lib.rs]()  

Sources: [RELEASES.md:1-90](), [crates/system/src/lib.rs:1-60](), [crates/common/src/lib.rs:1-70](), [crates/trading/src/strategy.rs:1-80](), [crates/execution/src/lib.rs:1-145](), [crates/risk/src/lib.rs:1-60](), [crates/network/src/websocket/client.rs:1-180](), [crates/network/src/http/client.rs:1-70](), [crates/persistence/src/catalog.rs:1-110](), [crates/event_store/src/lib.rs:1-90](), [crates/adapters/databento/src/lib.rs:1-68](), [crates/adapters/hypersync/src/lib.rs:1-80](), [crates/adapters/lighter/src/signature.rs:1-50](), [build.py:52-62]()