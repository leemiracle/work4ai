<!-- source: DeepWiki mcp.deepwiki.com · repo nkaz001/hftbacktest · page 7 Advanced Topics · fetched 2026-11-12 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hftbacktest/src/backtest/mod.rs](hftbacktest/src/backtest/mod.rs)
- [hftbacktest/src/backtest/proc/mod.rs](hftbacktest/src/backtest/proc/mod.rs)
- [hftbacktest/src/depth/btreemarketdepth.rs](hftbacktest/src/depth/btreemarketdepth.rs)
- [hftbacktest/src/depth/fuse.rs](hftbacktest/src/depth/fuse.rs)
- [hftbacktest/src/depth/hashmapmarketdepth.rs](hftbacktest/src/depth/hashmapmarketdepth.rs)
- [hftbacktest/src/depth/mod.rs](hftbacktest/src/depth/mod.rs)
- [hftbacktest/src/depth/roivectormarketdepth.rs](hftbacktest/src/depth/roivectormarketdepth.rs)

</details>



This page covers advanced techniques and optimizations for experienced users who need fine-grained control over backtesting behavior, custom model implementations, performance tuning, and troubleshooting. These topics assume familiarity with the core backtesting concepts.

For basic backtesting configuration, see [Asset Configuration](#2.2). For implementing strategies, see [Example Strategies](#5). For data preparation, see [Data Preparation](#2.10).

## Topics Covered

- **Custom Queue Models**: Implement specialized queue position estimation for unique market microstructure assumptions.
- **Accelerated Backtesting**: Trade accuracy for speed through simplified models and preprocessing.
- **Latency Impact Analysis**: Methods for analyzing how latency affects strategy profitability.
- **Level-3 Order Book Backtesting**: Using Market-By-Order data for highest fidelity simulation.
- **FusedHashMapMarketDepth Deep Dive**: Technical details on timestamp-based event fusion and handling out-of-order data.
- **Debugging Backtest vs Live Discrepancies**: Systematic approach to diagnosing differences between simulation and reality.

---

## Custom Queue Models

Queue models estimate your order's position in the queue at each price level, determining when your order gets filled. HftBacktest provides several built-in models, but advanced users can implement custom queue models for specialized market microstructure assumptions.

### QueueModel Trait for L2 Data

The `QueueModel<MD>` trait defines the interface for Level 2 queue position estimation. Custom implementations must provide methods that track queue position as market conditions change.

```mermaid
graph TB
    subgraph "QueueModel Trait Interface"
        QM["QueueModel&lt;MD&gt;"]
        NEW["new_order(order, depth)<br/>Initialize queue position"]
        TRADE["trade(order, qty, depth)<br/>Adjust on market trades"]
        DEPTH["depth(order, prev_qty, new_qty, depth)<br/>Adjust on depth changes"]
        FILLED["is_filled(order, depth) → f64<br/>Check if order is filled"]
    end
    
    subgraph "Built-in L2 Models"
        RISK["RiskAdverseQueueModel<br/>Conservative estimation"]
        PROB["ProbQueueModel<br/>Probability-based"]
    end
    
    QM --> NEW
    QM --> TRADE
    QM --> DEPTH
    QM --> FILLED
    
    RISK -.implements.-> QM
    PROB -.implements.-> QM
```

**Queue Model Lifecycle**
Sources: [hftbacktest/src/backtest/models/mod.rs:24-40](), [hftbacktest/src/backtest/models/mod.rs:160-217]()

For details, see [Custom Queue Models](#7.1).

### L3QueueModel Trait for Market-By-Order Data

For Level 3 Market-By-Order feeds, the `L3QueueModel<MD>` trait manages order queues using actual market feed order IDs. This provides FIFO queue position tracking with precise order-by-order execution.

```mermaid
graph TB
    subgraph "L3QueueModel Trait Interface"
        L3QM["L3QueueModel&lt;MD&gt;"]
        ADD_BT["add_backtest_order(order, depth)"]
        ADD_MF["add_market_feed_order(event, depth)"]
        FILL["fill_market_feed_order(order_id, event, depth)"]
    end
    
    subgraph "L3FIFOQueueModel Implementation"
        FIFO["L3FIFOQueueModel"]
        BT_MAP["backtest_orders: HashMap&lt;OrderId, (Side, i64)&gt;"]
        MF_MAP["mkt_feed_orders: HashMap&lt;OrderId, (Side, i64)&gt;"]
    end
    
    L3QM --> ADD_BT
    L3QM --> ADD_MF
    L3QM --> FILL
    FIFO -.implements.-> L3QM
```

Sources: [hftbacktest/src/backtest/models/mod.rs:332-378](), [hftbacktest/src/backtest/mod.rs:13-15]()

---

## Accelerated Backtesting

Accelerated backtesting trades accuracy for speed. This is particularly useful for parameter optimization where thousands of runs are required.

- **Simplified Exchange Models**: Using `NoPartialFillExchange` [hftbacktest/src/backtest/proc/mod.rs:8-8]() is faster than `PartialFillExchange` [hftbacktest/src/backtest/proc/mod.rs:9-9]() as it avoids iterating through depth levels for partial fills.
- **Parallel Data Loading**: The `parallel_load` feature in `L2AssetBuilder` [hftbacktest/src/backtest/mod.rs:179-183]() reduces idle time by loading the next data chunk in a background thread.
- **Queue Simplification**: Using `RiskAdverseQueueModel` avoids complex probability calculations during depth updates [hftbacktest/src/backtest/models/mod.rs:42-96]().

For details, see [Accelerated Backtesting](#7.2).

---

## Latency Impact Analysis

Analyzing how order and feed latency affect strategy profitability is critical for high-frequency strategies.

- **Latency Models**: The framework supports `ConstantLatency` and `IntpOrderLatency` [hftbacktest/src/backtest/models/mod.rs:244-245]().
- **Latency Retrieval**: The `LocalProcessor` trait provides methods like `order_latency()` and `feed_latency()` [hftbacktest/src/backtest/proc/mod.rs:96-100]() to monitor simulated delays.
- **Latency Offset**: `latency_offset` [hftbacktest/src/backtest/mod.rs:189-193]() can be used to simulate geographic distance between the data source and the execution venue.

For details, see [Latency Impact Analysis](#7.3).

---

## Level-3 Order Book Backtesting

Level-3 (L3) backtesting uses Market-By-Order data to provide the highest fidelity simulation. Instead of aggregated price levels, the simulation tracks individual orders.

- **L3 Builders**: Use `Asset::l3_builder` [hftbacktest/src/backtest/mod.rs:112-123]() to configure an L3 backtest.
- **L3 Components**: Requires an `L3MarketDepth` [hftbacktest/src/depth/mod.rs:117-117](), `L3QueueModel` [hftbacktest/src/backtest/models/mod.rs:332-332](), and `L3NoPartialFillExchange` [hftbacktest/src/backtest/proc/mod.rs:16-16]().
- **FIFO Matching**: The `L3FIFOQueueModel` [hftbacktest/src/backtest/models/mod.rs:480-480]() tracks the exact position of strategy orders relative to market orders.

For details, see [Level-3 Order Book Backtesting](#7.4).

---

## FusedHashMapMarketDepth Deep Dive

`FusedHashMapMarketDepth` [hftbacktest/src/depth/fuse.rs:23-23]() is designed for high-performance market depth maintenance, particularly when dealing with out-of-order data or fusing multiple streams.

| Feature | Description |
|---------|-------------|
| **Timestamp Fusion** | Each price level tracks its own `exch_ts` to prevent stale updates [hftbacktest/src/depth/fuse.rs:12-15](). |
| **Out-of-Order Handling** | Updates with older timestamps than the current level state are ignored [hftbacktest/src/depth/fuse.rs:98-115](). |
| **Crossing Logic** | Handles scenarios where the best bid crosses the best ask due to feed latency [hftbacktest/src/depth/fuse.rs:148-179](). |

For details, see [FusedHashMapMarketDepth Deep Dive](#7.5).

---

## Debugging Backtest vs Live Discrepancies

Differences between backtest and live results often stem from latency assumptions, queue model inaccuracies, or data quality issues.

- **Order Latency Verification**: Use `order_latency()` [hftbacktest/src/backtest/proc/mod.rs:100-100]() to compare simulated latencies against live logs.
- **Feed Latency Verification**: Monitor `feed_latency()` [hftbacktest/src/backtest/proc/mod.rs:96-96]() to ensure the simulation sees data at the same time the live bot would.
- **Status Tracking**: Verify that order status transitions in backtest match the exchange's behavior.

For details, see [Debugging Backtest vs Live Discrepancies](#7.6).

Sources: [hftbacktest/src/backtest/mod.rs:1-123](), [hftbacktest/src/backtest/proc/mod.rs:1-156](), [hftbacktest/src/depth/mod.rs:1-165](), [hftbacktest/src/depth/fuse.rs:1-190]().

---

