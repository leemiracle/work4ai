<!-- source: DeepWiki mcp.deepwiki.com · repo nkaz001/hftbacktest · page 8 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [ROADMAP.md](ROADMAP.md)
- [docs/index.rst](docs/index.rst)
- [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs](hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs)
- [hftbacktest/src/backtest/proc/nopartialfillexchange.rs](hftbacktest/src/backtest/proc/nopartialfillexchange.rs)
- [hftbacktest/src/backtest/proc/partialfillexchange.rs](hftbacktest/src/backtest/proc/partialfillexchange.rs)
- [hftbacktest/src/depth/btreemarketdepth.rs](hftbacktest/src/depth/btreemarketdepth.rs)
- [hftbacktest/src/depth/fuse.rs](hftbacktest/src/depth/fuse.rs)
- [hftbacktest/src/depth/hashmapmarketdepth.rs](hftbacktest/src/depth/hashmapmarketdepth.rs)
- [hftbacktest/src/depth/mod.rs](hftbacktest/src/depth/mod.rs)
- [hftbacktest/src/depth/roivectormarketdepth.rs](hftbacktest/src/depth/roivectormarketdepth.rs)
- [hftbacktest/src/live/bot.rs](hftbacktest/src/live/bot.rs)
- [hftbacktest/src/live/mod.rs](hftbacktest/src/live/mod.rs)
- [hftbacktest/src/types.rs](hftbacktest/src/types.rs)
- [py-hftbacktest/hftbacktest/__init__.py](py-hftbacktest/hftbacktest/__init__.py)
- [py-hftbacktest/pyproject.toml](py-hftbacktest/pyproject.toml)

</details>



This glossary defines technical terms, abstractions, and domain-specific jargon used throughout the `hftbacktest` codebase. It serves as a reference for onboarding engineers to understand how high-frequency trading (HFT) concepts map to specific Rust and Python entities.

## Core System Abstractions

### Bot
The unified interface for interacting with the trading system. It provides methods for order management, market data access, and time control.
*   **Code Entity**: `Bot` trait in [hftbacktest/src/types.rs:15]()
*   **Implementation**: `LiveBot` for real-time execution [hftbacktest/src/live/bot.rs:192]() and various backtest implementations like `HashMapMarketDepthBacktest` [py-hftbacktest/hftbacktest/__init__.py:189]().

### Asset / Instrument
A single tradable entity (e.g., BTCUSDT). In backtesting, this includes the data buffers and models associated with the symbol.
*   **Code Entity**: `BacktestAsset` [py-hftbacktest/hftbacktest/__init__.py:118]() and `Instrument` [hftbacktest/src/live/mod.rs]().

### Processor
A component responsible for handling events at a specific location in the simulated network.
*   **LocalProcessor**: Simulates the strategy side (latency, local order book).
*   **ExchangeProcessor**: Simulates the exchange matching engine (matching logic, queue position).
*   **Code Entity**: `Processor` trait [hftbacktest/src/backtest/proc/mod.rs]().

## Market Depth Models
Market depth represents the order book state. `hftbacktest` provides multiple implementations optimized for different use cases.

| Term | Description | Code Pointer |
| :--- | :--- | :--- |
| **HashMap** | Standard L2/L3 depth using a hash map for price levels. | [hftbacktest/src/depth/hashmapmarketdepth.rs]() |
| **ROIVector** | Optimized for a "Range of Interest" (ROI). Uses a fixed-size vector for O(1) access to price levels near the mid-price. | [hftbacktest/src/depth/roivectormarketdepth.rs:15]() |
| **BTree** | Uses a B-Tree for price levels, maintaining sorted order naturally. | [hftbacktest/src/depth/btreemarketdepth.rs]() |
| **Fused** | A specialized model that merges multiple data streams and handles out-of-order timestamps by "fusing" events. | [hftbacktest/src/depth/fuse.rs:23]() |

### Code Mapping: Market Depth Implementation
The following diagram bridges the conceptual market models to their Rust implementations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        L2["Level 2 (Price Aggregated)"]
        L3["Level 3 (Order-by-Order)"]
        ROI["Range of Interest"]
    end

    subgraph "Code Entity Space"
        MD_Trait["MarketDepth Trait"]
        L2_Trait["L2MarketDepth Trait"]
        L3_Trait["L3MarketDepth Trait"]
        
        HM["HashMapMarketDepth"]
        RV["ROIVectorMarketDepth"]
        BT["BTreeMarketDepth"]
        FM["FusedHashMapMarketDepth"]
    end

    L2 --> L2_Trait
    L3 --> L3_Trait
    ROI --> RV

    L2_Trait -.-> HM
    L2_Trait -.-> RV
    L3_Trait -.-> HM
    L3_Trait -.-> BT
    
    MD_Trait --> HM
    MD_Trait --> RV
    MD_Trait --> BT
    MD_Trait --> FM
```
**Sources**: [hftbacktest/src/depth/mod.rs](), [hftbacktest/src/depth/roivectormarketdepth.rs:15](), [hftbacktest/src/depth/fuse.rs:23]()

## Event System Jargon

### Local vs. Exchange Timestamps
*   **Exch TS**: The time an event occurred at the exchange matching engine.
*   **Local TS**: The time the strategy (local bot) received the event.
*   **Code Entity**: `Event` struct fields `exch_ts` and `local_ts` [hftbacktest/src/types.rs:244]().

### Event Flags
Bitwise flags used to categorize market and local events.
*   **DEPTH_EVENT**: Market depth update [hftbacktest/src/types.rs:158]().
*   **TRADE_EVENT**: Market trade execution [hftbacktest/src/types.rs:161]().
*   **EXCH_EVENT**: Event valid for exchange processing [hftbacktest/src/types.rs:185]().
*   **LOCAL_EVENT**: Event valid for local strategy processing [hftbacktest/src/types.rs:189]().

## Simulation Models

### Queue Model
Determines where a limit order sits in the order book and when it gets filled based on trades occurring at that price level.
*   **Logic**: Updates `q_ahead` (quantity ahead of the order).
*   **Code Entity**: `QueueModel` trait [hftbacktest/src/backtest/models/mod.rs]().

### Latency Model
Simulates the time delay for an order to reach the exchange and for the response to return.
*   **IntpOrderLatency**: Interpolates latency based on historical request/response data.
*   **Code Entity**: `LatencyModel` trait [hftbacktest/src/backtest/models/mod.rs]().

### Exchange Model
Simulates the matching engine logic.
*   **PartialFillExchange**: Allows an order to be filled in multiple pieces [hftbacktest/src/backtest/proc/partialfillexchange.rs:78]().
*   **NoPartialFillExchange**: Orders are either fully filled or not at all [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:64]().

## Live Trading Jargon

### Connector
An external process that communicates with a specific exchange (e.g., Binance) via WebSockets/REST and forwards data to the bot via IPC.
*   **Code Entity**: `Connector` trait [hftbacktest/src/live/mod.rs]().

### IPC (Iceoryx2)
The zero-copy Inter-Process Communication framework used to bridge the Bot and the Connector.
*   **Code Entity**: `Channel` trait [hftbacktest/src/live/ipc.rs]() and `LiveEvent` enum [hftbacktest/src/types.rs:128]().

### Code Mapping: Live Trading Data Flow
This diagram shows how live concepts map to the message-passing entities in the code.

```mermaid
graph LR
    subgraph "External Space"
        EX["Exchange (Binance/Bybit)"]
    end

    subgraph "Connector Process"
        CONN["Connector Trait Implementation"]
        WS["WebSocket Stream"]
    end

    subgraph "Bot Process"
        LB["LiveBot"]
        CH["Channel (IPC)"]
    end

    EX <== "Market Data / REST" ==> WS
    WS --> CONN
    CONN -- "LiveEvent" --> CH
    CH -- "LiveEvent" --> LB
    LB -- "LiveRequest" --> CH
    CH -- "LiveRequest" --> CONN
```
**Sources**: [hftbacktest/src/live/bot.rs:192](), [hftbacktest/src/types.rs:128](), [hftbacktest/src/types.rs:230]()

## Abbreviations Table

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **BBO** | Best Bid and Offer | The highest bid and lowest ask in the book. |
| **GTC** | Good 'Til Cancelled | Time-in-force: Order stays until filled or cancelled [hftbacktest/src/types.rs:354](). |
| **GTX** | Post-Only | Time-in-force: Order only provides liquidity [hftbacktest/src/types.rs:356](). |
| **MBP** | Market-By-Price | Level 2 data where orders at the same price are aggregated. |
| **MBO** | Market-By-Order | Level 3 data where individual orders are visible. |
| **ROI** | Range of Interest | A price range around the mid-price used for optimization [hftbacktest/src/depth/roivectormarketdepth.rs:56](). |
| **PnL** | Profit and Loss | Strategy performance metric. |

**Sources**: [hftbacktest/src/types.rs:1-200](), [hftbacktest/src/backtest/proc/partialfillexchange.rs:1-100](), [hftbacktest/src/depth/roivectormarketdepth.rs:1-82](), [py-hftbacktest/hftbacktest/__init__.py:1-115]()