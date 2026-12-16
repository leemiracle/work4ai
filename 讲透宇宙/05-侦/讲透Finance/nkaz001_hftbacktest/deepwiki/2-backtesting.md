<!-- source: DeepWiki mcp.deepwiki.com · repo nkaz001/hftbacktest · page 2 Backtesting · fetched 2026-11-12 -->

# Backtesting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hftbacktest/src/backtest/mod.rs](hftbacktest/src/backtest/mod.rs)
- [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs](hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs)
- [hftbacktest/src/backtest/proc/mod.rs](hftbacktest/src/backtest/proc/mod.rs)
- [hftbacktest/src/backtest/proc/nopartialfillexchange.rs](hftbacktest/src/backtest/proc/nopartialfillexchange.rs)
- [hftbacktest/src/backtest/proc/partialfillexchange.rs](hftbacktest/src/backtest/proc/partialfillexchange.rs)

</details>



This page provides an overview of the backtesting system in HftBacktest, covering its event-driven simulation architecture, historical market replay mechanism, and the separation between local and exchange processing. This is a conceptual overview; for detailed information about specific components, refer to the child pages:

- For fundamental concepts like event streams and timestamps, see [Core Concepts](#2.1)
- For configuring backtesting assets, see [Asset Configuration](#2.2)
- For market depth implementations, see [Market Depth Models](#2.3)
- For queue position simulation, see [Queue Models](#2.4)
- For exchange behavior models, see [Exchange Models](#2.5)
- For event processing architecture, see [Processors and Event Flow](#2.6)
- For Python interface usage, see [Getting Started](#3.1)

## Purpose and Scope

The backtesting system simulates high-frequency trading by replaying historical market data tick-by-tick while accounting for realistic latencies and order queue positions. Unlike typical backtesting frameworks that assume immediate order fills at market prices, HftBacktest provides accurate simulation of:

- **Feed latency**: Time between exchange event generation and local receipt.
- **Order latency**: Time for order submission and response propagation.
- **Queue position**: Realistic order fill estimation based on position in the order book.
- **Exchange behavior**: Different exchange models for partial fills and order matching.

The core implementation is in Rust for performance, with Python bindings for strategy development. The same strategy code can run in both backtest and live trading modes with minimal changes.

**Sources:** [hftbacktest/src/backtest/mod.rs:81-123](), [hftbacktest/src/backtest/proc/partialfillexchange.rs:39-76](), [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:39-63]()

## Event-Driven Simulation Architecture

The backtesting engine operates as an event-driven simulator that processes events in chronological order. Events represent market data updates (depth changes, trades) and order-related actions (submissions, fills, cancellations).

### Core Components

```mermaid
graph TB
    Backtest["Backtest&lt;MD&gt;<br/>(hftbacktest/src/backtest/mod.rs:604)"]
    EventSet["EventSet<br/>(tracks next event per asset)<br/>(hftbacktest/src/backtest/evs.rs)"]
    LocalProc["LocalProcessor&lt;MD&gt;<br/>(local side simulation)<br/>(hftbacktest/src/backtest/proc/mod.rs:25)"]
    ExchProc["Processor<br/>(exchange side simulation)<br/>(hftbacktest/src/backtest/proc/mod.rs:129)"]
    Reader["Reader&lt;D&gt;<br/>(loads historical data)<br/>(hftbacktest/src/backtest/data/mod.rs)"]
    State["State&lt;AT, FM&gt;<br/>(position, balance, fees)<br/>(hftbacktest/src/backtest/state.rs)"]
    MarketDepth["MarketDepth<br/>(order book)<br/>(hftbacktest/src/depth/mod.rs)"]
    
    Backtest --> EventSet
    Backtest --> LocalProc
    Backtest --> ExchProc
    
    LocalProc --> State
    LocalProc --> MarketDepth
    
    ExchProc --> State
    ExchProc --> MarketDepth
    
    EventSet -.determines next.-> LocalProc
    EventSet -.determines next.-> ExchProc
```

The `Backtest` struct maintains:
- `cur_ts`: Current simulation timestamp in nanoseconds.
- `evs`: `EventSet` tracking the next event timestamp for each asset.
- `local`: Vector of local processors (one per asset).
- `exch`: Vector of exchange processors (one per asset).

**Sources:** [hftbacktest/src/backtest/mod.rs:604-609](), [hftbacktest/src/backtest/proc/mod.rs:25-101](), [hftbacktest/src/backtest/proc/mod.rs:129-156]()

### Event Types and Priority

The system processes four types of events:

**Table: EventIntentKind variants and their handling**

| Event Type | Description | Processor Method Called | EventSet Update |
|------------|-------------|-------------------------|-----------------|
| `EventIntentKind::LocalData` | Market data received locally | `local.process(&data[row])` | `evs.update_local_data(asset_no, next_ts)` |
| `EventIntentKind::ExchData` | Market data generated at exchange | `exch.process(&data[row])` | `evs.update_exch_data(asset_no, next_ts)` |
| `EventIntentKind::LocalOrder` | Order response received locally | `local.process_recv_order(ts, order_id)` | `evs.update_local_order(asset_no, next_ts)` |
| `EventIntentKind::ExchOrder` | Order request received at exchange | `exch.process_recv_order(ts, None)` | `evs.update_exch_order(asset_no, next_ts)` |

Events are processed in timestamp order across all assets using a priority queue mechanism. When multiple events have the same timestamp, they are processed in the order defined by `EventIntentKind` priority.

**Sources:** [hftbacktest/src/backtest/mod.rs:769-856](), [hftbacktest/src/backtest/evs.rs:1-100]()

### Simulation Loop

**Diagram: Backtest::goto execution flow**

```mermaid
graph LR
    Start["Start"]
    Init["initialize_evs()<br/>(mod.rs:714)"]
    NextEvent["evs.next()<br/>(get EventIntent)"]
    CheckTime{"ev.timestamp<br/>> target?"}
    ProcessEvent["processor.process(event)<br/>update depth/state"]
    AdvanceReader["advance()<br/>next_row()"]
    UpdateEventSet["evs.update_*()<br/>schedule next event"]
    Done["Return ElapseResult"]
    
    Start --> Init
    Init --> NextEvent
    NextEvent --> CheckTime
    CheckTime -->|Yes| Done
    CheckTime -->|No| ProcessEvent
    ProcessEvent --> AdvanceReader
    AdvanceReader --> UpdateEventSet
    UpdateEventSet --> NextEvent
```

The main simulation loop in `Backtest::goto<const WAIT_NEXT_FEED>()` advances time by:
1. Calling `self.evs.next()` to get the next `EventIntent` across all assets.
2. Checking if `ev.timestamp > timestamp` (target time).
3. Dispatching to the appropriate processor based on `ev.kind` (`EventIntentKind::LocalData`, `LocalOrder`, `ExchData`, or `ExchOrder`).
4. Calling `processor.process(&data[row])` or `process_recv_order()` to update market depth and state.
5. Calling `advance()` to get the next event timestamp from the `Reader`.
6. Updating `EventSet` via `evs.update_local_data()`, `evs.update_exch_order()`, etc.

The loop exits when either the target timestamp is reached or all data sources are exhausted (returns `ElapseResult::EndOfData`).

**Sources:** [hftbacktest/src/backtest/mod.rs:755-863](), [hftbacktest/src/backtest/mod.rs:714-738]()

## Market Replay Mechanism

HftBacktest replays historical market data using numpy-formatted files containing timestamped events. Each event typically contains an exchange timestamp and a local receipt timestamp.

### Data Flow

```mermaid
graph TB
    NPY["NPY/NPZ Files<br/>(historical data)"]
    Reader["Reader&lt;D&gt;<br/>(hftbacktest/src/backtest/data/mod.rs)"]
    DataBuffer["Data&lt;D&gt; buffer<br/>(in-memory chunk)"]
    Preprocessor["FeedLatencyAdjustment<br/>(optional offset)"]
    Processor["Processor::process()<br/>(updates depth/state)"]
    
    NPY --> Reader
    Reader --> Preprocessor
    Preprocessor --> DataBuffer
    DataBuffer --> Processor
    
    Reader -.parallel loading.-> NPY
```

The `Reader` loads data in chunks, optionally preprocessing events to adjust latencies using `FeedLatencyAdjustment`. When `parallel_load` is enabled in the builder, the next data chunk loads concurrently while processing the current chunk.

**Sources:** [hftbacktest/src/backtest/data/mod.rs:152-178](), [hftbacktest/src/backtest/mod.rs:179-184]()

## Local vs Exchange Split

The backtesting architecture separates simulation into two sides:

### Local Side (Strategy Perspective)

The `LocalProcessor` represents the trader's environment:
- Receives market data with feed latency applied.
- Submits orders with entry latency via `submit_order`.
- Receives order responses with response latency via `process_recv_order`.
- Tracks local view of positions and orders via `State`.

Key implementations:
- `Local`: Standard L2 local processor.
- `L3Local`: L3 market-by-order local processor.

**Sources:** [hftbacktest/src/backtest/proc/mod.rs:25-101](), [hftbacktest/src/backtest/proc/local.rs](), [hftbacktest/src/backtest/proc/l3_local.rs]()

### Exchange Side (Market Perspective)

The exchange-side `Processor` simulates exchange behavior:
- Receives market data immediately (no feed latency).
- Processes incoming orders with entry latency via `process_recv_order`.
- Applies queue models to determine fills.
- Sends order responses with response latency.

Key implementations:
- `NoPartialFillExchange`: Orders fill completely or not at all.
- `PartialFillExchange`: Orders can partially fill based on trade quantity.
- `L3NoPartialFillExchange`: L3 exchange without partial fills.

**Sources:** [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:39-63](), [hftbacktest/src/backtest/proc/partialfillexchange.rs:39-76](), [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:33-57]()

### Communication via OrderBus

**Diagram: Order flow through latency-aware channels**

```mermaid
graph LR
    Local["Local::submit_order()<br/>(hftbacktest/src/backtest/proc/local.rs)"]
    L2E["ExchToLocal&lt;LM&gt; order_l2e<br/>(entry_latency)"]
    Exch["Exchange::process_recv_order()<br/>(hftbacktest/src/backtest/proc/nopartialfillexchange.rs)"]
    E2L["ExchToLocal&lt;LM&gt; order_e2l<br/>(resp_latency)"]
    LocalRecv["Local::process_recv_order()<br/>(hftbacktest/src/backtest/proc/local.rs)"]
    
    Local -->|"order_l2e.request()"| L2E
    L2E -->|"+ entry_latency"| Exch
    Exch -->|"order_e2l.respond()"| E2L
    E2L -->|"+ resp_latency"| LocalRecv
```

The `order_bus()` function creates two latency-aware channels:
- `LocalToExch`: Local to exchange (applies `entry_latency`).
- `ExchToLocal`: Exchange to local (applies `resp_latency`).

Each channel maintains pending orders and a `LatencyModel` to compute arrival timestamps. Orders are delivered when the simulation `cur_ts` reaches the calculated arrival time.

**Sources:** [hftbacktest/src/backtest/order/mod.rs:1-12](), [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:78-100](), [hftbacktest/src/backtest/proc/partialfillexchange.rs:92-114]()

## Multi-Asset Backtesting

The `Backtest` struct supports simultaneous simulation of multiple assets, each with independent components.

### Per-Asset State Management

**Diagram: BacktestProcessorState structure**

```mermaid
graph TB
    subgraph "Asset 0"
        L0["BacktestProcessorState&lt;L&gt;<br/>data: Data&lt;D&gt;<br/>processor: Box&lt;L&gt;"]
        E0["BacktestProcessorState&lt;E&gt;<br/>data: Data&lt;D&gt;<br/>processor: Box&lt;E&gt;"]
    end
    
    Backtest["Backtest&lt;MD&gt;<br/>local: Vec&lt;BacktestProcessorState&lt;L&gt;&gt;<br/>exch: Vec&lt;BacktestProcessorState&lt;E&gt;&gt;"]
    EventSet["EventSet<br/>(tracks next events for all assets)"]
    
    Backtest --> EventSet
    Backtest --> L0
    Backtest --> E0
```

Each asset is represented by a `BacktestProcessorState<P: Processor>` struct containing:
- `data: Data<D>` - Current data chunk in memory.
- `processor: P` - The processor implementation (local or exchange).
- `reader: Reader<D>` - Data reader for loading subsequent chunks.
- `row: Option<usize>` - Current row index within the data chunk.

**Sources:** [hftbacktest/src/backtest/mod.rs:626-640](), [hftbacktest/src/backtest/mod.rs:604-617]()

## Building a Backtest

The system uses a builder pattern (`L2AssetBuilder`, `L3AssetBuilder`) to construct assets with specific models.

### Asset Configuration Dimensions

- **Asset Type**: `LinearAsset` or `InverseAsset`.
- **Latency Model**: e.g., `ConstantLatency`.
- **Queue Model**: e.g., `RiskAdverseQueueModel`, `ProbQueueModel`.
- **Exchange Kind**: `NoPartialFillExchange` or `PartialFillExchange`.
- **Fee Model**: e.g., `TradingValueFeeModel`.

**Sources:** [hftbacktest/src/backtest/mod.rs:134-145](), [hftbacktest/src/backtest/mod.rs:126-131](), [hftbacktest/src/backtest/models/mod.rs]()

### Rust API Example

```rust
let asset = Asset::l2_builder()
    .data(vec![DataSource::File("data.npy".to_string())])
    .latency_model(ConstantLatency::new(10_000, 10_000))
    .asset_type(LinearAsset::new(1.0))
    .queue_model(RiskAdverseQueueModel::default())
    .exchange(ExchangeKind::NoPartialFillExchange)
    .build()?;
```

**Sources:** [hftbacktest/src/backtest/mod.rs:147-246](), [hftbacktest/src/backtest/mod.rs:269-339]()

## Accuracy and Realism

### Latency Accounting
The system tracks separate timestamps for exchange and local views. `FeedLatencyAdjustment` can be used to shift timestamps if data was collected at a different location than where the strategy runs.

**Sources:** [hftbacktest/src/backtest/data/mod.rs:152-178](), [hftbacktest/src/backtest/mod.rs:189-194]()

### Queue Position Simulation
Queue models like `RiskAdverseQueueModel` or `ProbQueueModel` simulate the order's position in the book. Fills occur based on price crossing or trade events that exhaust the volume ahead of the order.

**Sources:** [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:114-162](), [hftbacktest/src/backtest/proc/partialfillexchange.rs:128-206]()

### Exchange Matching Rules
- **NoPartialFillExchange**: Requires the full order quantity to be executable or for the order to be at the front of the queue during a trade.
- **PartialFillExchange**: Allows partial execution based on available trade volume at the order's price level.

**Sources:** [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:39-63](), [hftbacktest/src/backtest/proc/partialfillexchange.rs:39-76]()

---

