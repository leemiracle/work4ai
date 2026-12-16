# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [ROADMAP.md](ROADMAP.md)
- [collector/Cargo.toml](collector/Cargo.toml)
- [connector/Cargo.toml](connector/Cargo.toml)
- [docs/images/CRVUSDT_chart.png](docs/images/CRVUSDT_chart.png)
- [docs/images/CRVUSDT_depth.png](docs/images/CRVUSDT_depth.png)
- [docs/images/arch.png](docs/images/arch.png)
- [docs/index.rst](docs/index.rst)
- [hftbacktest-derive/Cargo.toml](hftbacktest-derive/Cargo.toml)
- [hftbacktest/Cargo.toml](hftbacktest/Cargo.toml)

</details>



HftBacktest is a high-frequency trading backtesting and live trading framework that enables accurate simulation and deployment of market-making and HFT strategies. The framework prioritizes accuracy in backtesting by accounting for feed latency, order latency, and queue position dynamics during order fill simulation. Strategies developed and validated in backtesting can be deployed in live trading using the same algorithm code.

## Purpose and Design Philosophy

The framework addresses a critical challenge in HFT strategy development: backtesting must accurately reflect real-world execution conditions rather than relying on overly pessimistic or optimistic assumptions. The system aims to provide market replay-based backtesting where results closely align with live trading outcomes for the same time period, enabling confident strategy validation before live deployment.

Key design principles:

- **Dual-mode operation**: The same strategy code runs in both backtesting (via `build_hashmap_backtest`, `build_roivec_backtest`) and live trading (via `LiveBot`).
- **Modular simulation**: Configurable components (queue models, exchange models, latency models, fee models) allow precise control over simulation fidelity.
- **Performance-critical core**: Rust implementation provides high-performance event processing while Python interfaces enable rapid strategy development via Numba JIT compilation.
- **Full order book reconstruction**: Support for Level-2 Market-By-Price and Level-3 Market-By-Order feeds enables realistic market depth modeling.

This document covers the overall system architecture, core capabilities, and installation. For detailed backtesting concepts, see [Backtesting](#2). For Python API usage, see [Python Interface](#3). For live trading deployment, see [Live Trading](#4).

Sources: [README.rst:7-52](), [docs/index.rst:10-55]()

## System Architecture

HftBacktest implements a Python-Rust hybrid architecture where Python provides strategy development interfaces while Rust delivers performance-critical event processing. The system operates in two modes: backtesting (historical simulation) and live trading (real-time execution), with shared strategy code between both modes.

### Python-Rust Layer Architecture

The following diagram shows how user-facing Python APIs map to Rust core components:

Title: Python-Rust Layer Architecture
```mermaid
graph TB
    subgraph "Python Layer - py-hftbacktest"
        InitPy["__init__.py<br/>Public API exports"]
        BacktestAsset["BacktestAsset<br/>Configuration class"]
        LiveInstrument["LiveInstrument<br/>Configuration class"]
        Builders["Builder functions<br/>build_hashmap_backtest()<br/>build_roivec_backtest()"]
        BindingPy["binding.py<br/>ctypes FFI wrapper"]
    end
    
    subgraph "Rust Core - hftbacktest crate"
        BacktestMod["backtest module<br/>Historical simulation"]
        AssetImpl["Asset struct<br/>Multi-component container"]
        LocalProc["LocalProcessor<br/>Trader state machine"]
        ExchProc["Exchange processors<br/>PartialFillExchange<br/>NoPartialFillExchange"]
        DepthImpl["Market depth<br/>HashMapMarketDepth<br/>ROIVectorMarketDepth<br/>BTreeMarketDepth"]
    end
    
    subgraph "Live Trading - connector crate"
        LiveBotTrait["LiveBot trait<br/>Bot interface"]
        ConnectorImpl["Connector trait<br/>BinanceFutures<br/>BinanceSpot<br/>Bybit"]
        IceoryxIPC["iceoryx2<br/>Zero-copy IPC"]
    end
    
    InitPy --> BacktestAsset
    InitPy --> LiveInstrument
    InitPy --> Builders
    InitPy --> BindingPy
    
    BindingPy --> BacktestMod
    BindingPy --> LiveBotTrait
    Builders --> BacktestMod
    
    BacktestMod --> AssetImpl
    AssetImpl --> LocalProc
    AssetImpl --> ExchProc
    AssetImpl --> DepthImpl
    
    LiveInstrument --> LiveBotTrait
    LiveBotTrait --> IceoryxIPC
    IceoryxIPC --> ConnectorImpl
```

For details, see [System Architecture](#1.1).

Sources: [hftbacktest/src/backtest/mod.rs:1-100](), [hftbacktest/src/depth/mod.rs:1-50](), [connector/Cargo.toml:1-15]()

## Key Features

HftBacktest provides high-fidelity simulation features required for high-frequency trading research.

### Accurate Fill Simulation
The framework accounts for order queue position using various models like `RiskAverse`, `Probability`, and `L3FifoQueueModel` [hftbacktest/src/backtest/models/mod.rs:1-50](). It supports Level-2 and Level-3 Market-By-Order feeds [README.rst:17-19]().

### Latency Modeling
Backtests account for both feed and order latency using provided models like `ConstantLatency` or `IntpOrderLatency`, or custom implementations [README.rst:18-19]().

### Multi-Asset Support
The framework supports backtesting and live trading of multi-asset and multi-exchange models simultaneously [README.rst:20-23]().

### Unified Backtest/Live Code
A central capability is the deployment of a live trading bot using the exact same algorithm code validated in backtesting [README.rst:21-24]().

For details, see [Key Features](#1.2).

Sources: [README.rst:12-21](), [docs/index.rst:15-24](), [hftbacktest/src/backtest/models/mod.rs:1-100]()

## System Interaction and Bot API

The following diagram illustrates how the strategy interacts with the system through the `Bot` trait, bridging natural language strategy logic to code entities.

Title: Strategy-to-Bot Interaction
```mermaid
graph LR
    subgraph "Natural Language Space"
        S1["Place Limit Order"]
        S2["Check Market Depth"]
        S3["Advance Time"]
        S4["Manage Position"]
    end

    subgraph "Code Entity Space (Bot Trait)"
        B1["submit_buy_order()<br/>submit_sell_order()"]
        B2["depth()<br/>best_bid / best_ask"]
        B3["elapse()<br/>wait_next_feed()"]
        B4["position()<br/>orders()"]
    end

    subgraph "Execution Mode"
        BT["Backtest Instance<br/>(Historical Replay)"]
        LV["LiveBot Instance<br/>(iceoryx2 IPC)"]
    end

    S1 --> B1
    S2 --> B2
    S3 --> B3
    S4 --> B4

    B1 --> BT
    B1 --> LV
    B2 --> BT
    B2 --> LV
```

Sources: [hftbacktest/src/backtest/mod.rs:500-700](), [hftbacktest/src/live/mod.rs:1-200](), [README.rst:86-150]()

## Installation and Setup

HftBacktest supports Python 3.11+ and can be installed via `pip` [README.rst:60-64]().

```console
pip install hftbacktest
```

For building from source or setting up the Rust environment, see [Installation and Setup](#1.3).

Sources: [README.rst:57-70](), [hftbacktest/Cargo.toml:19]()

## Design Philosophy: Why Accuracy Matters

Trading is a competitive field where small edges make a significant difference. HftBacktest is designed so that backtesting truly reflects real-world execution. If you run a live trading strategy, the backtest for that exact period should produce results that closely align with the actual results. Accurate backtesting is the foundation; without it, further analysis like optimization or risk management becomes unreliable [README.rst:36-52]().

Sources: [README.rst:36-52](), [docs/index.rst:39-55]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [collector/Cargo.toml](collector/Cargo.toml)
- [collector/src/error.rs](collector/src/error.rs)
- [collector/src/file.rs](collector/src/file.rs)
- [connector/Cargo.toml](connector/Cargo.toml)
- [hftbacktest-derive/Cargo.toml](hftbacktest-derive/Cargo.toml)
- [hftbacktest/Cargo.toml](hftbacktest/Cargo.toml)
- [hftbacktest/src/lib.rs](hftbacktest/src/lib.rs)
- [hftbacktest/src/prelude.rs](hftbacktest/src/prelude.rs)
- [py-hftbacktest/src/backtest.rs](py-hftbacktest/src/backtest.rs)
- [py-hftbacktest/src/lib.rs](py-hftbacktest/src/lib.rs)
- [py-hftbacktest/src/live.rs](py-hftbacktest/src/live.rs)

</details>



## Purpose and Scope

This document describes the overall system architecture of HftBacktest, including the Python-Rust hybrid design, dual-mode operation (backtesting and live trading), and the interaction between major components. HftBacktest is a high-frequency trading framework designed for tick-by-tick simulation and live execution using the same algorithm code [hftbacktest/src/lib.rs:5-17]().

## High-Level System Layers

HftBacktest is organized into five distinct layers, each with specific responsibilities:

```mermaid
graph TB
    subgraph Layer1["Python User Interface Layer"]
        PY_API["py-hftbacktest/__init__.py<br/>Public API"]
        BUILDERS["BacktestAsset<br/>LiveInstrument<br/>Builder Classes"]
    end
    
    subgraph Layer2["Python-Rust FFI Layer"]
        BINDING["py-hftbacktest/src/lib.rs<br/>ctypes Bindings"]
        BUILD_HM["build_hashmap_backtest()"]
        BUILD_ROI["build_roivec_backtest()"]
        BUILD_LIVE["build_hashmap_livebot()<br/>build_roivec_livebot()"]
    end
    
    subgraph Layer3["Rust Backtesting Core"]
        BACKTEST["hftbacktest/src/backtest/mod.rs<br/>Backtest<MD>"]
        ASSET["Asset<L, E, D>"]
        LOCAL["LocalProcessor trait"]
        EXCH["Processor trait"]
        EVS["EventSet"]
    end
    
    subgraph Layer4["Rust Live Trading Core"]
        LIVEBOT["hftbacktest/src/live/mod.rs<br/>LiveBot<MD>"]
        IPC["Iceoryx2 Channels<br/>FromBot/ToBot"]
    end
    
    subgraph Layer5["Connector & Collector"]
        CONNECTOR["connector crate<br/>BinanceFuturesConnector<br/>BybitConnector"]
        COLLECTOR["collector crate<br/>Data Recording"]
    end
    
    PY_API --> BUILDERS
    BUILDERS --> BINDING
    BINDING --> BUILD_HM
    BINDING --> BUILD_ROI
    BINDING --> BUILD_LIVE
    BUILD_HM --> BACKTEST
    BUILD_ROI --> BACKTEST
    BACKTEST --> ASSET
    ASSET --> LOCAL
    ASSET --> EXCH
    BACKTEST --> EVS
    BUILD_LIVE --> LIVEBOT
    LIVEBOT --> IPC
    IPC --> CONNECTOR
    CONNECTOR --> COLLECTOR
```

**Sources:** [py-hftbacktest/src/lib.rs:1-124](), [hftbacktest/src/lib.rs:29-41](), [hftbacktest/Cargo.toml:23-26](), [connector/Cargo.toml:1-10](), [collector/Cargo.toml:1-8]()

### Layer Responsibilities

| Layer | Components | Primary Responsibility |
|-------|------------|----------------------|
| **Python User Interface** | `BacktestAsset`, `LiveBot` wrapper | Strategy development and configuration |
| **Python-Rust FFI** | `py-hftbacktest/src/lib.rs`, `backtest.rs`, `live.rs` | Type marshalling and object construction via C FFI |
| **Rust Backtesting Core** | `Backtest<MD>`, `Asset`, processors, `EventSet` | Historical simulation engine |
| **Rust Live Trading Core** | `LiveBot<MD>`, IPC channels | Real-time trading execution using Iceoryx2 |
| **Connector & Collector** | Exchange connectors, `RotatingFile` writer | External system integration and data logging |

**Sources:** [py-hftbacktest/src/lib.rs:108-124](), [hftbacktest/src/lib.rs:29-41](), [collector/src/file.rs:12-51]()

## Core Design Principles

### Python-Rust Hybrid Design

HftBacktest uses Python for strategy authoring and Rust for performance-critical execution. The integration is achieved through a thin FFI layer that exposes Rust's high-performance backtesting and live trading engines to Python.

```mermaid
graph LR
    subgraph Python["Python Layer"]
        STRATEGY["Numba Strategy Function<br/>@njit(cache=True)"]
        CONFIG["BacktestAsset Configuration<br/>Builder Pattern"]
    end
    
    subgraph FFI["FFI Boundary"]
        CTYPES["ctypes Foreign Function Interface"]
        PTR["Raw Pointer Passing<br/>Box::into_raw()"]
    end
    
    subgraph Rust["Rust Layer"]
        BACKTEST_IMPL["Backtest Implementation<br/>Type-safe Execution"]
        PROC_TRAIT["Processor Trait<br/>Polymorphic Processing"]
    end
    
    STRATEGY --> CTYPES
    CONFIG --> CTYPES
    CTYPES --> PTR
    PTR --> BACKTEST_IMPL
    BACKTEST_IMPL --> PROC_TRAIT
```

The Python layer exposes a high-level API through the `BacktestAsset` builder class [py-hftbacktest/src/lib.rs:108-124](). The FFI layer in `py-hftbacktest/src/backtest.rs` and `py-hftbacktest/src/live.rs` converts Python configurations into Rust structures and returns raw pointers to heap-allocated Rust objects [py-hftbacktest/src/backtest.rs:34-118]().

**Sources:** [py-hftbacktest/src/lib.rs:108-124](), [py-hftbacktest/src/backtest.rs:34-118](), [py-hftbacktest/src/live.rs:34-131]()

### Dual-Mode Architecture

The same strategy code executes in both backtesting and live trading modes through a unified `Bot` trait interface.

```mermaid
graph TB
    subgraph Strategy["User Strategy Code"]
        BOT_TRAIT["Bot Trait Interface<br/>hftbacktest/src/prelude.rs"]
    end
    
    subgraph BacktestMode["Backtesting Mode"]
        BACKTEST_IMPL["Backtest<MD><br/>Implements Bot"]
        HISTORICAL["Reader<Event><br/>hftbacktest/src/backtest/data/mod.rs"]
    end
    
    subgraph LiveMode["Live Trading Mode"]
        LIVEBOT_IMPL["LiveBot<MD><br/>Implements Bot"]
        IPC_RECV["IceoryxUnifiedChannel<br/>hftbacktest/src/live/ipc/iceoryx.rs"]
    end
    
    BOT_TRAIT --> BACKTEST_IMPL
    BOT_TRAIT --> LIVEBOT_IMPL
    BACKTEST_IMPL --> HISTORICAL
    LIVEBOT_IMPL --> IPC_RECV
```

Both `Backtest<MD>` and `LiveBot<MD>` implement the `Bot` trait. This allows a strategy function to call methods like `elapse()`, `submit_buy_order()`, or `depth()` without knowing whether it's running in backtesting or live mode [py-hftbacktest/src/backtest.rs:89-152](), [py-hftbacktest/src/live.rs:89-155]().

**Sources:** [py-hftbacktest/src/backtest.rs:89-152](), [py-hftbacktest/src/live.rs:89-155](), [hftbacktest/src/prelude.rs:1-2]()

### Modular Component System

The backtesting engine uses a procedural macro to generate combinations of configurable dimensions, ensuring high performance by avoiding dynamic dispatch at the innermost loops.

```mermaid
graph LR
    subgraph Configuration["Configuration Enums"]
        AT["AssetType<br/>Linear/Inverse"]
        LM["LatencyModel<br/>Constant/IntpOrder"]
        QM["QueueModel<br/>RiskAdverse/Prob/L3FIFO"]
        EK["ExchangeKind<br/>NoPartial/PartialFill"]
    end
    
    subgraph Macro["hftbacktest-derive<br/>build_asset! macro"]
        CODEGEN["Cartesian Product<br/>Code Generation"]
    end
    
    subgraph Result["Generated Asset<L, E, D>"]
        LOCAL_INST["LocalProcessor instance"]
        EXCH_INST["Processor instance"]
    end
    
    AT --> CODEGEN
    LM --> CODEGEN
    QM --> CODEGEN
    EK --> CODEGEN
    CODEGEN --> LOCAL_INST
    CODEGEN --> EXCH_INST
```

The `build_asset` procedural macro [py-hftbacktest/src/lib.rs:46]() generates the required types based on the `BacktestAsset` configuration [py-hftbacktest/src/lib.rs:108-124](). This includes asset types (Linear/Inverse), latency models, queue models, and exchange kinds [py-hftbacktest/src/lib.rs:66-105]().

**Sources:** [py-hftbacktest/src/lib.rs:46-124](), [hftbacktest-derive/Cargo.toml:1-7]()

## Backtesting Architecture

### Asset and Processor Structure

Each asset in a backtest consists of a `LocalProcessor` (trader view) and a `Processor` (exchange view), connected by an order bus and sharing an event reader.

```mermaid
graph TB
    subgraph AssetDef["Asset Structure"]
        LOCAL["local: Box<L><br/>LocalProcessor"]
        EXCH["exch: Box<E><br/>Processor"]
        READER["reader: Reader<D><br/>Event stream reader"]
    end
    
    subgraph LocalSide["Local Processor (Trader View)"]
        LOCAL_IMPL["Local / L3Local"]
        LOCAL_DEPTH["MarketDepth"]
        LOCAL_STATE["State"]
    end
    
    subgraph ExchSide["Exchange Processor (Exchange View)"]
        EXCH_IMPL["NoPartialFillExchange<br/>PartialFillExchange"]
        EXCH_DEPTH["MarketDepth"]
        QUEUE_MODEL["QueueModel"]
    end
    
    LOCAL --> LOCAL_IMPL
    EXCH --> EXCH_IMPL
    READER --> LOCAL_IMPL
    READER --> EXCH_IMPL
```

The `Asset` structure contains two separate processors that maintain independent state. The `local` processor represents the trader's view, receiving market data with feed latency and order responses. The `exch` processor represents the exchange's view, matching orders and simulating fills based on the selected `QueueModel` [py-hftbacktest/src/lib.rs:33-43]().

**Sources:** [py-hftbacktest/src/lib.rs:33-43](), [hftbacktest/src/lib.rs:31-34]()

## Live Trading Architecture

### Multi-Process Design via IPC

Live trading uses a separate connector process to handle exchange communication, providing fault isolation and low-latency interaction via Iceoryx2.

```mermaid
graph TB
    subgraph BotProcess["Bot Process"]
        LIVEBOT["LiveBot<MD>"]
        LOCAL_STATE["Local State"]
    end
    
    subgraph IPCLayer["IPC Layer (Iceoryx2)"]
        ICEORYX["IceoryxUnifiedChannel"]
    end
    
    subgraph ConnectorProcess["Connector Process"]
        CONN["Connector Trait Implementation"]
        FUSED["FusedHashMapMarketDepth"]
        EXCH_API["Exchange WebSocket/REST"]
    end
    
    LIVEBOT --> ICEORYX
    ICEORYX --> CONN
    CONN --> EXCH_API
```

The `LiveBot` communicates with a `connector` process using `IceoryxUnifiedChannel` [py-hftbacktest/src/live.rs:12-13](). The connector process manages WebSocket streams and REST API calls for exchanges like Binance or Bybit [connector/Cargo.toml:7-10]().

**Sources:** [py-hftbacktest/src/live.rs:12-13](), [connector/Cargo.toml:1-31](), [hftbacktest/src/lib.rs:37-38]()

### Data Collection

The `collector` utility is used to record live market data for future backtesting, ensuring that the same data used for live trading is available for simulation.

```mermaid
graph LR
    subgraph Exchange["Exchange API"]
        WS["WebSocket Feed"]
    end
    subgraph Collector["Collector Process"]
        RECV["Receiver Task"]
        ROT_FILE["RotatingFile Writer"]
    end
    
    WS --> RECV
    RECV --> ROT_FILE
    ROT_FILE --> GZ[".gz Files"]
```

The `RotatingFile` writer handles daily file rotation and Gzip compression for incoming market data events [collector/src/file.rs:12-51]().

**Sources:** [collector/src/file.rs:12-51](), [collector/Cargo.toml:1-23]()

---

# Page: Key Features

# Key Features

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

</details>



This document describes the key technical capabilities and design features of HftBacktest. For information about the overall architecture, see [System Architecture](#1.1). For details on specific backtesting components, see [Backtesting](#2).

HftBacktest is designed to provide high-fidelity simulation of high-frequency trading strategies with a focus on realistic order fill modeling, latency accounting, and seamless transition from backtesting to live trading. The framework combines a high-performance Rust core with a Python API that leverages Numba JIT compilation for strategy execution.

## Numba-Accelerated Strategy Execution

HftBacktest strategies are written as Python functions decorated with `@njit` (Numba's no-python JIT decorator), which compiles the strategy code to machine code at runtime. This approach provides near-native performance while maintaining Python's ease of use.

```mermaid
graph LR
    subgraph "Strategy Development"
        PYSTRAT["Python Strategy<br/>@njit decorated"]
        NUMBA["Numba JIT Compiler"]
        MACHINE["Machine Code"]
    end
    
    subgraph "Backtesting Interface"
        BINDING["binding.py<br/>ctypes FFI"]
        BUILDERS["Builder Functions<br/>build_hashmap_backtest<br/>build_roivec_backtest"]
    end
    
    subgraph "Rust Core"
        BACKTEST["Backtest struct"]
        ASSET["Asset<br/>Multi-component"]
        PROC["Processor trait<br/>LocalProcessor/Exchange"]
    end
    
    PYSTRAT --> NUMBA
    NUMBA --> MACHINE
    MACHINE --> BINDING
    BINDING --> BUILDERS
    BUILDERS --> BACKTEST
    BACKTEST --> ASSET
    ASSET --> PROC
```

**Strategy Interface**: The Python strategy function receives a backtest object (`hbt`) that exposes methods defined in the `LocalProcessor` trait. Key methods include:

| Method | Purpose | Rust Implementation |
|--------|---------|---------------------|
| `elapse(duration)` | Advance simulation time | [hftbacktest/src/backtest/proc/local.rs:313-332]() |
| `submit_buy_order()` / `submit_sell_order()` | Place orders | [hftbacktest/src/backtest/proc/local.rs:146-179]() |
| `cancel(order_id)` | Cancel existing order | [hftbacktest/src/backtest/proc/local.rs:216-234]() |
| `modify(order_id, price, qty)` | Modify order price/quantity | [hftbacktest/src/backtest/proc/local.rs:181-214]() |
| `depth(asset_no)` | Access market depth | [hftbacktest/src/backtest/proc/local.rs:252-254]() |
| `position(asset_no)` | Get current position | [hftbacktest/src/backtest/proc/local.rs:244-246]() |
| `orders(asset_no)` | Get active orders | [hftbacktest/src/backtest/proc/local.rs:256-258]() |

**Sources**: [README.rst:15](), [README.rst:86-132](), [hftbacktest/src/backtest/proc/local.rs:34-332]()

## Accurate Fill Simulation with Queue Position Modeling

A core feature of HftBacktest is its sophisticated order fill simulation that accounts for queue position dynamics. Unlike simple price-crossing models, HftBacktest simulates whether your order would actually get filled based on its position in the queue.

```mermaid
graph TB
    subgraph "Exchange Processor Models"
        PFE["PartialFillExchange<br/>Supports IOC/FOK/GTC/GTX<br/>Partial fills allowed"]
        NPFE["NoPartialFillExchange<br/>Supports GTC/GTX<br/>Full fill or none"]
        L3NPFE["L3NoPartialFillExchange<br/>Market-By-Order data<br/>FIFO queue simulation"]
    end
    
    subgraph "Queue Position Models"
        RISK["RiskAdverseQueueModel<br/>Conservative: only trade advances"]
        PROB["ProbQueueModel<br/>Probability-based advancement"]
        L3FIFO["L3FIFOQueueModel<br/>Exact FIFO order tracking"]
    end
    
    PFE --> RISK
    PFE --> PROB
    NPFE --> RISK
    NPFE --> PROB
    L3NPFE --> L3FIFO
```

**Exchange Processor Types**: These determine how orders are executed when they cross the market:

1. **PartialFillExchange** [hftbacktest/src/backtest/proc/partialfillexchange.rs:78-99](): Simulates partial fills for liquidity-taking orders. When your order price crosses the best bid/ask, it fills incrementally based on available depth at each price level. Supports all time-in-force types (GTC, GTX, FOK, IOC).
2. **NoPartialFillExchange** [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:64-85](): Simpler model where orders either fill completely or not at all. Liquidity-taking orders always fill fully at the best price. Only supports GTC and GTX time-in-force.
3. **L3NoPartialFillExchange** [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:58-70](): Uses Level-3 Market-By-Order data to maintain exact FIFO queues for all orders, providing the highest fidelity simulation.

**Queue Position Models**: These track your order's position in the queue at a given price level:

| Model | Queue Advancement Logic | Use Case |
|-------|------------------------|----------|
| `RiskAdverseQueueModel` | Only advances on trades at same price | Conservative estimation, suitable for strategies requiring high confidence fills |
| `ProbQueueModel` | Probabilistic advancement on depth changes | More realistic, accounts for order cancellations ahead in queue |
| `L3FIFOQueueModel` | Exact position tracking with MBO data | Highest accuracy when Level-3 data is available |

**Sources**: [hftbacktest/src/backtest/proc/partialfillexchange.rs:39-77](), [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:39-63](), [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:33-57](), [README.rst:19]()

## Multi-Level Market Depth Reconstruction

HftBacktest supports both Level-2 (Market-By-Price) and Level-3 (Market-By-Order) market data, with multiple implementations optimized for different use cases.

```mermaid
graph TB
    subgraph "Market Depth Trait Hierarchy"
        MD["MarketDepth trait<br/>best_bid/ask<br/>tick_size/lot_size"]
        L2["L2MarketDepth trait<br/>update_bid/ask_depth<br/>clear_depth"]
        L3["L3MarketDepth trait<br/>add/delete/modify_order"]
        SNAP["ApplySnapshot trait<br/>apply/generate_snapshot"]
    end
    
    subgraph "Implementation Classes"
        HMD["HashMapMarketDepth<br/>General purpose L2/L3<br/>O(1) access, scan for best"]
        ROIVMD["ROIVectorMarketDepth<br/>Performance-optimized L2/L3<br/>O(1) access within ROI"]
        BTMD["BTreeMarketDepth<br/>Ordered L2/L3<br/>O(log n) best access"]
        FHMD["FusedHashMapMarketDepth<br/>Timestamp-aware L2/L1<br/>Handles out-of-order events"]
    end
    
    MD --> L2
    MD --> L3
    MD -.implements.-> HMD
    MD -.implements.-> ROIVMD
    MD -.implements.-> BTMD
    MD -.implements.-> FHMD
    L2 -.implements.-> HMD
    L2 -.implements.-> ROIVMD
    L2 -.implements.-> BTMD
    L3 -.implements.-> HMD
    L3 -.implements.-> ROIVMD
    L3 -.implements.-> BTMD
```

**Market Depth Implementations**:

| Implementation | Data Structure | Best Access | Depth Access | Optimal For |
|---------------|----------------|-------------|--------------|-------------|
| `HashMapMarketDepth` | `HashMap<i64, f64>` | O(n) scan | O(1) | Sparse order books, missing updates [hftbacktest/src/depth/hashmapmarketdepth.rs:10-21]() |
| `ROIVectorMarketDepth` | `Vec<f64>` indexed by tick | O(1) | O(1) | Dense books, market-making near mid-price [hftbacktest/src/depth/roivectormarketdepth.rs:10-15]() |
| `BTreeMarketDepth` | `BTreeMap<i64, f64>` | O(log n) | O(log n) | Requires ordered iteration [hftbacktest/src/depth/btreemarketdepth.rs:18-22]() |
| `FusedHashMapMarketDepth` | `HashMap<i64, QtyTimestamp>` | O(n) scan | O(1) | Multiple data streams with timestamp tracking [hftbacktest/src/depth/fuse.rs:23-35]() |

**ROI Vector Optimization**: The `ROIVectorMarketDepth` [hftbacktest/src/depth/roivectormarketdepth.rs:15-28]() uses a contiguous vector for price levels within a specified Range of Interest (ROI). This provides cache-friendly O(1) access for strategies focused near the mid-price.

**Fused Depth for Multi-Stream Data**: The `FusedHashMapMarketDepth` [hftbacktest/src/depth/fuse.rs:57-73]() maintains per-level timestamps and handles out-of-order updates from multiple data sources. It only propagates updates with newer timestamps to prevent stale data from corrupting the order book [hftbacktest/src/depth/fuse.rs:98-107]().

**Sources**: [hftbacktest/src/depth/mod.rs:27-61](), [hftbacktest/src/depth/hashmapmarketdepth.rs:21-32](), [hftbacktest/src/depth/roivectormarketdepth.rs:15-28](), [hftbacktest/src/depth/btreemarketdepth.rs:24-33](), [hftbacktest/src/depth/fuse.rs:23-35]()

## Comprehensive Latency Modeling

HftBacktest accounts for both feed latency (market data delay) and order latency (order request/response delay) which critically impact high-frequency strategy performance.

```mermaid
graph LR
    subgraph "Order Flow with Latency"
        LOCAL["Local Processor<br/>submit_order()"]
        L2E_BUS["LocalToExch<br/>OrderBus with<br/>LatencyModel"]
        EXCH["Exchange Processor<br/>ack_new()"]
        E2L_BUS["ExchToLocal<br/>OrderBus with<br/>LatencyModel"]
        LOCAL_RESP["Local Processor<br/>process_recv_order()"]
    end
    
    subgraph "Feed Flow with Latency"
        MKT_DATA["Market Data Events"]
        FEED_PREPROC["FeedLatencyAdjustment<br/>Preprocessor"]
        LOCAL_DEPTH["Local Market Depth"]
    end
    
    LOCAL -->|"latency(order.local_ts)"| L2E_BUS
    L2E_BUS -->|"receives at exch_ts"| EXCH
    EXCH -->|"latency(order.exch_ts)"| E2L_BUS
    E2L_BUS -->|"receives at local_ts"| LOCAL_RESP
    
    MKT_DATA -->|"adjust feed latency"| FEED_PREPROC
    FEED_PREPROC --> LOCAL_DEPTH
```

**Latency Model Support**:
- **Feed and Order Latency**: Backtests account for both, using provided models or custom implementations [README.rst:18]().
- **Regional Adjustments**: Support for adjusting feed and order latency for exchanges in different regions if data was collected at a different site [ROADMAP.md:16]().

**Sources**: [README.rst:18](), [ROADMAP.md:16](), [ROADMAP.md:22]()

## Multi-Asset Portfolio Simulation

HftBacktest supports simultaneous backtesting of multiple assets with independent or correlated strategies. Each asset maintains its own state, order book, and event stream.

```mermaid
graph TB
    subgraph "Multi-Asset Backtest Structure"
        BT["Backtest"]
        EVS["EventSet<br/>Priority queue of all events"]
    end
    
    subgraph "Asset 0 Components"
        A0_LOCAL["LocalProcessor"]
        A0_EXCH["Exchange Processor"]
        A0_DEPTH["Market Depth"]
    end
    
    subgraph "Asset 1 Components"
        A1_LOCAL["LocalProcessor"]
        A1_EXCH["Exchange Processor"]
        A1_DEPTH["Market Depth"]
    end
    
    BT --> EVS
    EVS --> A0_LOCAL
    EVS --> A1_LOCAL
```

**Asset Support**:
- **Multi-Asset/Multi-Exchange**: Support for backtesting multi-asset and multi-exchange models [README.rst:20]().
- **Asset Types**: Support for Linear and Inverse asset types [hftbacktest/src/backtest/proc/partialfillexchange.rs:11]().

**Sources**: [README.rst:20](), [hftbacktest/src/backtest/proc/partialfillexchange.rs:78-85]()

## Unified Backtest-Live Trading Code

A distinguishing feature of HftBacktest is that the same algorithm code can run in both backtesting and live trading modes. This eliminates the "backtesting vs. live" discrepancy that plagues many trading systems.

**Key Design Elements**:
- **Same Algorithm Code**: Deployment of a live trading bot for quick prototyping and testing using the same algorithm code [README.rst:21]().
- **Rust Backend**: High-performance Rust implementation as the backend for both backtesting and live trading [ROADMAP.md:4]().
- **Live Connectors**: Currently supports Binance Futures and Bybit [README.rst:21]().
- **IPC Support**: Support for external connectors through IPC for multiple bots via a unified connection using `iceoryx2` [ROADMAP.md:28-30]().

**Sources**: [README.rst:21](), [ROADMAP.md:4](), [ROADMAP.md:28-30]()

## Fee Models and Trading Costs

HftBacktest supports multiple fee models to accurately simulate different exchange fee structures:

| Fee Model | Calculation Basis |
|-----------|-------------------|
| `TradingValue` | Fee per trading value (maker/taker) |
| `TradingQty` | Fee per trading quantity |
| `FlatPerTrade` | Flat fee per trade |
| `Directional` | Different fees based on trade direction |

**Sources**: [ROADMAP.md:19](), [hftbacktest/src/backtest/proc/partialfillexchange.rs:84]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-python.yml](.github/workflows/release-python.yml)
- [.readthedocs.yml](.readthedocs.yml)
- [py-hftbacktest/Cargo.toml](py-hftbacktest/Cargo.toml)
- [py-hftbacktest/LICENSE](py-hftbacktest/LICENSE)
- [py-hftbacktest/README.rst](py-hftbacktest/README.rst)

</details>



This document provides technical instructions for installing `hftbacktest`, covering both pre-built Python packages and building from source. `hftbacktest` is a hybrid system consisting of a high-performance Rust core and a Python interface designed for high-frequency trading simulation and live trading.

For information about the overall system architecture, see [1.1 System Architecture](). For writing your first strategy after installation, see [3.1 Getting Started]().

## Installation Overview

`hftbacktest` can be installed via two primary methods:

1.  **Production Installation**: Recommended for most users. Uses pre-built wheels from PyPI.
2.  **Development Installation**: Required for contributing to the core, using experimental features, or when pre-built wheels are not available for a specific architecture. This requires a Rust toolchain.

## Installation Architecture

The following diagram maps the installation process from source/package to the internal code entities.

```mermaid
graph TD
    subgraph "Distribution Space"
        PYPI["PyPI: hftbacktest"]
        GIT["GitHub: nkaz001/hftbacktest"]
    end
    
    subgraph "Build System (Code Entity Space)"
        MATURIN["maturin (Build Tool)"]
        CARGO_PY["py-hftbacktest/Cargo.toml"]
        CARGO_CORE["hftbacktest/Cargo.toml"]
        PYO3["PyO3 (Rust-Python Bindings)"]
    end
    
    subgraph "Artifact Space"
        WHEEL["Python Wheel (*.whl)"]
        DYLIB["hftbacktest.cdylib (Shared Object)"]
    end

    PYPI --> WHEEL
    GIT --> CARGO_PY
    CARGO_PY --> MATURIN
    MATURIN --> PYO3
    MATURIN --> CARGO_CORE
    PYO3 --> DYLIB
    DYLIB --> WHEEL
    WHEEL --> PYTHON_ENV["Python site-packages"]
```

**Installation Flow**: This diagram shows how the `py-hftbacktest/Cargo.toml` [py-hftbacktest/Cargo.toml:1-17]() acts as the bridge between the Rust core and the Python environment, managed by `maturin`.

Sources: [py-hftbacktest/Cargo.toml:1-17](), [.github/workflows/release-python.yml:45-51]()

## Requirements

### System Requirements

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.11+ | Primary API and Strategy interface [py-hftbacktest/README.rst:60]() |
| Rust | 1.91.1 | Core engine compilation (source builds) [.github/workflows/release-python.yml:21]() |
| Maturin | Latest | Build backend for Rust-Python extensions [.github/workflows/release-python.yml:46]() |

### Platform Support

The project provides automated wheel builds for the following platforms via GitHub Actions:

| Platform | Architecture | Runner |
|----------|-------------|--------|
| Linux (Manylinux 2_28) | x86_64, aarch64, armv7 | `ubuntu-latest` |
| Linux (Musllinux 1_2) | x86_64, aarch64, armv7 | `ubuntu-latest` |
| Windows | x64 | `windows-latest` |
| macOS | x86_64, aarch64 | `macos-14`, `macos-15-intel` |

Sources: [.github/workflows/release-python.yml:27-164]()

## Production Installation

### PyPI Installation

The standard way to install `hftbacktest` is via `pip`. This installs the `py-hftbacktest` package which includes the compiled Rust core as a shared library.

```bash
pip install hftbacktest
```

Sources: [py-hftbacktest/README.rst:64]()

### Verification

After installation, verify that the Python interface can correctly load the Rust-backed library:

```python
import hftbacktest
print(hftbacktest.__version__)
```

## Development Installation (Build from Source)

### Prerequisites

To build from source, you must have the Rust toolchain installed. The project specifically targets Rust version `1.91.1`.

```bash
# Install Rust
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
rustup default 1.91.1
```

Sources: [.github/workflows/release-python.yml:21](), [.readthedocs.yml:14-15]()

### Building with Maturin

`hftbacktest` uses `maturin` to manage the Python-Rust integration. The Python package is defined in the `py-hftbacktest` directory.

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/nkaz001/hftbacktest
    cd hftbacktest
    ```

2.  **Build and install in development mode**:
    This command compiles the Rust code and installs the package into your current Python environment.
    ```bash
    cd py-hftbacktest
    pip install maturin
    maturin develop --release
    ```

The `py-hftbacktest/Cargo.toml` file defines the `hftbacktest` crate as a `cdylib` [py-hftbacktest/Cargo.toml:8](), which allows it to be loaded by the Python interpreter. It depends on the core `hftbacktest` Rust crate located in the parent directory [py-hftbacktest/Cargo.toml:16]().

Sources: [py-hftbacktest/Cargo.toml:1-17](), [.github/workflows/release-python.yml:50]()

## Build Process Architecture

```mermaid
graph LR
    subgraph "Rust Workspace"
        CORE["hftbacktest (Core)"]
        DERIVE["hftbacktest-derive (Macros)"]
        PY_WRAPPER["py-hftbacktest (FFI)"]
    end

    subgraph "Build Features"
        BACKTEST["'backtest' (Default)"]
        LIVE["'live' (Optional)"]
        S3["'s3' (Default)"]
    end

    PY_WRAPPER -- "path dependency" --> CORE
    PY_WRAPPER -- "path dependency" --> DERIVE
    
    CORE -- "feature toggle" --> BACKTEST
    CORE -- "feature toggle" --> S3
    PY_WRAPPER -- "feature toggle" --> LIVE
```

**Code Dependency Map**: The Python package `py-hftbacktest` wraps the core Rust logic. By default, it enables `backtest` and `s3` features [py-hftbacktest/Cargo.toml:16](). The `live` feature is optional and provides trading connectors [py-hftbacktest/Cargo.toml:12]().

Sources: [py-hftbacktest/Cargo.toml:10-17]()

## Platform-Specific Build Notes

### Linux (ARMv7)
Building for `armv7` requires `gcc-multilib` to handle cross-compilation on standard x86_64 runners.
```bash
sudo apt-get update
sudo apt-get install -y gcc-multilib
```
Sources: [.github/workflows/release-python.yml:55-56]()

### macOS
Building on macOS requires `openssl`.
```bash
brew install openssl
```
Sources: [.github/workflows/release-python.yml:152]()

## Documentation Build

The documentation is built using Sphinx and requires the package to be installed in the environment to extract docstrings.

```bash
# From the project root
pip install -r docs/requirements.txt
pip install ./py-hftbacktest
cd docs
make html
```

Sources: [.readthedocs.yml:19-23]()

---

# Page: Backtesting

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

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hftbacktest/src/backtest/evs.rs](hftbacktest/src/backtest/evs.rs)
- [hftbacktest/src/backtest/mod.rs](hftbacktest/src/backtest/mod.rs)
- [hftbacktest/src/backtest/proc/mod.rs](hftbacktest/src/backtest/proc/mod.rs)
- [hftbacktest/src/live/bot.rs](hftbacktest/src/live/bot.rs)
- [hftbacktest/src/live/mod.rs](hftbacktest/src/live/mod.rs)
- [hftbacktest/src/types.rs](hftbacktest/src/types.rs)
- [hftbacktest/src/utils/aligned.rs](hftbacktest/src/utils/aligned.rs)
- [hftbacktest/src/utils/mod.rs](hftbacktest/src/utils/mod.rs)

</details>



This page explains the fundamental concepts underlying HftBacktest's backtesting engine: the event-driven architecture, timestamps, the dual-state (local vs exchange) design, the Asset model, and the event processing loop. Understanding these concepts is essential for effectively using the backtesting system.

For configuring specific assets and their parameters, see [Asset Configuration](2.2). For market depth implementations, see [Market Depth Models](2.3). For queue models and exchange processors, see [Queue Models](2.4) and [Exchange Models](2.5).

## Event-Driven Architecture

HftBacktest processes market activity and trading as discrete events at specific timestamps. The `EventSet` maintains a priority queue of events across all assets, scheduling them chronologically:

```mermaid
graph TB
    subgraph "Event Sources Per Asset"
        LOCAL_DATA["LocalData Events<br/>From data reader"]
        LOCAL_ORDER["LocalOrder Events<br/>Order responses arriving"]
        EXCH_DATA["ExchData Events<br/>From data reader"]
        EXCH_ORDER["ExchOrder Events<br/>Orders arriving at exchange"]
    end
    
    subgraph "EventSet Priority Queue"
        EVS["EventSet<br/>(hftbacktest/src/backtest/evs.rs)"]
        NEXT["next() → EventIntent<br/>asset_no, kind, timestamp"]
    end
    
    subgraph "Event Processing"
        PROC_LOCAL_DATA["Local.process()<br/>Update local depth"]
        PROC_LOCAL_ORDER["Local.process_recv_order()<br/>Update local orders"]
        PROC_EXCH_DATA["Exchange.process()<br/>Update exch depth"]
        PROC_EXCH_ORDER["Exchange.process_recv_order()<br/>Match orders"]
    end
    
    LOCAL_DATA --> EVS
    LOCAL_ORDER --> EVS
    EXCH_DATA --> EVS
    EXCH_ORDER --> EVS
    
    EVS --> NEXT
    NEXT -->|LocalData| PROC_LOCAL_DATA
    NEXT -->|LocalOrder| PROC_LOCAL_ORDER
    NEXT -->|ExchData| PROC_EXCH_DATA
    NEXT -->|ExchOrder| PROC_EXCH_ORDER
```

**EventSet Scheduling Architecture**

The `EventSet` ([hftbacktest/src/backtest/evs.rs:25-40]()) maintains four event types per asset, represented by the `EventIntentKind` enum ([hftbacktest/src/backtest/evs.rs:17-22]()):
1. **LocalData**: Market data arriving at the local processor.
2. **LocalOrder**: Order responses arriving from exchange to local.
3. **ExchData**: Market data arriving at the exchange processor.
4. **ExchOrder**: Order requests arriving from local to exchange.

Each event type has its own timestamp stored in an `AlignedArray` for cache efficiency ([hftbacktest/src/backtest/evs.rs:26]()), and `EventSet.next()` returns the earliest event across all assets and types ([hftbacktest/src/backtest/evs.rs:43-63]()).

Sources: [hftbacktest/src/backtest/evs.rs:7-106](), [hftbacktest/src/backtest/mod.rs:714-863]() (EventSet usage in Backtest.goto)

## The Asset Model

The backtesting system is organized around the `Asset` struct, which represents a single trading instrument. Each `Asset` consists of three core components that work together to simulate realistic trading:

```mermaid
graph TB
    subgraph "Asset Structure"
        ASSET["Asset&lt;L, E, D&gt;<br/>(hftbacktest/src/backtest/mod.rs)"]
        LOCAL["local: Box&lt;L&gt;<br/>LocalProcessor"]
        EXCH["exch: Box&lt;E&gt;<br/>Processor (Exchange)"]
        READER["reader: Reader&lt;D&gt;<br/>Data stream"]
    end
    
    ASSET --> LOCAL
    ASSET --> EXCH
    ASSET --> READER
    
    subgraph "Component Roles"
        LOCAL_ROLE["Local State<br/>Trader's view of market<br/>Pending orders<br/>Local market depth"]
        EXCH_ROLE["Exchange State<br/>Exchange's view<br/>Order matching<br/>Exchange market depth"]
        READER_ROLE["Data Feed<br/>Historical events<br/>Market updates"]
    end
    
    LOCAL -.represents.-> LOCAL_ROLE
    EXCH -.represents.-> EXCH_ROLE
    READER -.provides.-> READER_ROLE
```

**Asset Components and Their Roles**

The `Asset` struct is defined in [hftbacktest/src/backtest/mod.rs:82-86]():

- **local**: A `LocalProcessor` that maintains the trader's view of the market, including local market depth and pending orders.
- **exch**: A `Processor` that simulates the exchange's matching engine, maintaining exchange-side market depth and executing orders.
- **reader**: A `Reader` that streams historical market data events.

This separation enables the dual-state architecture described below.

Sources: [hftbacktest/src/backtest/mod.rs:82-123]()

## Dual-State Architecture: Local vs Exchange

HftBacktest simulates realistic trading by maintaining two separate states that mirror real-world trading environments:

```mermaid
graph LR
    subgraph "Local Side (Trader)"
        LOCAL_MD["Local MarketDepth<br/>Observed order book"]
        LOCAL_ORDERS["Local Orders HashMap<br/>Pending/active orders"]
        LOCAL_STATE["StateValues<br/>Position, balance, fees"]
    end
    
    subgraph "Order Bus"
        L2E["LocalToExch<br/>Order requests →"]
        E2L["ExchToLocal<br/>← Order responses"]
        LATENCY["LatencyModel<br/>Simulated delays"]
    end
    
    subgraph "Exchange Side (Matching Engine)"
        EXCH_MD["Exchange MarketDepth<br/>Actual order book"]
        EXCH_ORDERS["Exchange Orders HashMap<br/>Active orders + queues"]
        EXCH_STATE["StateValues<br/>Position tracking"]
        QUEUE["QueueModel<br/>Fill priority"]
    end
    
    LOCAL_ORDERS -->|submit_order| L2E
    L2E --> LATENCY
    LATENCY --> EXCH_ORDERS
    EXCH_ORDERS -->|fill/ack| E2L
    E2L --> LOCAL_ORDERS
    
    EXCH_MD --> QUEUE
    QUEUE --> EXCH_ORDERS
```

**Dual-State Communication Flow**

This design accurately models the reality that:

1. **You don't see the real order book**: The local depth reflects what you observe via market data feeds, which may be delayed or aggregated.
2. **Your orders aren't instant**: Orders travel through the `OrderBus` with realistic latency before reaching the exchange.
3. **Fill simulation happens at the exchange**: The exchange processor uses queue models and market depth to determine if and when your orders fill.
4. **Responses are delayed**: Order acknowledgments and fills travel back with latency.

The `LocalProcessor` trait ([hftbacktest/src/backtest/proc/mod.rs:25-101]()) defines the interface for the trader-side state, while the `Processor` trait ([hftbacktest/src/backtest/proc/mod.rs:129-156]()) provides the core logic for both local and exchange sides.

Sources: [hftbacktest/src/backtest/proc/mod.rs:24-156](), [hftbacktest/src/backtest/order.rs]() (OrderBus implementation)

## Processors: Event Handlers

The `Processor` trait defines the interface for components that process events and advance simulation state:

```mermaid
graph TD
    subgraph "Processor Trait"
        SEEN["event_seen_timestamp()<br/>When this processor sees event"]
        PROCESS["process(event)<br/>Update state for event"]
        RECV["process_recv_order()<br/>Handle incoming orders"]
        EARLIEST_RECV["earliest_recv_order_timestamp()<br/>Next order receipt time"]
        EARLIEST_SEND["earliest_send_order_timestamp()<br/>Next order send time"]
    end
    
    subgraph "LocalProcessor Trait"
        SUBMIT["submit_order()"]
        CANCEL["cancel()"]
        MODIFY["modify()"]
        POSITION["position()"]
        DEPTH["depth()"]
        ORDERS["orders()"]
    end
    
    subgraph "Implementations"
        LOCAL["Local<br/>Trader-side processor"]
        EXCH_NPF["NoPartialFillExchange<br/>Exchange processor"]
        EXCH_PF["PartialFillExchange<br/>Exchange processor"]
        L3_LOCAL["L3Local<br/>L3 trader-side"]
        L3_EXCH["L3NoPartialFillExchange<br/>L3 exchange"]
    end
    
    PROCESSOR["Processor<br/>(hftbacktest/src/backtest/proc/mod.rs)"] --> SEEN
    PROCESSOR --> PROCESS
    PROCESSOR --> RECV
    PROCESSOR --> EARLIEST_RECV
    PROCESSOR --> EARLIEST_SEND
    
    LOCAL_PROCESSOR["LocalProcessor<br/>(hftbacktest/src/backtest/proc/mod.rs)"] --> SUBMIT
    LOCAL_PROCESSOR --> CANCEL
    LOCAL_PROCESSOR --> MODIFY
    LOCAL_PROCESSOR --> POSITION
    LOCAL_PROCESSOR --> DEPTH
    LOCAL_PROCESSOR --> ORDERS
    
    LOCAL -.implements.-> LOCAL_PROCESSOR
    EXCH_NPF -.implements.-> PROCESSOR
    EXCH_PF -.implements.-> PROCESSOR
    L3_LOCAL -.implements.-> LOCAL_PROCESSOR
    L3_EXCH -.implements.-> PROCESSOR
```

**Processor Trait Hierarchy**

The `Processor` trait ([hftbacktest/src/backtest/proc/mod.rs:129-156]()) defines:

- `event_seen_timestamp()`: Returns the timestamp when this processor "sees" an event (local timestamp for local processor, exchange timestamp for exchange processor).
- `process()`: Processes a single event and updates internal state.
- `process_recv_order()`: Processes orders arriving via the OrderBus.
- Timing methods to schedule future order events.

The `LocalProcessor` trait ([hftbacktest/src/backtest/proc/mod.rs:25-101]()) extends `Processor` with trader-facing operations like submitting, canceling, and modifying orders.

Sources: [hftbacktest/src/backtest/proc/mod.rs:24-156]()

## Event Types and Processing

Events in HftBacktest are represented by the `Event` struct, which contains timing information, price/quantity data, and event type flags. Event types are defined using bit flags that can be combined.

| Event Type | Constant | Description |
|------------|----------|-------------|
| Depth Update | `DEPTH_EVENT` | Order book price/quantity change ([hftbacktest/src/types.rs:158]()) |
| Trade | `TRADE_EVENT` | Market transaction occurred ([hftbacktest/src/types.rs:161]()) |
| Order Add | `ADD_ORDER_EVENT` | New order added to book (L3) ([hftbacktest/src/types.rs:173]()) |
| Order Cancel | `CANCEL_ORDER_EVENT` | Order removed from book (L3) ([hftbacktest/src/types.rs:176]()) |
| Order Fill | `FILL_EVENT` | Order execution event (L3) ([hftbacktest/src/types.rs:182]()) |

```mermaid
graph LR
    subgraph "Event Structure"
        EV["Event.ev<br/>Event flags"]
        EXCH_TS["Event.exch_ts<br/>Exchange timestamp"]
        LOCAL_TS["Event.local_ts<br/>Local timestamp"]
        PX["Event.px<br/>Price"]
        QTY["Event.qty<br/>Quantity"]
    end
    
    subgraph "Event Flags"
        BUY["BUY_EVENT<br/>Bid side/Buy trade"]
        SELL["SELL_EVENT<br/>Ask side/Sell trade"]
        LOCAL["LOCAL_EVENT<br/>Local processing"]
        EXCH["EXCH_EVENT<br/>Exchange processing"]
    end
    
    EV --> BUY
    EV --> SELL
    EV --> LOCAL
    EV --> EXCH
```

**Event Structure and Flags**

The `Event.is()` method allows checking if an event matches specific criteria by testing the appropriate bit flags ([hftbacktest/src/types.rs:312-350]()).

Sources: [hftbacktest/src/types.rs:148-262](), [hftbacktest/src/types.rs:312-350]()

## Order Management

Orders flow through a well-defined lifecycle. The `Order` struct tracks all relevant information including status, timestamps, and execution details ([hftbacktest/src/types.rs:488-644]()).

```mermaid
stateDiagram-v2
    [*] --> None: "Order created"
    None --> New: "submit_order()"
    New --> PartiallyFilled: "Partial execution"
    New --> Filled: "Full execution"
    New --> Canceled: "cancel()"
    PartiallyFilled --> Filled: "Remaining qty filled"
    PartiallyFilled --> Canceled: "cancel()"
    Filled --> [*]
    Canceled --> [*]
    New --> Rejected: "Exchange rejection"
    Rejected --> [*]
```

**Order State Transitions**

The `Order` struct ([hftbacktest/src/types.rs:488-644]()) contains:
- **Quantities**: `qty`, `leaves_qty`, `exec_qty` track total, remaining, and executed amounts.
- **Pricing**: `price_tick`, `exec_price_tick` store prices in tick units.
- **Timing**: `local_timestamp`, `exch_timestamp` track request and processing times.
- **Status**: `status` tracks the current lifecycle state.

Sources: [hftbacktest/src/types.rs:488-644]()

## Timestamps: Local vs Exchange

HftBacktest uses dual timestamps to accurately model latency and timing:

- **exch_ts**: Timestamp when the event occurred at the exchange ([hftbacktest/src/types.rs:250]()).
- **local_ts**: Timestamp when the event arrived locally ([hftbacktest/src/types.rs:252]()).

For `Order` ([hftbacktest/src/types.rs:488-644]()):
- `local_timestamp`: When the order request was submitted locally.
- `exch_timestamp`: When the exchange processed the order (local_timestamp + order latency).

This dual-timestamp model enables:
- Accurate feed latency simulation.
- Realistic order execution delays.
- Analysis of latency impact on strategy performance.

Sources: [hftbacktest/src/types.rs:248-255](), [hftbacktest/src/types.rs:488-644]()

## Backtesting Loop

The main backtesting loop processes events chronologically while allowing the trading strategy to react:

```mermaid
sequenceDiagram
    participant Strategy as "Bot Strategy"
    participant Engine as "Backtest Engine" 
    participant Market as "Market Simulation"
    
    Strategy->>Engine: elapse(duration)
    loop Until duration elapsed
        Engine->>Market: Process next event (EventSet.next)
        Market->>Engine: Update market state
        alt Market event affects strategy
            Engine->>Strategy: Return ElapseResult::MarketFeed
            Strategy->>Engine: submit_order() / cancel()
        end
        Engine->>Market: Process order events (process_recv_order)
        Market->>Engine: Update order status
        alt Order response needed
            Engine->>Strategy: Return ElapseResult::OrderResponse
        end
    end
    Engine->>Strategy: Return ElapseResult::Ok
```

**Backtesting Event Loop Sequence**

The `ElapseResult` enum indicates what caused the elapse method to return:
- `Ok`: Duration completed successfully.
- `EndOfData`: No more market data available.
- `MarketFeed`: New market data requires strategy attention.
- `OrderResponse`: Order status update received.

Sources: [hftbacktest/src/types.rs:976-982](), [hftbacktest/src/backtest/mod.rs:714-863]() (goto loop logic)

---

# Page: Asset Configuration

# Asset Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hftbacktest/src/backtest/assettype.rs](hftbacktest/src/backtest/assettype.rs)
- [py-hftbacktest/hftbacktest/__init__.py](py-hftbacktest/hftbacktest/__init__.py)
- [py-hftbacktest/pyproject.toml](py-hftbacktest/pyproject.toml)
- [py-hftbacktest/src/backtest.rs](py-hftbacktest/src/backtest.rs)
- [py-hftbacktest/src/lib.rs](py-hftbacktest/src/lib.rs)
- [py-hftbacktest/src/live.rs](py-hftbacktest/src/live.rs)

</details>



This document covers the configuration of `BacktestAsset` instances, which define the trading environment characteristics for each asset in a backtest. Asset configuration encompasses market data sources, latency models, queue position models, exchange behavior, fee structures, and performance parameters. For information about data format requirements, see [Data Preparation](#2.10). For details about the backtesting engine itself, see [Core Concepts](#2.1).

## Configuration Architecture

The asset configuration system bridges Python's user-friendly interface with Rust's high-performance simulation models. Each `BacktestAsset` instance aggregates multiple configuration components that are later compiled into specialized simulation processors. The Python `BacktestAsset` class wraps a Rust `BacktestAsset` struct which stores configuration as enums.

```mermaid
graph TD
    subgraph "Python Configuration Layer [py-hftbacktest/hftbacktest/__init__.py]"
        BA["BacktestAsset"]
        DATA["data()"]
        AT["linear_asset() / inverse_asset()"]
        LM["constant_order_latency() / intp_order_latency()"]
        QM["*_queue_model()"]
        EM["*_fill_exchange()"]
        FM["*_fee_model()"]
    end
    
    subgraph "Rust Configuration Enums [py-hftbacktest/src/lib.rs]"
        ATE["AssetType (Linear/Inverse)"]
        LME["LatencyModel (Constant/Intp)"] 
        QME["QueueModel (RiskAdverse/Prob/L3)"]
        EKE["ExchangeKind (Partial/NoPartial)"]
        FME["FeeModel (Value/Qty/Flat)"]
    end
    
    subgraph "Build Process [hftbacktest-derive]"
        MACRO["build_asset! macro"]
        ASSET["Asset struct"]
    end
    
    BA --> DATA
    BA --> AT
    BA --> LM
    BA --> QM
    BA --> EM
    BABA --> FM
    
    AT --> ATE
    LM --> LME
    QM --> QME
    EM --> EKE
    FM --> FME
    
    ATE --> MACRO
    LME --> MACRO
    QME --> MACRO
    EKE --> MACRO
    FME --> MACRO
    
    MACRO --> ASSET
```

Sources: [py-hftbacktest/src/lib.rs:108-124](), [py-hftbacktest/hftbacktest/__init__.py:118-187]()

## Asset Types

HftBacktest supports two fundamental asset types that determine position value calculations and P&L computation through the `AssetType` trait.

### Linear Assets
Linear assets have position values that scale linearly with price changes. Most spot markets and many futures contracts follow linear pricing.
*   **Amount Calculation**: `contract_size * exec_price * qty` [hftbacktest/src/backtest/assettype.rs:24-26]()
*   **Equity Calculation**: `balance + contract_size * position * price - fee` [hftbacktest/src/backtest/assettype.rs:28-30]()

```python
asset = BacktestAsset().linear_asset(contract_size=1.0)
```

### Inverse Assets
Inverse assets have position values that scale inversely with price changes, common in crypto "Coin-M" perpetual contracts.
*   **Amount Calculation**: `contract_size * qty / exec_price` [hftbacktest/src/backtest/assettype.rs:47-49]()
*   **Equity Calculation**: `-balance - contract_size * position / price - fee` [hftbacktest/src/backtest/assettype.rs:51-53]()

```python
asset = BacktestAsset().inverse_asset(contract_size=1.0)
```

Sources: [py-hftbacktest/src/lib.rs:213-229](), [hftbacktest/src/backtest/assettype.rs:1-54]()

## Data Configuration

Assets require market data feeds (events) to drive the simulation. Data can be provided via file paths or directly as NumPy arrays.

### Setting Feed Data
The `data()` method in Python handles various input types and routes them to `add_file` or `_add_data_ndarray` in the Rust backend.

```python
# File-based data
asset = BacktestAsset().data(['path/to/data1.npz', 'path/to/data2.npz'])

# Array-based data
asset = BacktestAsset().data(numpy_array)
```

### Initial Snapshots
Market depth snapshots can be loaded to initialize the order book state before processing the incremental feed.

```python
asset = BacktestAsset().initial_snapshot('snapshot.npz')
```

Sources: [py-hftbacktest/hftbacktest/__init__.py:123-146](), [py-hftbacktest/hftbacktest/__init__.py:173-187](), [py-hftbacktest/src/lib.rs:201-211]()

## Latency Models

Latency models simulate the time delays between order submission (local) and exchange processing (exch).

| Model | Method | Description |
| :--- | :--- | :--- |
| **Constant** | `constant_order_latency` | Fixed nanosecond delays for entry and response. |
| **Interpolated** | `intp_order_latency` | Uses historical latency data (e.g., from `OrderLatencyRow`) to interpolate delays based on current time. |

```python
# Constant latency
asset = BacktestAsset().constant_order_latency(entry_latency=1000000, resp_latency=2000000)

# Interpolated latency with offset
asset = BacktestAsset().intp_order_latency(data='latency.npz', latency_offset=500000)
```

Sources: [py-hftbacktest/src/lib.rs:72-81](), [py-hftbacktest/src/lib.rs:263-323](), [py-hftbacktest/hftbacktest/__init__.py:147-171]()

## Queue Models

Queue models determine order fill probability based on the simulated queue position.

*   **Risk-Averse**: Fills only when the price level is completely traded through.
*   **Probability-Based**: Uses functions (LogProb, PowerProb) to estimate fill probability based on trade volume at the price level.
*   **L3 FIFO**: Exact FIFO matching for Level-3 (Market-By-Order) data.

```python
asset = BacktestAsset().power_prob_queue_model2(n=2.0)
asset = BacktestAsset().l3_fifo_queue_model()
```

Sources: [py-hftbacktest/src/lib.rs:84-92](), [py-hftbacktest/src/lib.rs:325-403]()

## Exchange Models

Exchange models define how the simulated exchange processes orders.

*   **No Partial Fill**: Orders are either fully filled or remain in the book.
*   **Partial Fill**: Orders can be filled in multiple increments.

```python
asset = BacktestAsset().no_partial_fill_exchange()
asset = BacktestAsset().partial_fill_exchange()
```

Sources: [py-hftbacktest/src/lib.rs:95-98](), [py-hftbacktest/src/lib.rs:434-446]()

## Fee Models

Fees are configured using `CommonFees` which contains `maker_fee` and `taker_fee`.

| Model | Description |
| :--- | :--- |
| `trading_value_fee_model` | Fees based on the total notional value traded. |
| `trading_qty_fee_model` | Fees based on the number of contracts/shares. |
| `flat_per_trade_fee_model` | A fixed cost per execution regardless of size. |

```python
asset = BacktestAsset().trading_value_fee_model(maker_fee=-0.0001, taker_fee=0.0002)
```

Sources: [py-hftbacktest/src/lib.rs:101-105](), [py-hftbacktest/src/lib.rs:455-492]()

## Market Depth and ROI Bounds

For performance optimization, `ROIVectorMarketDepth` requires explicit price bounds.

```python
asset = (BacktestAsset()
    .tick_size(0.01)
    .lot_size(1.0)
    .roi_lb(50000.0) # Lower bound
    .roi_ub(60000.0) # Upper bound
)
```

Sources: [py-hftbacktest/src/lib.rs:181-199](), [py-hftbacktest/src/lib.rs:405-420]()

## Configuration Entity Mapping

The following diagram maps Python configuration calls to the underlying Rust structs and traits used during backtest execution.

```mermaid
graph LR
    subgraph "Python Entity [hftbacktest/__init__.py]"
        PY_ASSET["BacktestAsset"]
    end

    subgraph "Rust Backend Entity [src/lib.rs]"
        RS_ASSET["BacktestAsset struct"]
        RS_LATE["LatencyModel enum"]
        RS_QUEUE["QueueModel enum"]
        RS_FEES["FeeModel enum"]
    end

    subgraph "Simulation Core [hftbacktest Crate]"
        CORE_PROC["Processor trait"]
        CORE_LATE["IntpOrderLatency / ConstantLatency"]
        CORE_QUEUE["ProbQueueModel / RiskAdverseQueueModel"]
        CORE_ATYPE["LinearAsset / InverseAsset"]
    end

    PY_ASSET -- "FFI/PyO3" --> RS_ASSET
    RS_ASSET -- "contains" --> RS_LATE
    RS_ASSET -- "contains" --> RS_QUEUE
    RS_ASSET -- "contains" --> RS_FEES
    
    RS_LATE -- "maps to" --> CORE_LATE
    RS_QUEUE -- "maps to" --> CORE_QUEUE
    RS_ASSET -- "AssetType enum" --> CORE_ATYPE
```

Sources: [py-hftbacktest/src/lib.rs:108-124](), [py-hftbacktest/src/lib.rs:66-106](), [hftbacktest/src/backtest/assettype.rs:1-54]()

---

# Page: Market Depth Models

# Market Depth Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hftbacktest/src/depth/btreemarketdepth.rs](hftbacktest/src/depth/btreemarketdepth.rs)
- [hftbacktest/src/depth/fuse.rs](hftbacktest/src/depth/fuse.rs)
- [hftbacktest/src/depth/hashmapmarketdepth.rs](hftbacktest/src/depth/hashmapmarketdepth.rs)
- [hftbacktest/src/depth/mod.rs](hftbacktest/src/depth/mod.rs)
- [hftbacktest/src/depth/roivectormarketdepth.rs](hftbacktest/src/depth/roivectormarketdepth.rs)
- [py-hftbacktest/hftbacktest/binding.py](py-hftbacktest/hftbacktest/binding.py)
- [py-hftbacktest/src/depth.rs](py-hftbacktest/src/depth.rs)
- [py-hftbacktest/src/fuse.rs](py-hftbacktest/src/fuse.rs)

</details>



This page describes the market depth implementations used in HftBacktest to maintain order book state during backtesting. Market depth models track the current state of bid and ask orders at various price levels, enabling strategies to query best bid/ask prices, quantities at specific price levels, and full depth information.

For information about how market depth is updated from data feeds, see [Data Preparation](#2.10). For details on how queue models use market depth to simulate order fills, see [Queue Models](#2.4).

## Overview

HftBacktest provides four distinct market depth implementations, each optimized for different use cases. All implementations share a common trait interface but differ in their internal data structures and performance characteristics.

### Trait Hierarchy

```mermaid
graph TB
    subgraph "Core_Traits"
        MD["MarketDepth trait<br/>hftbacktest/src/depth/mod.rs:27-61"]
        L2["L2MarketDepth trait<br/>hftbacktest/src/depth/mod.rs:64-94"]
        L3["L3MarketDepth trait<br/>hftbacktest/src/depth/mod.rs:117-162"]
        AS["ApplySnapshot trait<br/>hftbacktest/src/depth/mod.rs:98-104"]
    end
    
    subgraph "Implementations"
        HMD["HashMapMarketDepth<br/>hftbacktest/src/depth/hashmapmarketdepth.rs:21"]
        ROIVMD["ROIVectorMarketDepth<br/>hftbacktest/src/depth/roivectormarketdepth.rs:15"]
        BTMD["BTreeMarketDepth<br/>hftbacktest/src/depth/btreemarketdepth.rs:24"]
        FHMD["FusedHashMapMarketDepth<br/>hftbacktest/src/depth/fuse.rs:23"]
    end
    
    MD --> L2
    MD --> L3
    
    L2 -.implements.-> HMD
    L3 -.implements.-> HMD
    AS -.implements.-> HMD
    
    L2 -.implements.-> ROIVMD
    L3 -.implements.-> ROIVMD
    AS -.implements.-> ROIVMD
    
    L2 -.implements.-> BTMD
    L3 -.implements.-> BTMD
    AS -.implements.-> BTMD
    
    MD -.implements.-> FHMD
    AS -.implements.-> FHMD
```

**Sources:** [hftbacktest/src/depth/mod.rs:27-162](), [hftbacktest/src/depth/hashmapmarketdepth.rs:21-83](), [hftbacktest/src/depth/roivectormarketdepth.rs:15-136](), [hftbacktest/src/depth/btreemarketdepth.rs:24-62](), [hftbacktest/src/depth/fuse.rs:23-57]()

### Common Interface: MarketDepth Trait

All implementations provide the `MarketDepth` trait with these core methods:

| Method | Return Type | Description |
|--------|-------------|-------------|
| `best_bid()` | `f64` | Best bid price, `NaN` if none |
| `best_ask()` | `f64` | Best ask price, `NaN` if none |
| `best_bid_tick()` | `i64` | Best bid in ticks, `INVALID_MIN` if none |
| `best_ask_tick()` | `i64` | Best ask in ticks, `INVALID_MAX` if none |
| `best_bid_qty()` | `f64` | Quantity at best bid |
| `best_ask_qty()` | `f64` | Quantity at best ask |
| `tick_size()` | `f64` | Price tick size |
| `lot_size()` | `f64` | Quantity lot size |
| `bid_qty_at_tick(i64)` | `f64` | Quantity at specific bid tick |
| `ask_qty_at_tick(i64)` | `f64` | Quantity at specific ask tick |

**Sources:** [hftbacktest/src/depth/mod.rs:27-61]()

### Level 2 vs Level 3

The `L2MarketDepth` trait supports aggregated depth updates (price and quantity) [hftbacktest/src/depth/mod.rs:64-94](), while `L3MarketDepth` supports order-by-order tracking with individual order IDs [hftbacktest/src/depth/mod.rs:117-162](). L3 provides more granular simulation for Market-By-Order data feeds.

**Sources:** [hftbacktest/src/depth/mod.rs:64-162]()

## HashMapMarketDepth

`HashMapMarketDepth` is the most robust and versatile implementation. It uses `HashMap<i64, f64>` to store bid and ask depth, where keys are price ticks and values are quantities [hftbacktest/src/depth/hashmapmarketdepth.rs:21-32]().

### Internal Structure

```mermaid
graph LR
    subgraph "HashMapMarketDepth_struct"
        TS["tick_size: f64"]
        LS["lot_size: f64"]
        TS_TIME["timestamp: i64"]
        BD["bid_depth: HashMap&lt;i64, f64&gt;"]
        AD["ask_depth: HashMap&lt;i64, f64&gt;"]
        BBT["best_bid_tick: i64"]
        BAT["best_ask_tick: i64"]
        LBT["low_bid_tick: i64"]
        HAT["high_ask_tick: i64"]
        ORDERS["orders: HashMap&lt;OrderId, L3Order&gt;"]
    end
    
    subgraph "Helper_Functions"
        DB["depth_below()<br/>hftbacktest/src/depth/hashmapmarketdepth.rs:35"]
        DA["depth_above()<br/>hftbacktest/src/depth/hashmapmarketdepth.rs:45"]
    end
    
    BD --> DB
    AD --> DA
```

**Sources:** [hftbacktest/src/depth/hashmapmarketdepth.rs:21-52]()

### Key Characteristics

**Robustness:** When the best bid or ask is deleted, `HashMapMarketDepth` scans for the next best price using helper functions `depth_below()` and `depth_above()`. This scanning approach handles missing depth feeds naturally, as the best bid/ask will refresh when new depth updates arrive [hftbacktest/src/depth/hashmapmarketdepth.rs:10-20]().

```rust
// Example: depth_below scans from start to end to find next best bid
fn depth_below(depth: &HashMap<i64, f64>, start: i64, end: i64) -> i64 {
    for t in (end..start).rev() {
        if *depth.get(&t).unwrap_or(&0f64) > 0f64 {
            return t;
        }
    }
    INVALID_MIN
}
```
[hftbacktest/src/depth/hashmapmarketdepth.rs:35-42]()

**Trade-offs:**
- **Advantage:** Robust to missing feeds; natural refresh mechanism [hftbacktest/src/depth/hashmapmarketdepth.rs:18-20]().
- **Advantage:** No pre-allocation required; memory scales with active prices.
- **Disadvantage:** O(n) scan when best bid/ask is deleted, where n is price range [hftbacktest/src/depth/hashmapmarketdepth.rs:35-52]().
- **Disadvantage:** HashMap lookups have slight overhead vs direct array access.

**L3 Support:** The `orders` field tracks individual order IDs for Level 3 order book reconstruction [hftbacktest/src/depth/hashmapmarketdepth.rs:31](). When orders are added, modified, or deleted, both the `orders` HashMap and the aggregated `bid_depth`/`ask_depth` are updated.

**Sources:** [hftbacktest/src/depth/hashmapmarketdepth.rs:10-83]()

## ROIVectorMarketDepth

`ROIVectorMarketDepth` optimizes for strategies that focus on a specific price range (Range of Interest, or ROI) around the mid-price. It uses contiguous vectors for O(1) access within the ROI [hftbacktest/src/depth/roivectormarketdepth.rs:10-14]().

### Internal Structure

```mermaid
graph TB
    subgraph "ROIVectorMarketDepth_struct"
        TS["tick_size: f64"]
        LS["lot_size: f64"]
        TIME["timestamp: i64"]
        BD["bid_depth: Vec&lt;f64&gt;"]
        AD["ask_depth: Vec&lt;f64&gt;"]
        BBT["best_bid_tick: i64"]
        BAT["best_ask_tick: i64"]
        ROI_LB["roi_lb: i64"]
        ROI_UB["roi_ub: i64"]
        ORDERS["orders: HashMap&lt;OrderId, L3Order&gt;"]
    end
    
    subgraph "Index_Calculation"
        FORMULA["index = price_tick - roi_lb<br/>hftbacktest/src/depth/roivectormarketdepth.rs:93"]
    end
    
    BD --> FORMULA
    AD --> FORMULA
    ROI_LB --> FORMULA
    ROI_UB --> FORMULA
```

**Sources:** [hftbacktest/src/depth/roivectormarketdepth.rs:15-28](), [hftbacktest/src/depth/roivectormarketdepth.rs:93-101]()

### Key Characteristics

**Performance:** Within the ROI, access is O(1) using unsafe direct indexing: `*depth.get_unchecked(t)` [hftbacktest/src/depth/roivectormarketdepth.rs:35](). This provides significant performance advantages for strategies that frequently query depth near the mid-price.

**Range of Interest:** The ROI is defined by `roi_lb` and `roi_ub` (lower and upper bounds in ticks) [hftbacktest/src/depth/roivectormarketdepth.rs:25-26](). Array index calculation is straightforward:
- Index from tick: `(price_tick - roi_lb) as usize` [hftbacktest/src/depth/roivectormarketdepth.rs:93]()
- Tick from index: `index as i64 + roi_lb` [hftbacktest/src/depth/roivectormarketdepth.rs:36]()

**Boundary Handling:** Prices outside the ROI are ignored. Updates to prices outside the range return immediately without error, but do not affect the depth state [hftbacktest/src/depth/roivectormarketdepth.rs:89-92]().

**Trade-offs:**
- **Advantage:** O(1) access within ROI using unsafe direct indexing.
- **Advantage:** Cache-friendly contiguous memory layout.
- **Disadvantage:** Fixed memory allocation based on ROI range [hftbacktest/src/depth/roivectormarketdepth.rs:59-73]().
- **Disadvantage:** Prices outside ROI are not tracked.
- **Disadvantage:** ROI must be configured at construction time [hftbacktest/src/depth/roivectormarketdepth.rs:56-82]().

**Sources:** [hftbacktest/src/depth/roivectormarketdepth.rs:10-136]()

### Direct Depth Array Access

`ROIVectorMarketDepth` exposes the raw depth arrays via `bid_depth()` and `ask_depth()` methods [hftbacktest/src/depth/roivectormarketdepth.rs:111-121](). This enables vectorized computations in Python via Numba views [py-hftbacktest/hftbacktest/binding.py:228-243]().

**Sources:** [hftbacktest/src/depth/roivectormarketdepth.rs:106-121](), [py-hftbacktest/hftbacktest/binding.py:228-243]()

## BTreeMarketDepth

`BTreeMarketDepth` uses `BTreeMap<i64, f64>` to maintain sorted depth. The BTree structure provides O(log n) access and automatically maintains price ordering [hftbacktest/src/depth/btreemarketdepth.rs:18-22]().

### Internal Structure

```mermaid
graph LR
    subgraph "BTreeMarketDepth_struct"
        TS["tick_size: f64"]
        LS["lot_size: f64"]
        TIME["timestamp: i64"]
        BD["bid_depth: BTreeMap&lt;i64, f64&gt;"]
        AD["ask_depth: BTreeMap&lt;i64, f64&gt;"]
        BBT["best_bid_tick: i64"]
        BAT["best_ask_tick: i64"]
    end
    
    subgraph "BTree_Operations"
        LAST["bid_depth.keys().last()<br/>hftbacktest/src/depth/btreemarketdepth.rs:72"]
        FIRST["ask_depth.keys().next()<br/>hftbacktest/src/depth/btreemarketdepth.rs:98"]
    end
    
    BD --> LAST
    AD --> FIRST
```

**Sources:** [hftbacktest/src/depth/btreemarketdepth.rs:24-33](), [hftbacktest/src/depth/btreemarketdepth.rs:72-80](), [hftbacktest/src/depth/btreemarketdepth.rs:98-106]()

### Key Characteristics

**Sorted Order:** The BTree maintains price levels in sorted order. Best bid is always `bid_depth.keys().last()` [hftbacktest/src/depth/btreemarketdepth.rs:72]() and best ask is `ask_depth.keys().next()` [hftbacktest/src/depth/btreemarketdepth.rs:98]().

**Data Integrity Requirement:** Missing depth feeds can cause issues. If the best bid/ask is deleted but the feed is missing, it may remain in the BTree, making it less suitable for noisy L2 feeds [hftbacktest/src/depth/btreemarketdepth.rs:20-22]().

**Sources:** [hftbacktest/src/depth/btreemarketdepth.rs:18-106]()

## FusedHashMapMarketDepth

`FusedHashMapMarketDepth` is specialized for combining multiple data streams (e.g., L1 BBO + L2 depth) with different update frequencies. It uses timestamp tracking to handle out-of-order events [hftbacktest/src/depth/fuse.rs:23-35]().

### Internal Structure with Timestamps

```mermaid
graph TB
    subgraph "FusedHashMapMarketDepth_struct"
        TS["tick_size: f64"]
        LS["lot_size: f64"]
        TIME["timestamp: i64"]
        BD["bid_depth: HashMap&lt;i64, QtyTimestamp&gt;"]
        AD["ask_depth: HashMap&lt;i64, QtyTimestamp&gt;"]
        BBT["best_bid_tick: i64"]
        BAT["best_ask_tick: i64"]
        BBT_TS["best_bid_timestamp: i64"]
        BAT_TS["best_ask_timestamp: i64"]
    end
    
    subgraph "QtyTimestamp_struct"
        QTY["qty: f64<br/>hftbacktest/src/depth/fuse.rs:13"]
        TS_FIELD["ts: i64<br/>hftbacktest/src/depth/fuse.rs:14"]
    end
    
    BD --> QTY
    BD --> TS_FIELD
    AD --> QTY
    AD --> TS_FIELD
```

**Sources:** [hftbacktest/src/depth/fuse.rs:12-35]()

### Timestamp-Based Staleness Prevention

Each price level stores both quantity and the exchange timestamp of the last update [hftbacktest/src/depth/fuse.rs:12-15](). Updates are applied only if `ev.exch_ts >= existing_ts` [hftbacktest/src/depth/fuse.rs:98](). Older events are dropped.

```rust
// From update_bid_depth
if (price_tick >= self.best_bid_tick && ev.exch_ts < self.best_bid_timestamp)
    || (price_tick >= self.best_ask_tick && ev.exch_ts < self.best_ask_timestamp)
{
    return result; // Outdated event affecting BBO
}
```
[hftbacktest/src/depth/fuse.rs:81-93]()

### Crossing Logic

When a bid price crosses or meets the ask price, `FusedHashMapMarketDepth` automatically generates deletion events for the crossed levels to maintain a valid book [hftbacktest/src/depth/fuse.rs:154-179]().

**Sources:** [hftbacktest/src/depth/fuse.rs:144-189](), [hftbacktest/src/depth/fuse.rs:260-304]()

## Selection Guide

| Feature | HashMap | ROIVector | BTree | FusedHashMap |
|---------|---------|-----------|-------|--------------|
| **Best Price Lookup** | O(n) scan | O(n) scan | O(log n) tree | O(n) scan |
| **Price Level Access** | O(1) hash | O(1) array | O(log n) tree | O(1) hash |
| **Memory Usage** | Dynamic | Fixed by ROI | Dynamic | Dynamic + TS |
| **Missing Feeds** | Robust | Robust | Problematic | Robust |
| **L3 Support** | Yes | Yes | Yes | No |
| **Out-of-Order Events** | No | No | No | Yes |

**Sources:** [hftbacktest/src/depth/hashmapmarketdepth.rs:10-20](), [hftbacktest/src/depth/roivectormarketdepth.rs:10-14](), [hftbacktest/src/depth/btreemarketdepth.rs:18-22](), [hftbacktest/src/depth/fuse.rs:23-35]()

## Python API Access

The market depth implementations are exposed to Python via Numba-jitted classes that wrap Rust pointers [py-hftbacktest/hftbacktest/binding.py:85-382]().

### HashMapMarketDepth Interface

```python
# py-hftbacktest/hftbacktest/binding.py:85-186
@njit
def strategy(hbt):
    depth = hbt.depth(0)
    best_bid = depth.best_bid
    best_ask = depth.best_ask
    qty = depth.bid_qty_at_tick(price_tick)
    
    # Snapshot must be freed manually
    snapshot = depth.snapshot()
    depth.snapshot_free(snapshot)
```

### ROIVectorMarketDepth Interface

```python
# py-hftbacktest/hftbacktest/binding.py:245-382
@njit
def strategy(hbt):
    depth = hbt.depth(0)
    # Direct array access
    bids = depth.bid_depth # numpy array
    asks = depth.ask_depth # numpy array
    lb = depth.roi_lb_tick
```

**Sources:** [py-hftbacktest/hftbacktest/binding.py:85-382](), [py-hftbacktest/src/depth.rs:14-195]()

---

# Page: Queue Models

# Queue Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Level-3 Backtesting.ipynb](examples/Level-3 Backtesting.ipynb)
- [examples/Probability Queue Models.ipynb](examples/Probability Queue Models.ipynb)
- [examples/Queue-Based Market Making in Large Tick Size Assets.ipynb](examples/Queue-Based Market Making in Large Tick Size Assets.ipynb)
- [hftbacktest/src/backtest/models/queue.rs](hftbacktest/src/backtest/models/queue.rs)
- [py-hftbacktest/src/backtest.rs](py-hftbacktest/src/backtest.rs)
- [py-hftbacktest/src/lib.rs](py-hftbacktest/src/lib.rs)
- [py-hftbacktest/src/live.rs](py-hftbacktest/src/live.rs)

</details>



Queue models simulate the position of limit orders within the order book queue at a given price level. They determine when maker orders are filled based on market activity, accounting for the fact that orders are typically executed in price-time priority (or other matching algorithms). Accurate queue position modeling is essential for realistic fill simulation in high-frequency trading backtests, as it directly affects profitability estimates.

For information about market depth data structures, see [Market Depth Models](2.3). For details on how exchange processors use queue models to execute orders, see [Exchange Models](2.5).

## Overview and Purpose

When a limit order rests in the order book, it does not execute immediately. Instead, it enters a queue at its price level, behind other orders at the same price. The order only fills when:
1. The market trades through the price level entirely (crossing), or
2. A trade occurs at the exact price level and the order is at or near the front of the queue

Queue models estimate this position and determine fill probability based on observable market data. HftBacktest provides two categories of queue models:

- **L2 Queue Models** - Use Level 2 aggregated depth data (price levels with total quantities).
- **L3 Queue Models** - Use Level 3 Market-By-Order data (individual order tracking).

Title: Queue Model Hierarchy and Relationships
```mermaid
graph TB
    subgraph "Queue Model Categories"
        QM["QueueModel Trait"]
        L3QM["L3QueueModel Trait"]
    end
    
    subgraph "L2 Implementations"
        RA["RiskAdverseQueueModel"]
        PQM["ProbQueueModel"]
    end
    
    subgraph "Probability Functions"
        PPF["PowerProbQueueFunc"]
        LPF["LogProbQueueFunc"]
        LPF2["LogProbQueueFunc2"]
        PPF2["PowerProbQueueFunc2"]
        PPF3["PowerProbQueueFunc3"]
    end
    
    subgraph "L3 Implementations"
        L3FIFO["L3FIFOQueueModel"]
    end
    
    subgraph "Exchange Processors"
        PFE["PartialFillExchange"]
        NPFE["NoPartialFillExchange"]
        L3NPFE["L3NoPartialFillExchange"]
    end
    
    QM --> RA
    QM --> PQM
    PQM --> PPF
    PQM --> LPF
    PQM --> LPF2
    PQM --> PPF2
    PQM --> PPF3
    
    L3QM --> L3FIFO
    
    RA --> PFE
    RA --> NPFE
    PQM --> PFE
    PQM --> NPFE
    
    L3FIFO --> L3NPFE
```

Sources: [hftbacktest/src/backtest/models/queue.rs:24-1120](), [py-hftbacktest/src/lib.rs:84-92]()

## QueueModel Trait (L2)

The `QueueModel` trait defines the interface for L2 queue position estimation. It operates on aggregated market depth data where only total quantities at each price level are visible.

Title: QueueModel Trait Interaction
```mermaid
graph LR
    subgraph "QueueModel Trait Methods"
        NO["new_order()"]
        TR["trade()"]
        DP["depth()"]
        IF["is_filled()"]
    end
    
    subgraph "Order State"
        ORD["Order struct"]
        Q["order.q: Box<dyn AnyClone>"]
    end
    
    subgraph "Market Data"
        MD["MarketDepth"]
        TRADES["Trade Events"]
        DEPTHCHG["Depth Updates"]
    end
    
    MD --> NO
    NO --> Q
    
    TRADES --> TR
    TR --> Q
    
    DEPTHCHG --> DP
    DP --> Q
    
    Q --> IF
    MD --> IF
    IF --> FILLED{"Filled?"}
    
    ORD --> Q
```

The trait defines four key methods:

| Method | Parameters | Purpose |
|--------|-----------|---------|
| `new_order()` | `order: &mut Order, depth: &MD` | Called when the exchange accepts a new order. Initializes queue position based on current market depth. |
| `trade()` | `order: &mut Order, qty: f64, depth: &MD` | Called when a trade occurs at the same price as the order. Updates position based on traded quantity. |
| `depth()` | `order: &mut Order, prev_qty: f64, new_qty: f64, depth: &MD` | Called when market depth quantity changes at the order's price level. Adjusts position estimate. |
| `is_filled()` | `order: &mut Order, depth: &MD` | Returns the filled quantity if the order has reached the front of the queue (return value > 0). |

Each implementation stores its state in `order.q`, which is a `Box<dyn AnyClone>` [hftbacktest/src/backtest/models/queue.rs:73](). This allows different queue models to store different types of state without changing the `Order` struct.

Sources: [hftbacktest/src/backtest/models/queue.rs:25-40]()

## RiskAdverseQueueModel

The `RiskAdverseQueueModel` provides the most conservative queue position estimation. It only advances the order's queue position when trades occur at the exact same price level, never when depth changes [hftbacktest/src/backtest/models/queue.rs:44-45]().

### Queue Position Logic

The model stores a single `f64` value in `order.q` representing the estimated quantity ahead in the queue:

1. **Initialization** (`new_order`): Sets `front_q_qty` to the total market depth at the price level [hftbacktest/src/backtest/models/queue.rs:67-74]().
2. **Trade Update** (`trade`): Decreases `front_q_qty` by the traded quantity [hftbacktest/src/backtest/models/queue.rs:76-79]().
3. **Depth Update** (`depth`): Takes the minimum of current `front_q_qty` and new market quantity (prevents position from increasing) [hftbacktest/src/backtest/models/queue.rs:81-84]().
4. **Fill Check** (`is_filled`): Returns filled quantity only when `front_q_qty` becomes negative [hftbacktest/src/backtest/models/queue.rs:86-95]().

Title: RiskAdverseQueueModel State Evolution
```mermaid
graph TB
    subgraph "Order Placement"
        START["Order Submitted"]
        INIT["new_order()"]
        DEPTH1["Market Depth: 50"]
        QINIT["front_q_qty = 50"]
    end
    
    subgraph "Market Activity"
        TRADE1["Trade: 20 units"]
        UPDATE1["trade()"]
        Q1["front_q_qty = 30"]
        
        DEPTHCHG["Depth increases to 60"]
        UPDATE2["depth()"]
        Q2["front_q_qty = min(30, 60) = 30"]
        
        TRADE2["Trade: 35 units"]
        UPDATE3["trade()"]
        Q3["front_q_qty = -5"]
    end
    
    subgraph "Fill Determination"
        CHECK["is_filled()"]
        CALC["exec = -front_q_qty"]
        FILL["Returns filled qty"]
    end
    
    START --> INIT
    INIT --> DEPTH1
    DEPTH1 --> QINIT
    
    QINIT --> TRADE1
    TRADE1 --> UPDATE1
    UPDATE1 --> Q1
    
    Q1 --> DEPTHCHG
    DEPTHCHG --> UPDATE2
    UPDATE2 --> Q2
    
    Q2 --> TRADE2
    TRADE2 --> UPDATE3
    UPDATE3 --> Q3
    
    Q3 --> CHECK
    CHECK --> CALC
    CALC --> FILL
```

Sources: [hftbacktest/src/backtest/models/queue.rs:44-96]()

## ProbQueueModel and Probability Functions

The `ProbQueueModel` uses probability theory to estimate queue position changes when market depth fluctuates [hftbacktest/src/backtest/models/queue.rs:130-138]().

### QueuePos State

Unlike `RiskAdverseQueueModel`, this model stores a `QueuePos` struct in `order.q` [hftbacktest/src/backtest/models/queue.rs:100-103]():

```rust
pub struct QueuePos {
    front_q_qty: f64,      // Estimated quantity ahead in queue
    cum_trade_qty: f64,    // Cumulative trade qty (for avoiding double-counting)
}
```

### Probability-Based Position Updates

When market depth decreases, the model estimates how much of the decrease occurred ahead of vs. behind the order using a probability function:

```
prob = f(back) / (f(back) + f(front))
```

Where `front` is quantity ahead, `back` is quantity behind, and `f()` is a transformation function [hftbacktest/src/backtest/models/queue.rs:220]().

Title: Probability-Based Update Flow
```mermaid
graph TB
    subgraph "Queue State"
        FRONT["Front Quantity"]
        ORDER["Your Order"]
        BACK["Back Quantity"]
    end
    
    subgraph "Depth Decrease Event"
        CHG["Change = prev_qty - new_qty"]
    end
    
    subgraph "Probability Calculation"
        CALC["prob = f(back) / (f(back) + f(front))"]
        PROB["prob = probability decrease was behind"]
    end
    
    subgraph "Position Update"
        ADV1["est_front = front - (1 - prob) * chg"]
        NEWFR["New front_q_qty"]
    end
    
    FRONT --> ORDER
    ORDER --> BACK
    CHG --> CALC
    CALC --> PROB
    PROB --> ADV1
    ADV1 --> NEWFR
```

### Probability Function Implementations

HftBacktest provides five probability transformation functions [py-hftbacktest/src/lib.rs:21-27]():

| Function | Formula / Logic | Code Entity |
|----------|-----------------|-------------|
| `PowerProbQueueFunc` | `f(x) = x^n` | `PowerProbQueueFunc` |
| `LogProbQueueFunc` | `f(x) = ln(1 + x)` | `LogProbQueueFunc` |
| `LogProbQueueFunc2` | `f(x) = ln(1 + x)` | `LogProbQueueFunc2` |
| `PowerProbQueueFunc2` | `f(x) = x^n` (Alternative) | `PowerProbQueueFunc2` |
| `PowerProbQueueFunc3` | `f(x) = x^n` (Inverse) | `PowerProbQueueFunc3` |

Sources: [hftbacktest/src/backtest/models/queue.rs:98-330](), [py-hftbacktest/src/lib.rs:84-92]()

## L3QueueModel Trait

The `L3QueueModel` trait handles Level 3 Market-By-Order data, tracking individual orders with unique IDs [hftbacktest/src/backtest/models/queue.rs:382]().

### Trait Methods

Title: L3QueueModel Trait Entities
```mermaid
graph TB
    subgraph "Order Management"
        ADDBT["add_backtest_order()"]
        ADDMKT["add_market_feed_order()"]
        CANCELBT["cancel_backtest_order()"]
        CANCELMKT["cancel_market_feed_order()"]
        MODBT["modify_backtest_order()"]
        MODMKT["modify_market_feed_order()"]
    end
    
    subgraph "Fill Detection"
        FILLMKT["fill_market_feed_order()"]
        BESTBID["on_best_bid_update()"]
        BESTASK["on_best_ask_update()"]
    end
    
    subgraph "Order Queue State"
        BIDQ["bid_queue: HashMap<i64, VecDeque<Order>>"]
        ASKQ["ask_queue: HashMap<i64, VecDeque<Order>>"]
        BTMAP["backtest_orders: HashMap<OrderId, ...>"]
    end
    
    ADDBT --> BIDQ
    ADDMKT --> BIDQ
    FILLMKT --> BIDQ
    BESTBID --> ASKQ
```

| Method | Purpose |
|--------|---------|
| `on_best_bid_update()` | Handle best bid change, fill crossing asks [hftbacktest/src/backtest/models/queue.rs:388](). |
| `add_backtest_order()` | Insert strategy order into queue [hftbacktest/src/backtest/models/queue.rs:395](). |
| `fill_market_feed_order()` | Process fill event, determine if backtests filled [hftbacktest/src/backtest/models/queue.rs:458](). |

Sources: [hftbacktest/src/backtest/models/queue.rs:382-471]()

## L3FIFOQueueModel

The `L3FIFOQueueModel` implements strict FIFO (First-In-First-Out) price-time priority for Level 3 data [hftbacktest/src/backtest/models/queue.rs:480]().

### Data Structures

```rust
pub struct L3FIFOQueueModel {
    pub backtest_orders: HashMap<OrderId, (Side, i64)>,
    pub mkt_feed_orders: HashMap<OrderId, (Side, i64)>,
    pub bid_queue: HashMap<i64, VecDeque<Order>>,
    pub ask_queue: HashMap<i64, VecDeque<Order>>,
}
```

Title: L3FIFOQueueModel Fill Logic
```mermaid
graph TB
    START["Market Order Fill Event"]
    LOOKUP["Look up order in mkt_feed_orders"]
    FINDQ["Get VecDeque at price tick"]
    
    subgraph "Queue Iteration"
        ITER["Iterate from front of VecDeque"]
        CHECKID{"order_id match?"}
        CHECKTYPE{"Order source?"}
        FILLBT["Backtest Order -> Add to filled"]
        SKIP["Market Order -> Skip"]
        FOUND["Found target -> Stop"]
    end
    
    REMOVE["Remove from backtest_orders map"]
    RETURN["Return Vec<Order>"]
    
    START --> LOOKUP
    LOOKUP --> FINDQ
    FINDQ --> ITER
    ITER --> CHECKID
    CHECKID -->|No| CHECKTYPE
    CHECKID -->|Yes| FOUND
    CHECKTYPE -->|Backtest| FILLBT
    CHECKTYPE -->|Market| SKIP
    FILLBT --> ITER
    SKIP --> ITER
    FOUND --> REMOVE
    REMOVE --> RETURN
```

The model distinguishes between **Backtest Orders** (strategy-submitted) and **Market Feed Orders** (from data feed) [hftbacktest/src/backtest/models/queue.rs:502-503](). When a market order fills, all backtest orders ahead of it in the `VecDeque` are also marked as filled [hftbacktest/src/backtest/models/queue.rs:777-824]().

Sources: [hftbacktest/src/backtest/models/queue.rs:480-1120]()

## Integration with Exchange Processors

Queue models are integrated into exchange processors to determine order fills.

- **PartialFillExchange**: Calls `queue_model.trade()` and `is_filled()` when trade events occur [hftbacktest/src/backtest/proc/partialfillexchange.rs:142-144]().
- **L3NoPartialFillExchange**: Delegates fill determination to `queue_model.fill_market_feed_order()` [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:420]().

Title: Exchange to Queue Model Data Flow
```mermaid
graph LR
    subgraph "Exchange Processor"
        EXCH["PartialFillExchange"]
        PROC["process(event)"]
    end
    
    subgraph "Queue Model"
        QM["RiskAdverseQueueModel"]
        TR["trade()"]
        ISF["is_filled()"]
    end
    
    PROC -->|Trade Event| TR
    TR --> ISF
    ISF -->|qty > 0| FILL["Order Filled"]
```

Sources: [hftbacktest/src/backtest/proc/partialfillexchange.rs:128-166](), [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:325-450]()

---

# Page: Exchange Models

# Exchange Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hftbacktest/src/backtest/proc/l3_local.rs](hftbacktest/src/backtest/proc/l3_local.rs)
- [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs](hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs)
- [hftbacktest/src/backtest/proc/local.rs](hftbacktest/src/backtest/proc/local.rs)
- [hftbacktest/src/backtest/proc/nopartialfillexchange.rs](hftbacktest/src/backtest/proc/nopartialfillexchange.rs)
- [hftbacktest/src/backtest/proc/partialfillexchange.rs](hftbacktest/src/backtest/proc/partialfillexchange.rs)

</details>



Exchange models in HftBacktest are the core components responsible for simulating the matching engine logic of an exchange. They determine how and when orders are filled, modified, or canceled based on incoming market events (depth and trades) and the local state of the backtest.

## Purpose and Scope

Exchange models (referred to as "Processors" in the code) bridge the gap between market data and order management. They evaluate execution conditions based on the specific `AssetType`, `LatencyModel`, `QueueModel`, and `MarketDepth` provided during initialization. HftBacktest provides three primary exchange processors to cater to different levels of simulation fidelity: `NoPartialFillExchange`, `PartialFillExchange`, and `L3NoPartialFillExchange`.

## Exchange Model Architecture

The following diagram shows the relationship between the Exchange Processor and other core entities.

### Code Entity Relationship Diagram

```mermaid
graph TD
    subgraph "Exchange Processor (Exch Side)"
        P["Processor (Trait)"]
        NPFE["NoPartialFillExchange"]
        PFE["PartialFillExchange"]
        L3NPFE["L3NoPartialFillExchange"]
    end

    subgraph "Core Components"
        MD["MarketDepth (Trait)"]
        QM["QueueModel (Trait)"]
        ST["State"]
        E2L["ExchToLocal"]
    end

    NPFE -- "implements" --> P
    PFE -- "implements" --> P
    L3NPFE -- "implements" --> P

    NPFE -- "uses" --> MD
    NPFE -- "uses" --> QM
    NPFE -- "uses" --> ST
    NPFE -- "uses" --> E2L
```

Sources: [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:64-85](), [hftbacktest/src/backtest/proc/partialfillexchange.rs:78-99](), [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:58-70]()

## NoPartialFillExchange

`NoPartialFillExchange` is designed for Level 2 (L2) data backtesting. It simplifies execution by ensuring orders are either fully filled or not filled at all. This is often sufficient for strategies where the order size is small relative to the typical trade size or book depth.

### Execution Logic

The matching logic is triggered by trade events (`EXCH_BUY_TRADE_EVENT`, `EXCH_SELL_TRADE_EVENT`) and depth changes.

| Order Side | Full Execution Condition | Code Implementation |
| :--- | :--- | :--- |
| **Buy** | `price >= best_ask` OR `price > sell_trade_price` OR (`price == sell_trade_price` AND `QueueModel::is_filled`) | [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:139-162]() |
| **Sell** | `price <= best_bid` OR `price < buy_trade_price` OR (`price == buy_trade_price` AND `QueueModel::is_filled`) | [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:114-137]() |

### Liquidity-Taking Behavior
For orders that cross the spread (marketable limit orders), the exchange model fills the order immediately at the best available price in the `MarketDepth` [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:434-450]().

Sources: [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:39-62](), [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:114-162]()

## PartialFillExchange

`PartialFillExchange` extends the L2 simulation by allowing `leaves_qty` to be reduced incrementally. This model is critical for accurately simulating "getting the tail" of a large trade.

### Execution Logic Flow

```mermaid
flowchart TD
    Trade["Trade Event Received"] --> Match{"Order Price == Trade Price?"}
    Match -- "Yes" --> QM["Update QueueModel via .trade()"]
    QM --> FillCheck{"QueueModel::is_filled > 0?"}
    FillCheck -- "Yes" --> Partial["Execute Partial Fill (exec_qty)"]
    Partial --> Update["Update Order leaves_qty"]
    
    Match -- "No (Price Improvement)" --> Full["Full Execution"]
```

### Fill Conditions
- **Full Fill**: Triggered when the order price is strictly better than the trade price (e.g., Buy Order Price > Sell Trade Price) [hftbacktest/src/backtest/proc/partialfillexchange.rs:175-185]().
- **Partial Fill**: Occurs when the order price equals the trade price. The `QueueModel` determines how much of the trade quantity reaches the backtest order [hftbacktest/src/backtest/proc/partialfillexchange.rs:187-202]().

Sources: [hftbacktest/src/backtest/proc/partialfillexchange.rs:39-76](), [hftbacktest/src/backtest/proc/partialfillexchange.rs:168-206]()

## L3NoPartialFillExchange

`L3NoPartialFillExchange` is built specifically for Level 3 (Market-By-Order) data. Unlike L2 models that rely on statistical queue models, this model uses actual order IDs from the exchange feed to track queue position precisely.

### Key Differences
1. **Queue Tracking**: It uses `L3QueueModel` which manages queue position based on individual order additions, cancellations, and modifications in the feed [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:58-70]().
2. **Event Handling**: It processes a wider array of events, including `EXCH_ASK_ADD_ORDER_EVENT`, `EXCH_CANCEL_ORDER_EVENT`, and `EXCH_MODIFY_ORDER_EVENT` [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:14-23]().
3. **Crossing Logic**: It detects fills when the market crosses the order's price by iterating through orders managed by the queue model when the best bid/ask updates [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:140-170]().

Sources: [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:33-57](), [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:140-170]()

## Order Response and Latency Flow

When an exchange model determines a fill, it does not update the local state immediately. Instead, it sends a response back through the `ExchToLocal` channel, which applies the configured latency.

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant P as Processor (Exchange Side)
    participant E2L as ExchToLocal (Latency Model)
    participant L as Local (Strategy Side)
    participant ST as State

    P->>P: fill() logic
    P->>ST: apply_fill(order) [Exchange State]
    P->>E2L: respond(order)
    Note over E2L: Latency added here
    E2L->>L: receive(timestamp)
    L->>ST: apply_fill(order) [Local State]
```

1. **Exchange Side**: The processor updates the exchange-side `State` (position/balance) and creates a response [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:190-194]().
2. **Local Side**: The `Local` processor receives the response only after the latency period has elapsed and then updates the local `State` [hftbacktest/src/backtest/proc/local.rs:86-104]().

Sources: [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:164-196](), [hftbacktest/src/backtest/proc/local.rs:76-136](), [hftbacktest/src/backtest/proc/l3_local.rs:216-252]()

## Implementation Details

### Order Status Management
The exchange models strictly enforce order status transitions. If an order is already `Filled`, `Canceled`, or `Expired`, any further fill attempts result in a `BacktestError::InvalidOrderStatus` [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:171-176]().

### Time-In-Force (TIF) Support
- **GTC (Good 'Til Cancelled)**: Standard behavior for all models.
- **GTX (Post-Only)**: Rejected if it would cross the spread [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:436-440]().
- **FOK/IOC**: Handled as marketable orders that expire if not filled immediately [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:188-198]().

Sources: [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:171-176](), [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:181-200]()

---

# Page: Processors and Event Flow

# Processors and Event Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hftbacktest/src/backtest/evs.rs](hftbacktest/src/backtest/evs.rs)
- [hftbacktest/src/backtest/mod.rs](hftbacktest/src/backtest/mod.rs)
- [hftbacktest/src/backtest/proc/l3_local.rs](hftbacktest/src/backtest/proc/l3_local.rs)
- [hftbacktest/src/backtest/proc/local.rs](hftbacktest/src/backtest/proc/local.rs)
- [hftbacktest/src/backtest/proc/mod.rs](hftbacktest/src/backtest/proc/mod.rs)
- [hftbacktest/src/utils/aligned.rs](hftbacktest/src/utils/aligned.rs)
- [hftbacktest/src/utils/mod.rs](hftbacktest/src/utils/mod.rs)

</details>



This page describes the core event processing architecture in HftBacktest's backtesting engine. It covers the `Processor` and `LocalProcessor` trait abstractions, the dual-state model (local vs. exchange processors), event scheduling through `EventSet`, and how market data and order events flow through the system.

For details on specific exchange models (NoPartialFillExchange, PartialFillExchange), see [Exchange Models](#2.5). For queue position modeling within exchange processors, see [Queue Models](#2.4). For latency modeling that affects event timing, see [Latency Models](#2.7).

---

## Overview of the Architecture

HftBacktest simulates realistic trading by maintaining two separate processors for each asset: a **local processor** representing the trader's view, and an **exchange processor** representing the exchange's view. Events flow through these processors in chronological order, with the `EventSet` acting as a priority queue to schedule all events across all assets.

**Diagram: Processor and Event Flow Architecture**

```mermaid
graph TB
    subgraph "Per-Asset Components"
        LOCAL["Local<br/>LocalProcessor"]
        EXCH["Exchange Processor<br/>NoPartialFillExchange<br/>PartialFillExchange<br/>L3NoPartialFillExchange"]
        DATA["Data Reader<br/>Event Stream"]
        ORDERBUS["OrderBus<br/>Order Communication"]
    end
    
    subgraph "Event Scheduling"
        EVS["EventSet<br/>Priority Queue"]
        LD["LocalData Events"]
        LO["LocalOrder Events"]
        ED["ExchData Events"]
        EO["ExchOrder Events"]
    end
    
    subgraph "Strategy Layer"
        STRAT["User Strategy"]
        SUBMIT["submit_order()<br/>cancel()<br/>modify()"]
        QUERY["depth()<br/>position()<br/>orders()"]
    end
    
    DATA -->|"feed events"| LOCAL
    DATA -->|"feed events"| EXCH
    LOCAL -->|"order requests"| ORDERBUS
    ORDERBUS -->|"delayed orders"| EXCH
    EXCH -->|"order responses"| ORDERBUS
    ORDERBUS -->|"delayed responses"| LOCAL
    
    LOCAL -->|"next event timestamp"| LD
    LOCAL -->|"order response timestamp"| LO
    EXCH -->|"next event timestamp"| ED
    EXCH -->|"order receipt timestamp"| EO
    
    EVS --> LD
    EVS --> LO
    EVS --> ED
    EVS --> EO
    
    STRAT --> SUBMIT
    STRAT --> QUERY
    SUBMIT --> LOCAL
    QUERY --> LOCAL
```

Sources: [hftbacktest/src/backtest/mod.rs:81-86](), [hftbacktest/src/backtest/proc/mod.rs:129-156](), [hftbacktest/src/backtest/evs.rs:25-63]()

---

## The Processor Trait

The `Processor` trait is the fundamental abstraction that all event processors implement. It defines the contract for processing market data events and order events.

**Trait Definition:**

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `event_seen_timestamp(&self, event: &Event)` | `Option<i64>` | Returns when this processor sees the event (local_ts for local, exch_ts for exchange). Returns `None` if the processor doesn't see this event. [hftbacktest/src/backtest/proc/mod.rs:136-136]() |
| `process(&mut self, event: &Event)` | `Result<(), BacktestError>` | Process a market data event and update internal state (market depth, trades). [hftbacktest/src/backtest/proc/mod.rs:139-139]() |
| `process_recv_order(&mut self, timestamp: i64, wait_resp_order_id: Option<OrderId>)` | `Result<bool, BacktestError>` | Process incoming order responses at the specified timestamp. Returns `true` if the waited order was received. [hftbacktest/src/backtest/proc/mod.rs:144-148]() |
| `earliest_recv_order_timestamp(&self)` | `i64` | Returns the earliest timestamp when this processor will receive an order. [hftbacktest/src/backtest/proc/mod.rs:151-151]() |
| `earliest_send_order_timestamp(&self)` | `i64` | Returns the earliest timestamp when an order sent by this processor will reach the counterparty. [hftbacktest/src/backtest/proc/mod.rs:154-155]() |

**Diagram: Processor Trait Hierarchy**

```mermaid
classDiagram
    class Processor {
        <<trait>>
        +event_seen_timestamp(&Event) Option~i64~
        +process(&Event) Result
        +process_recv_order(i64, Option~OrderId~) Result~bool~
        +earliest_recv_order_timestamp() i64
        +earliest_send_order_timestamp() i64
    }
    
    class LocalProcessor {
        <<trait>>
        +submit_order(OrderId, Side, f64, f64, OrdType, TimeInForce, i64) Result
        +modify(OrderId, f64, f64, i64) Result
        +cancel(OrderId, i64) Result
        +clear_inactive_orders()
        +position() f64
        +state_values() &StateValues
        +depth() &MD
        +orders() &HashMap
        +last_trades() &[Event]
        +feed_latency() Option
        +order_latency() Option
    }
    
    class Local {
        -orders: HashMap~OrderId, Order~
        -order_l2e: LocalToExch
        -depth: MD
        -state: State
        -trades: Vec~Event~
        -last_feed_latency: Option
        -last_order_latency: Option
    }
    
    class NoPartialFillExchange {
        -orders: HashMap~OrderId, Order~
        -order_e2l: ExchToLocal
        -depth: MD
        -state: State
        -queue_model: QM
    }
    
    class L3NoPartialFillExchange {
        -depth: MD
        -state: State
        -queue_model: QM
        -order_e2l: ExchToLocal
    }
    
    Processor <|-- LocalProcessor
    Processor <|.. Local
    Processor <|.. NoPartialFillExchange
    Processor <|.. L3NoPartialFillExchange
    LocalProcessor <|.. Local
    LocalProcessor <|.. L3Local
```

Sources: [hftbacktest/src/backtest/proc/mod.rs:25-101](), [hftbacktest/src/backtest/proc/local.rs:35-49](), [hftbacktest/src/backtest/proc/l3_local.rs:35-49]()

---

## Local Processor vs Exchange Processor

The dual-processor design simulates the separation between the trader's local view and the exchange's remote view, which is crucial for realistic backtesting.

### Local Processor

The local processor (`Local` or `L3Local`) represents the trader's state and view of the market.

- **Market depth tracking**: Updates `depth` field via `MarketDepth` methods in `process()` [hftbacktest/src/backtest/proc/local.rs:242-269]().
- **Order management**: Maintains `orders: HashMap<OrderId, Order>` [hftbacktest/src/backtest/proc/local.rs:42-42]().
- **Order submission**: Calls `order_l2e.request()` to send orders [hftbacktest/src/backtest/proc/local.rs:174-176]().
- **Order response handling**: Processes responses in `process_recv_order_()` [hftbacktest/src/backtest/proc/local.rs:76-136]().
- **Latency tracking**: Records `last_feed_latency` and `last_order_latency` [hftbacktest/src/backtest/proc/local.rs:47-48]().

Sources: [hftbacktest/src/backtest/proc/local.rs:35-74](), [hftbacktest/src/backtest/proc/l3_local.rs:35-74]()

### Exchange Processor

Exchange processors (e.g., `NoPartialFillExchange`, `L3NoPartialFillExchange`) simulate the exchange's matching engine.

- **Exchange order book**: Maintains a separate `depth` field representing the exchange state.
- **Order matching**: Implements logic to acknowledge new orders, cancels, and modifications.
- **Fill simulation**: Uses a `queue_model` to determine when orders fill based on market data events.
- **Response generation**: Uses `order_e2l.respond()` to send responses back to the local processor.

Sources: [hftbacktest/src/backtest/proc/mod.rs:8-16](), [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:64-112]()

---

## Event Types and EventSet Scheduling

The `EventSet` is a specialized priority queue that schedules four types of events chronologically across all assets. It uses an `AlignedArray` for cache-friendly timestamp storage [hftbacktest/src/backtest/evs.rs:25-27]().

### Event Types

**Diagram: EventSet Event Types and Sources**

```mermaid
graph LR
    subgraph "EventSet Priority Queue"
        EVS["EventSet<br/>Min-heap by timestamp"]
        
        subgraph "Event Intents"
            LD["LocalData<br/>asset_no, timestamp"]
            LO["LocalOrder<br/>asset_no, timestamp"]
            ED["ExchData<br/>asset_no, timestamp"]
            EO["ExchOrder<br/>asset_no, timestamp"]
        end
    end
    
    subgraph "Event Sources"
        LDATA["Local Data Reader<br/>next market event local_ts"]
        LORDER["Local Processor<br/>earliest_recv_order_timestamp"]
        EDATA["Exch Data Reader<br/>next market event exch_ts"]
        EORDER["Exch Processor<br/>earliest_recv_order_timestamp"]
    end
    
    LDATA -->|"update_local_data()"| LD
    LORDER -->|"update_local_order()"| LO
    EDATA -->|"update_exch_data()"| ED
    EORDER -->|"update_exch_order()"| EO
    
    LD --> EVS
    LO --> EVS
    ED --> EVS
    EO --> EVS
```

| Event Type | `EventIntentKind` | Purpose |
|------------|------------------|---------|
| `LocalData` | `0` | Process market data at the local processor (trader's view) |
| `LocalOrder` | `1` | Process order responses at the local processor |
| `ExchData` | `2` | Process market data at the exchange processor |
| `ExchOrder` | `3` | Process incoming orders at the exchange processor |

Sources: [hftbacktest/src/backtest/evs.rs:13-22](), [hftbacktest/src/backtest/evs.rs:72-89]()

### EventSet Operations

The `EventSet` maintains a separate timestamp for each event type for each asset. The `next()` function finds the minimum timestamp across all registered slots [hftbacktest/src/backtest/evs.rs:43-63]().

- `update_local_data(asset_no, timestamp)`: [hftbacktest/src/backtest/evs.rs:72-74]()
- `update_local_order(asset_no, timestamp)`: [hftbacktest/src/backtest/evs.rs:77-79]()
- `update_exch_data(asset_no, timestamp)`: [hftbacktest/src/backtest/evs.rs:82-84]()
- `update_exch_order(asset_no, timestamp)`: [hftbacktest/src/backtest/evs.rs:87-89]()

---

## Order Flow Through OrderBus

Orders and order responses travel between local and exchange processors through the `OrderBus`, which applies latency simulation. The OrderBus consists of two unidirectional channels managed by `LocalToExch` and `ExchToLocal`.

**Diagram: OrderBus Structure and Flow**

```mermaid
graph TB
    subgraph "Local Processor Side"
        LOCAL["Local Processor"]
        L2E["LocalToExch<br/>(order_l2e)"]
    end
    
    subgraph "OrderBus Logic"
        L2E_LOGIC["Local→Exchange Latency"]
        E2L_LOGIC["Exchange→Local Latency"]
        LAT_MODEL["LatencyModel"]
    end
    
    subgraph "Exchange Processor Side"
        E2L["ExchToLocal<br/>(order_e2l)"]
        EXCH["Exchange Processor"]
    end
    
    LOCAL -->|"request(order, reject_fn)"| L2E
    L2E -->|"Apply entry_latency()"| L2E_LOGIC
    L2E_LOGIC -->|"receive(timestamp)"| E2L
    E2L --> EXCH
    
    EXCH -->|"respond(order)"| E2L
    E2L -->|"Apply resp_latency()"| E2L_LOGIC
    E2L_LOGIC -->|"receive(timestamp)"| L2E
    L2E --> LOCAL
```

### OrderBus Components

- **`LocalToExch`**: Handles the local-to-exchange request path, applying latency models to order requests [hftbacktest/src/backtest/proc/local.rs:43-43]().
- **`ExchToLocal`**: Handles the exchange-to-local response path.
- **Latency Model**: Calculates `entry_latency()` and `resp_latency()` to determine when an order reaches the other side.

Sources: [hftbacktest/src/backtest/proc/local.rs:174-176](), [hftbacktest/src/backtest/proc/local.rs:86-86]()

---

## Concrete Processor Implementations

### Level-2 Processors

- **`Local`**: Standard L2 local processor. Processes `LOCAL_BID_DEPTH_EVENT`, `LOCAL_ASK_DEPTH_EVENT`, etc. [hftbacktest/src/backtest/proc/local.rs:242-269]().
- **`NoPartialFillExchange`**: L2 exchange model that only supports full fills.
- **`PartialFillExchange`**: L2 exchange model that allows for partial order execution.

### Level-3 Processors

- **`L3Local`**: Market-By-Order local processor. Processes individual order events like `LOCAL_BID_ADD_ORDER_EVENT` and `LOCAL_CANCEL_ORDER_EVENT` [hftbacktest/src/backtest/proc/l3_local.rs:230-247]().
- **`L3NoPartialFillExchange`**: L3 exchange model simulating individual order matching.

Sources: [hftbacktest/src/backtest/proc/mod.rs:1-16](), [hftbacktest/src/backtest/proc/l3_local.rs:35-49]()

---

# Page: Latency Models

# Latency Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Data Preparation.ipynb](examples/Data Preparation.ipynb)
- [examples/Order Latency Data.ipynb](examples/Order Latency Data.ipynb)
- [hftbacktest-derive/src/lib.rs](hftbacktest-derive/src/lib.rs)
- [hftbacktest/src/backtest/data/mod.rs](hftbacktest/src/backtest/data/mod.rs)
- [hftbacktest/src/backtest/data/reader.rs](hftbacktest/src/backtest/data/reader.rs)
- [hftbacktest/src/backtest/models/latency.rs](hftbacktest/src/backtest/models/latency.rs)
- [py-hftbacktest/hftbacktest/data/utils/feed_order_latency.py](py-hftbacktest/hftbacktest/data/utils/feed_order_latency.py)
- [py-hftbacktest/src/backtest.rs](py-hftbacktest/src/backtest.rs)
- [py-hftbacktest/src/lib.rs](py-hftbacktest/src/lib.rs)
- [py-hftbacktest/src/live.rs](py-hftbacktest/src/live.rs)

</details>



## Purpose and Scope

Latency models simulate the time delays inherent in real-world trading systems. Accurate latency modeling is critical for realistic backtesting because network delays, exchange processing times, and feed latencies can significantly impact strategy performance, especially for high-frequency trading strategies. This page covers the latency models available in HftBacktest and how to configure them, including implementation details of the Rust core and Python interface.

**Sources:** [py-hftbacktest/src/lib.rs:72-81](), [hftbacktest/src/backtest/models/latency.rs:14-20]()

## Overview of Latency in HftBacktest

HftBacktest models three distinct types of latencies that occur in real trading systems:

1. **Order Entry Latency**: Time from when the local processor submits an order to when the exchange processor receives it.
2. **Order Response Latency**: Time from when the exchange processes an order event (fill, cancel, etc.) to when the local processor receives the response.
3. **Feed Latency**: Difference between when market data is generated at the exchange (`exch_ts`) and when it arrives at the local processor (`local_ts`).

### Code Entity Space Mapping

The following diagram maps conceptual latency components to their specific implementation entities in the codebase.

**Latency Implementation Components**
```mermaid
graph TD
    subgraph "Latency Model Interface"
        Trait["LatencyModel (Trait)"]
    end

    subgraph "Implementations"
        Const["ConstantLatency (Struct)"]
        Intp["IntpOrderLatency (Struct)"]
    end

    subgraph "Data Entities"
        Row["OrderLatencyRow (Struct)"]
        Event["Event (Struct)"]
    end

    subgraph "Logic Flow"
        Entry["entry() Method"]
        Resp["response() Method"]
    end

    Trait --- Const
    Trait --- Intp
    Intp --> Row
    Const --> Entry
    Const --> Resp
    Intp --> Entry
    Intp --> Resp
    Row --> Event
```
**Sources:** [hftbacktest/src/backtest/models/latency.rs:14-31](), [hftbacktest/src/backtest/models/latency.rs:58-69](), [py-hftbacktest/src/lib.rs:72-81]()

## Constant Latency Model

The `ConstantLatency` model assumes a fixed delay for all order operations. This is the default when no latency data is provided. 

### Implementation
The model is defined in Rust as a struct holding two `i64` values representing nanoseconds.

```rust
pub struct ConstantLatency {
    entry_latency: i64,
    response_latency: i64,
}
```
**Sources:** [hftbacktest/src/backtest/models/latency.rs:28-31]()

### Configuration via Python
In the Python wrapper, this is exposed through the `BacktestAsset` builder.

```python
asset = BacktestAsset().constant_latency(entry_latency=100_000, resp_latency=100_000)
```
**Sources:** [py-hftbacktest/src/lib.rs:244-250]()

## Interpolated Order Latency Model

The `IntpOrderLatency` model uses historical latency measurements to simulate realistic, time-varying latencies. It interpolates between recorded latency values to provide smooth variations.

### Data Structure: OrderLatencyRow
Historical latency data must follow the `OrderLatencyRow` layout, which is a C-aligned struct optimized for memory access.

| Field | Type | Description |
|-------|------|-------------|
| `req_ts` | `i64` | Timestamp at which the request occurs locally |
| `exch_ts` | `i64` | Timestamp at which the exchange processes the request |
| `resp_ts` | `i64` | Timestamp at which the response is received locally |

**Sources:** [hftbacktest/src/backtest/models/latency.rs:58-69]()

### Interpolation Logic
The Rust implementation performs linear interpolation. If an order is submitted at `timestamp`, the model searches the provided `Data<OrderLatencyRow>` for the surrounding records.

1. **Entry Latency Calculation**: `(exch_ts - req_ts)` is interpolated based on the current `timestamp` relative to the `req_ts` of the surrounding records.
2. **Response Latency Calculation**: `(resp_ts - exch_ts)` is interpolated similarly.

**Sources:** [hftbacktest/src/backtest/models/latency.rs:149-151](), [hftbacktest/src/backtest/models/latency.rs:171-205]()

### Implementation Diagram: IntpOrderLatency Flow
```mermaid
graph LR
    subgraph "Data Loading"
        Reader["Reader&lt;OrderLatencyRow&gt;"]
        Preproc["OrderLatencyAdjustment"]
    end

    subgraph "Runtime State"
        Data["data: Data&lt;OrderLatencyRow&gt;"]
        Next["next_data: Data&lt;OrderLatencyRow&gt;"]
        Ptr["entry_rn / resp_rn (Indices)"]
    end

    subgraph "Computation"
        IntpLogic["intp() Linear Interpolation"]
    end

    Reader --> Data
    Data --> Ptr
    Ptr --> IntpLogic
    Preproc -.-> Reader
```
**Sources:** [hftbacktest/src/backtest/models/latency.rs:98-104](), [hftbacktest/src/backtest/models/latency.rs:171-205]()

## Feed Latency Adjustment

Feed latency is the delay between exchange event generation and local reception. HftBacktest allows adjusting this via a `latency_offset` applied to the feed data.

### latency_offset
This parameter shifts the `local_ts` of incoming market events. It is particularly useful for cross-exchange backtesting where data was collected at one site but the strategy is intended for another.

**Sources:** [py-hftbacktest/src/lib.rs:169-179](), [hftbacktest/src/backtest/data/reader.rs:307-311]()

### Data Preparation and Correction
In the data preparation pipeline (Python), the `binancefutures.convert` and similar utilities attempt to correct timestamps by reordering rows and calculating the initial latency offset between `local_ts` and `exch_ts`.

**Sources:** [examples/Data Preparation.ipynb:89-91](), [py-hftbacktest/hftbacktest/data/utils/feed_order_latency.py:45-53]()

## Latency Model Comparison

| Model | Class/Struct | Realism | Configuration |
|-------|--------------|---------|---------------|
| **Constant** | `ConstantLatency` | Low | Fixed nanosecond values |
| **Interpolated** | `IntpOrderLatency` | High | Path to `.npz` or `ndarray` |
| **Feed Adjustment** | `FeedLatencyAdjustment` | High | `latency_offset` in `BacktestAsset` |

**Sources:** [py-hftbacktest/src/lib.rs:72-81](), [hftbacktest/src/backtest/models/latency.rs:28-31](), [hftbacktest/src/backtest/models/latency.rs:98-104]()

## Impact on Strategy Performance

Latency significantly affects execution quality and fill probability. 

1. **Adverse Selection**: High latency increases the risk of being filled when the market is moving against the position.
2. **Order Rejection**: If an exchange timestamp is recorded as `0` in the latency data, the model returns a negative latency, simulating an exchange rejection.
3. **Queue Position**: Delays in order entry mean the order is placed further back in the exchange queue.

**Sources:** [hftbacktest/src/backtest/models/latency.rs:195-202](), [examples/Order Latency Data.ipynb:10]()

## Integration with BacktestAsset

In the Python interface, the latency model is a core component of the `BacktestAsset` builder.

```python
# Example: Using Interpolated Latency with an Offset
asset = (
    BacktestAsset()
    .add_file("market_data.npz")
    .intp_order_latency(
        data="order_latency_data.npz",
        latency_offset=5_000_000 # +5ms adjustment
    )
)
```

**Sources:** [py-hftbacktest/src/lib.rs:252-262](), [py-hftbacktest/src/lib.rs:176-179]()

## Technical Implementation Details

### Parallel Loading
The `IntpOrderLatency` model utilizes the `Reader` with `parallel_load` enabled by default. This allows the next block of latency data to be loaded in a background thread while the current block is being processed, minimizing backtest bottlenecks.

**Sources:** [hftbacktest/src/backtest/models/latency.rs:113-124](), [hftbacktest/src/backtest/data/reader.rs:245-251]()

### Latency Adjustment Preprocessor
When a `latency_offset` is provided to `IntpOrderLatency`, it internally uses an `OrderLatencyAdjustment` preprocessor to modify the raw `OrderLatencyRow` data as it is read from the file.

**Sources:** [hftbacktest/src/backtest/models/latency.rs:113-124](), [hftbacktest/src/backtest/models/latency.rs:231-240]()

---

# Page: Fee Models

# Fee Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hftbacktest/examples/gridtrading_backtest.rs](hftbacktest/examples/gridtrading_backtest.rs)
- [hftbacktest/examples/gridtrading_backtest_args.rs](hftbacktest/examples/gridtrading_backtest_args.rs)
- [hftbacktest/src/backtest/models/fee.rs](hftbacktest/src/backtest/models/fee.rs)
- [hftbacktest/src/backtest/models/mod.rs](hftbacktest/src/backtest/models/mod.rs)
- [hftbacktest/src/backtest/state.rs](hftbacktest/src/backtest/state.rs)

</details>



## Overview

Fee models determine how trading fees and rebates are calculated and applied during backtesting. HftBacktest provides three distinct fee model types that accommodate different exchange fee structures: value-based, quantity-based, and flat per-trade fees. Each model supports separate maker and taker fee rates, where negative values represent rebates (payments received for providing liquidity).

This page describes the available fee models and their configuration. Fees are calculated and applied to the trading state whenever an order fill occurs.

**Sources:** [hftbacktest/src/backtest/models/fee.rs:47-50](), [hftbacktest/src/backtest/state.rs:38-46]()

## Fee Model Types

The following diagram shows the relationship between the `FeeModel` trait and its concrete implementations:

```mermaid
graph TD
    subgraph "Core Trait"
        FM_TRAIT["FeeModel Trait<br/>amount(order, amount)"]
    end
    
    subgraph "Implementations"
        TVM["TradingValueFeeModel<br/>(Price * Qty * Rate)"]
        TQM["TradingQtyFeeModel<br/>(Qty * Rate)"]
        FPT["FlatPerTradeFeeModel<br/>(Fixed Amount)"]
    end
    
    subgraph "Data Containers"
        CF["CommonFees<br/>maker_fee, taker_fee"]
        DF["DirectionalFees<br/>common_fees, buyer_fee, seller_fee"]
    end
    
    FM_TRAIT -.-> TVM
    FM_TRAIT -.-> TQM
    FM_TRAIT -.-> FPT
    
    CF --> TVM
    CF --> TQM
    CF --> FPT
    
    DF --> TVM
    DF --> TQM
```

**Sources:** [hftbacktest/src/backtest/models/fee.rs:6-50](), [hftbacktest/src/backtest/models/fee.rs:52-153]()

### TradingValueFeeModel

`TradingValueFeeModel` calculates fees as a percentage of the total trading value (notional amount). This is the standard structure for most cryptocurrency and equity exchanges.

**Calculation Logic:**
*   **CommonFees**: Uses `maker_fee` or `taker_fee` multiplied by the transaction `amount` [hftbacktest/src/backtest/models/fee.rs:66-74]().
*   **DirectionalFees**: Adds a `buyer_fee` or `seller_fee` (e.g., stamp duty) to the base maker/taker fee [hftbacktest/src/backtest/models/fee.rs:76-88]().

**Configuration Example (Rust):**
```rust
let fees = CommonFees::new(-0.00005, 0.0007);
let fee_model = TradingValueFeeModel::new(fees);
```
**Sources:** [hftbacktest/src/backtest/models/fee.rs:52-88](), [hftbacktest/examples/gridtrading_backtest.rs:42]()

### TradingQtyFeeModel

`TradingQtyFeeModel` calculates fees based on the quantity traded (`exec_qty`), independent of the price. This is common in some futures markets or for fixed per-contract costs.

**Calculation Logic:**
*   **CommonFees**: Multiplies the rate by `order.exec_qty` [hftbacktest/src/backtest/models/fee.rs:103-111]().
*   **DirectionalFees**: Combines a per-quantity fee with a per-value directional fee [hftbacktest/src/backtest/models/fee.rs:113-131]().

**Sources:** [hftbacktest/src/backtest/models/fee.rs:90-131]()

### FlatPerTradeFeeModel

`FlatPerTradeFeeModel` applies a fixed fee amount per trade execution, regardless of the trade size or price. 

**Calculation Logic:**
*   Returns the fixed `maker_fee` or `taker_fee` amount directly upon execution [hftbacktest/src/backtest/models/fee.rs:145-153]().

**Sources:** [hftbacktest/src/backtest/models/fee.rs:133-153]()

## State Integration and Data Flow

Fees are integrated into the `State` struct, which tracks the financial health of the asset. When an order is filled, the `apply_fill` function invokes the fee model.

```mermaid
graph LR
    subgraph "Order Execution"
        ORDER["Order<br/>exec_price, exec_qty, maker"]
    end
    
    subgraph "State Management"
        STATE["State::apply_fill()"]
        SV["StateValues<br/>fee, balance, position"]
    end
    
    subgraph "Fee Calculation"
        MODEL["FeeModel::amount()"]
    end
    
    ORDER --> STATE
    STATE --> MODEL
    MODEL -->|calculated fee| SV
```

1.  **Trigger**: The exchange processor matches an order and calls `apply_fill` [hftbacktest/src/backtest/state.rs:38]().
2.  **Asset Amount**: The `AssetType` calculates the notional `amount` based on price and quantity [hftbacktest/src/backtest/state.rs:39]().
3.  **Fee Calculation**: `self.fee_model.amount(order, amount)` is called [hftbacktest/src/backtest/state.rs:42]().
4.  **State Update**: The calculated fee is added to `state_values.fee` [hftbacktest/src/backtest/state.rs:42]().

**Sources:** [hftbacktest/src/backtest/state.rs:7-46]()

## Configuration in Backtest Builder

In practice, fee models are configured via the `L2AssetBuilder` or similar builder interfaces. The builder accepts any type that implements the `FeeModel` trait.

```rust
let hbt = Backtest::builder()
    .add_asset(
        L2AssetBuilder::new()
            // ... other config ...
            .fee_model(TradingValueFeeModel::new(CommonFees::new(-0.00005, 0.0007)))
            .build()
            .unwrap(),
    )
    .build()
    .unwrap();
```

**Sources:** [hftbacktest/examples/gridtrading_backtest.rs:36-53](), [hftbacktest/examples/gridtrading_backtest_args.rs:81-106]()

## Fee Structures

| Struct | Purpose | Fields |
| :--- | :--- | :--- |
| `CommonFees` | Basic maker/taker rates | `maker_fee`, `taker_fee` |
| `DirectionalFees` | Fees that vary by side (Buy/Sell) | `common_fees`, `buyer_fee`, `seller_fee` |

`DirectionalFees` are particularly useful for markets with asymmetric taxes or duties, such as stamp duty on sells in certain equity markets.

**Sources:** [hftbacktest/src/backtest/models/fee.rs:6-44]()

## Performance and Equity Calculation

Fees directly impact the `equity` of the strategy. The `State::equity` function subtracts the accumulated fees from the total value:

```rust
pub fn equity(&self, mid: f64) -> f64 {
    self.asset_type.equity(
        mid,
        self.state_values.balance,
        self.state_values.position,
        self.state_values.fee, // Fee is subtracted within AssetType::equity
    )
}
```

**Sources:** [hftbacktest/src/backtest/state.rs:49-56]()

---

# Page: Order Execution

# Order Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hftbacktest/src/backtest/order.rs](hftbacktest/src/backtest/order.rs)
- [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs](hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs)
- [hftbacktest/src/backtest/proc/nopartialfillexchange.rs](hftbacktest/src/backtest/proc/nopartialfillexchange.rs)
- [hftbacktest/src/backtest/proc/partialfillexchange.rs](hftbacktest/src/backtest/proc/partialfillexchange.rs)
- [hftbacktest/src/live/bot.rs](hftbacktest/src/live/bot.rs)
- [hftbacktest/src/live/mod.rs](hftbacktest/src/live/mod.rs)
- [hftbacktest/src/types.rs](hftbacktest/src/types.rs)

</details>



## Purpose and Scope

This page covers order execution mechanics in HftBacktest's backtesting system, including order submission, modification, cancellation, and the request-response lifecycle between the local processor (strategy side) and exchange processor (simulated exchange). This documentation focuses on the backtesting implementation details.

For live trading order execution, see [Order Management](#4.6). For exchange-side order fill simulation logic, see [Exchange Models](#2.5). For queue position estimation that determines when orders fill, see [Queue Models](#2.4).

---

## Order Lifecycle Overview

Order execution in HftBacktest follows a request-response pattern between two processors:

```mermaid
graph LR
    Strategy["Strategy Code<br/>(User Algorithm)"]
    Local["Local Processor<br/>Local / L3Local"]
    LocalToExch["LocalToExch Channel<br/>order_l2e"]
    ExchToLocal["ExchToLocal Channel<br/>order_e2l"]
    Exchange["Exchange Processor<br/>NoPartialFillExchange<br/>PartialFillExchange<br/>L3NoPartialFillExchange"]
    
    Strategy -->|"submit_buy_order()<br/>submit_sell_order()<br/>cancel()<br/>modify()"| Local
    Local -->|"Send Order Request"| LocalToExch
    LocalToExch -->|"Latency Model"| Exchange
    Exchange -->|"Send Order Response"| ExchToLocal
    ExchToLocal -->|"Latency Model"| Local
    Local -->|"Order State Update"| Strategy
```

**Order Flow Sequence**

1. **Strategy submits order**: Calls `submit_buy_order()`, `submit_sell_order()`, `cancel()`, or `modify()`.
2. **Local processor creates order**: Order marked with `req = Status::New` (or `Status::Canceled`/`Status::Replaced`).
3. **Order sent to exchange**: Passed through `LocalToExch` channel via `OrderBus` with latency applied [hftbacktest/src/backtest/order.rs:139-156]().
4. **Exchange processes order**: Validates, checks crossing conditions, simulates fill or rejection [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:314-434]().
5. **Response sent back**: Order response passes through `ExchToLocal` channel via `OrderBus` with latency [hftbacktest/src/backtest/order.rs:92-96]().
6. **Local processor receives response**: Updates local order state, applies fills to position [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:192-194]().

Sources: [hftbacktest/src/backtest/order.rs:1-194](), [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:314-434](), [hftbacktest/src/types.rs:127-145]()

---

## Order Status State Machine

Orders transition through several states during their lifecycle:

```mermaid
stateDiagram-v2
    [*] --> New: submit_order()
    New --> PartiallyFilled: partial fill
    New --> Filled: full fill
    New --> Canceled: cancel()
    New --> Expired: GTX crosses / FOK/IOC not filled
    New --> Rejected: validation error
    PartiallyFilled --> PartiallyFilled: additional partial fill
    PartiallyFilled --> Filled: remaining qty filled
    PartiallyFilled --> Canceled: cancel()
    Filled --> [*]
    Canceled --> [*]
    Expired --> [*]
    Rejected --> [*]
    
    note right of New
        Order accepted by exchange
        and waiting in book
    end note
    
    note right of PartiallyFilled
        Only in PartialFillExchange
        Part of qty executed
    end note
    
    note right of Filled
        Entire qty executed
        Position updated
    end note
```

**Status Constants** (from `types::Status`):
- `Status::None`: No pending request.
- `Status::New`: Order active in the book.
- `Status::PartiallyFilled`: Partial execution (only `PartialFillExchange` [hftbacktest/src/backtest/proc/partialfillexchange.rs:155-161]()).
- `Status::Filled`: Fully executed [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:187]().
- `Status::Canceled`: Canceled by user [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:460]().
- `Status::Expired`: Rejected due to time-in-force or crossing [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:99]().
- `Status::Rejected`: Validation error or duplicate order ID.

The `Order.req` field tracks pending requests (`Status::New`, `Status::Canceled`, `Status::Replaced`) while `Order.status` tracks the exchange-side state.

Sources: [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:171-190](), [hftbacktest/src/backtest/proc/partialfillexchange.rs:155-161](), [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:96-104]()

---

## Order Submission

### Submission Flow Implementation

```mermaid
sequenceDiagram
    participant Strategy
    participant LocalProcessor
    participant LocalToExch
    participant LatencyModel
    participant ExchangeProcessor
    
    Strategy->>LocalProcessor: submit_buy_order(id, price, qty)
    Note over LocalProcessor: Check order_id uniqueness
    LocalProcessor->>LocalProcessor: Create Order object<br/>req=Status::New<br/>local_timestamp=current
    LocalProcessor->>LocalToExch: request(order, reject_fn)
    LocalToExch->>LatencyModel: entry(local_ts, order)
    LatencyModel->>LocalToExch: entry_latency
    LocalToExch->>ExchangeProcessor: append(order, exch_recv_ts)
    ExchangeProcessor->>ExchangeProcessor: ack_new(order, timestamp)
    Note over ExchangeProcessor: Check crossing<br/>Check time_in_force<br/>Initialize queue position
```

**Key Implementation Points:**

1. **Order Bus**: The `OrderBus` provides the underlying transport for orders between local and exchange models [hftbacktest/src/backtest/order.rs:8-10]().
2. **Latency Application**: `LocalToExch::request` calls the `LatencyModel::entry` to determine when the order reaches the exchange. If latency is negative, the order is rejected immediately [hftbacktest/src/backtest/order.rs:143-155]().
3. **Exchange Response**: `ExchToLocal::respond` calculates the response arrival time at the local processor using `LatencyModel::response` [hftbacktest/src/backtest/order.rs:92-96]().
4. **Exchange Processing**: Exchange's `ack_new()` method validates and processes the new order. In `L3NoPartialFillExchange`, this includes checking for immediate fills against the best ask/bid [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:172-200]().

Sources: [hftbacktest/src/backtest/order.rs:71-194](), [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:172-220](), [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:314-434]()

---

## Order Modification

Orders can be modified while active in the order book.

### Queue Position Reset Behavior

Different exchange models handle queue position differently when orders are modified:

```mermaid
graph TD
    ModifyRequest["modify() called"]
    CheckExisting["Check if order exists<br/>Check req == Status::None"]
    UpdateLocal["Update local order<br/>price_tick, qty<br/>req = Status::Replaced"]
    SendToExch["Send to Exchange"]
    ExchProcess["Exchange ack_modify()"]
    
    PriceChanged{"Price<br/>Changed?"}
    QtyIncreased{"Qty<br/>Increased?"}
    
    CancelThenNew["Cancel old order<br/>Submit as new order<br/>(Reset queue position)"]
    KeepQueue["Modify in place<br/>(Keep queue position)"]
    
    ModifyRequest --> CheckExisting
    CheckExisting -->|"Valid"| UpdateLocal
    UpdateLocal --> SendToExch
    SendToExch --> ExchProcess
    
    ExchProcess --> PriceChanged
    PriceChanged -->|"Yes"| CancelThenNew
    PriceChanged -->|"No"| QtyIncreased
    QtyIncreased -->|"Yes"| CancelThenNew
    QtyIncreased -->|"No"| KeepQueue
```

**Implementation Details:**

1. **NoPartialFillExchange / PartialFillExchange**: Uses `ack_modify`. If the price changes or the quantity increases, the order is effectively canceled and re-submitted, resetting its queue position [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:468-504]().
2. **L3NoPartialFillExchange**: Direct modification through the queue model. It calls `queue_model.modify_backtest_order()` which interacts with the Level-3 market depth [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:301-322]().

Sources: [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:468-504](), [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:301-322]()

---

## Order Cancellation

### Cancellation Flow

```mermaid
sequenceDiagram
    participant Strategy
    participant LocalToExch
    participant ExchangeProcessor
    participant OrderBook
    
    Strategy->>LocalToExch: request(order with Status::Canceled)
    LocalToExch-->>ExchangeProcessor: (with latency)
    
    ExchangeProcessor->>ExchangeProcessor: ack_cancel(order, timestamp)
    ExchangeProcessor->>OrderBook: Remove order_id from maps
    Note over ExchangeProcessor: Set order.status = Status::Canceled
    
    ExchangeProcessor->>LocalToExch: respond(canceled order)
```

**Race Conditions Handled:**

1. **Order Already Filled**: If the order is filled before the cancel request arrives, the exchange responds with `req = Status::Rejected` or simply ignores the cancel if the order is no longer in the book [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:436-466]().
2. **Order Already Canceled/Expired**: The exchange returns `BacktestError::InvalidOrderStatus` if the status is already `Expired`, `Canceled`, or `Filled` [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:442-446]().

Sources: [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:436-466](), [hftbacktest/src/backtest/order.rs:115-172]()

---

## Order and Position State Synchronization

The exchange processor updates positions when orders fill:

```mermaid
graph TD
    OrderFilled["Order Filled"]
    UpdateOrder["Update Order State<br/>exec_qty, exec_price_tick<br/>status = Filled"]
    ApplyFill["State.apply_fill(order)"]
    
    UpdatePosition["Update Position<br/>position += side * exec_qty"]
    UpdateBalance["Update Balance<br/>balance -= side * cost"]
    
    SendResponse["Send order response<br/>through ExchToLocal"]
    
    OrderFilled --> UpdateOrder
    UpdateOrder --> ApplyFill
    ApplyFill --> UpdatePosition
    ApplyFill --> UpdateBalance
    UpdateOrder --> SendResponse
```

**Fill Application Logic:**
- **Exchange applies fill**: `state.apply_fill(order)` is called within the exchange processor to update the simulated account state immediately upon execution [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:190]().
- **Partial Fills**: In `PartialFillExchange`, `order.leaves_qty` is decremented and `order.exec_qty` is set to the filled amount [hftbacktest/src/backtest/proc/partialfillexchange.rs:231-235]().
- **Full Fills**: `order.leaves_qty` is set to 0.0 and status is set to `Status::Filled` [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:185-187]().

Sources: [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:165-196](), [hftbacktest/src/backtest/proc/partialfillexchange.rs:208-245]()

---

## Time-in-Force and Order Type Support

### Time-in-Force Options

| TIF | Description | NoPartialFillExchange | PartialFillExchange | L3NoPartialFillExchange |
|-----|-------------|:---------------------:|:-------------------:|:-----------------------:|
| `GTC` | Good-Till-Cancel | ✓ | ✓ | ✓ |
| `GTX` | Good-Till-Crossing (Post-Only) | ✓ | ✓ | ✓ |
| `FOK` | Fill-Or-Kill | ✓ | ✓ | ✓ |
| `IOC` | Immediate-Or-Cancel | ✓ | ✓ | ✓ |

**Behavior by Exchange Model:**

- **NoPartialFillExchange**: Supports `GTC` and `GTX`. For `GTX`, if the order price crosses the best opposite price, the order is marked `Status::Expired` [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:328-332]().
- **PartialFillExchange**: Supports `GTC`, `FOK`, `IOC`, and `GTX`. `FOK` and `IOC` are handled by checking available liquidity in the `MarketDepth` [hftbacktest/src/backtest/proc/partialfillexchange.rs:42-43]().
- **L3NoPartialFillExchange**: Supports `GTC`, `GTX`, `FOK`, and `IOC`. For `FOK` and `IOC`, if the order cannot be fully filled immediately against the best price, it is marked `Status::Expired` [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:188-216]().

Sources: [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:39-43](), [hftbacktest/src/backtest/proc/partialfillexchange.rs:39-43](), [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:33-36]()

---

## Live Trading Execution

In live trading, the `LiveBot` acts as the interface, but the actual execution is performed by a separate `Connector` process.

```mermaid
graph LR
    LiveBot["LiveBot"]
    Channel["IPC Channel<br/>(Iceoryx2)"]
    Connector["Connector Process<br/>(Binance/Bybit/etc.)"]
    Exchange["Real Exchange"]
    
    LiveBot -->|"LiveRequest::Order"| Channel
    Channel --> Connector
    Connector -->|"REST API / WebSocket"| Exchange
    Exchange -->|"Execution Report"| Connector
    Connector -->|"LiveEvent::Order"| Channel
    Channel --> LiveBot
```

- **Order Submission**: `LiveBot` sends a `LiveRequest::Order` through the IPC channel [hftbacktest/src/live/bot.rs:275-298]().
- **Event Processing**: The bot receives `LiveEvent::Order` updates from the connector and updates its internal `Instrument` state [hftbacktest/src/live/bot.rs:232-263]().
- **Latency Tracking**: `LiveBot` tracks feed and order latency based on timestamps provided in `LiveEvent` [hftbacktest/src/live/bot.rs:214-227]().

Sources: [hftbacktest/src/live/bot.rs:205-273](), [hftbacktest/src/types.rs:127-145]()

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/data_utilities.rst](docs/reference/data_utilities.rst)
- [examples/Data Preparation.ipynb](examples/Data Preparation.ipynb)
- [examples/Integrating Custom Data.ipynb](examples/Integrating Custom Data.ipynb)
- [examples/Order Latency Data.ipynb](examples/Order Latency Data.ipynb)
- [examples/bybit/btcusdt_20250926.gz](examples/bybit/btcusdt_20250926.gz)
- [examples/example_bybit.py](examples/example_bybit.py)
- [py-hftbacktest/hftbacktest/data/__init__.py](py-hftbacktest/hftbacktest/data/__init__.py)
- [py-hftbacktest/hftbacktest/data/utils/__init__.py](py-hftbacktest/hftbacktest/data/utils/__init__.py)
- [py-hftbacktest/hftbacktest/data/utils/binancefutures.py](py-hftbacktest/hftbacktest/data/utils/binancefutures.py)
- [py-hftbacktest/hftbacktest/data/utils/binancehistmktdata.py](py-hftbacktest/hftbacktest/data/utils/binancehistmktdata.py)
- [py-hftbacktest/hftbacktest/data/utils/bybit.py](py-hftbacktest/hftbacktest/data/utils/bybit.py)
- [py-hftbacktest/hftbacktest/data/utils/databento.py](py-hftbacktest/hftbacktest/data/utils/databento.py)
- [py-hftbacktest/hftbacktest/data/utils/hyperliquid.py](py-hftbacktest/hftbacktest/data/utils/hyperliquid.py)
- [py-hftbacktest/hftbacktest/data/utils/mexc.py](py-hftbacktest/hftbacktest/data/utils/mexc.py)
- [py-hftbacktest/hftbacktest/data/utils/tardis.py](py-hftbacktest/hftbacktest/data/utils/tardis.py)
- [py-hftbacktest/hftbacktest/data/validation.py](py-hftbacktest/hftbacktest/data/validation.py)

</details>



This document covers the process of preparing market data for use in HftBacktest. Raw market data from exchanges and data vendors must be converted into a standardized format that the backtesting engine can process. The system provides conversion utilities for Tardis.dev, Binance, Bybit, Hyperliquid, MEXC, and DataBento data sources, along with validation functions to ensure data quality.

The conversion process transforms raw exchange data (CSV files, WebSocket streams, JSON messages) into NumPy structured arrays with standardized event types, timestamps, and fields. These prepared data files can then be loaded into `BacktestAsset` for backtesting.

## Event Data Format

All conversion utilities transform raw market data into a standardized NumPy structured array format called `event_dtype`. This format represents individual market events with timestamps, prices, quantities, and event type flags.

### Event Structure Fields

| Field | Type | Description |
|-------|------|-------------|
| `ev` | `uint64` | Event type flags (bitfield indicating TRADE_EVENT, DEPTH_EVENT, etc.) |
| `exch_ts` | `int64` | Exchange timestamp (nanoseconds) when the event occurred on the exchange |
| `local_ts` | `int64` | Local timestamp (nanoseconds) when the event was received locally |
| `px` | `float64` | Price associated with the event |
| `qty` | `float64` | Quantity/volume associated with the event |
| `order_id` | `uint64` | Order identifier (used for Level-3 data) |
| `ival` | `int64` | Reserved integer field for custom data |
| `fval` | `float64` | Reserved float field for custom data |

Sources: [py-hftbacktest/hftbacktest/types.py:1-40]()

### Event Type Flags

The `ev` field uses bitwise flags that can be combined. For example, a trade event on the sell side would have `ev = TRADE_EVENT | SELL_EVENT`.

```mermaid
graph TB
    subgraph "Primary Event Types"
        TRADE_EVENT["TRADE_EVENT<br/>Market trade execution"]
        DEPTH_EVENT["DEPTH_EVENT<br/>Incremental book update"]
        DEPTH_SNAPSHOT["DEPTH_SNAPSHOT_EVENT<br/>Full book snapshot"]
        DEPTH_CLEAR["DEPTH_CLEAR_EVENT<br/>Clear book to price level"]
        ADD_ORDER["ADD_ORDER_EVENT<br/>L3 Order insertion"]
        CANCEL_ORDER["CANCEL_ORDER_EVENT<br/>L3 Order cancellation"]
    end
    
    subgraph "Side Flags"
        BUY_EVENT["BUY_EVENT<br/>Bid side / Buy side"]
        SELL_EVENT["SELL_EVENT<br/>Ask side / Sell side"]
    end
    
    subgraph "Processing Flags"
        EXCH_EVENT["EXCH_EVENT<br/>Processed on exchange timeline"]
        LOCAL_EVENT["LOCAL_EVENT<br/>Processed on local timeline"]
    end
    
    DEPTH_EVENT --> BUY_EVENT
    DEPTH_EVENT --> SELL_EVENT
    TRADE_EVENT --> BUY_EVENT
    TRADE_EVENT --> SELL_EVENT
```

**Diagram: Event Type Flags and Combinations**

Sources: [py-hftbacktest/hftbacktest/data/utils/tardis.py:12-20](), [py-hftbacktest/hftbacktest/data/utils/databento.py:9-19]()

## Tardis.dev Data Conversion

Tardis.dev provides professional-grade historical market data. The conversion utilities handle trades, incremental order book updates, and book ticker (BBO) data.

### Standard Conversion: `convert()`

The `convert()` function processes Tardis CSV files. Trade files should be input before depth files to prevent double-counting of queue positions when a trade causes a depth update.

**Function Signature:**
```python
def convert(
    input_files: List[str],
    output_filename: Optional[str] = None,
    buffer_size: int = 100_000_000,
    ss_buffer_size: int = 1_000_000,
    base_latency: float = 0,
    snapshot_mode: Literal['process', 'ignore_sod', 'ignore'] = 'process',
) -> NDArray
```

Sources: [py-hftbacktest/hftbacktest/data/utils/tardis.py:56-96]()

### Fused Conversion: `convert_fuse()`

Combines multiple data streams (trades, depth, and book ticker) into a unified high-frequency feed using `FuseMarketDepth`.

```mermaid
graph TB
    subgraph "Input_Files"
        T["Trades CSV"]
        D["Incremental Depth CSV"]
        B["Book Ticker CSV"]
    end
    
    subgraph "Logic_Entities"
        F["_Fuse class"]
        FMD["FuseMarketDepth (Rust binding)"]
    end
    
    T --> F
    D --> F
    B --> F
    F --> FMD
    FMD -->|"fused_events"| Output["Combined NDArray"]
```

**Diagram: Tardis Fusion Logic**

Sources: [py-hftbacktest/hftbacktest/data/utils/tardis.py:330-419](), [py-hftbacktest/hftbacktest/data/utils/tardis.py:477-645]()

## Binance Data Conversion

### Binance Futures Live Stream: `binancefutures.convert()`

Processes recorded WebSocket streams. It extracts the 'T' transaction time for accurate latency modeling, rather than the 'E' event sending time.

**Supported Event Types:**
- `depthUpdate`: Mapped to `DEPTH_EVENT`.
- `trade`: Mapped to `TRADE_EVENT`.
- `markPriceUpdate`: Mapped to custom IDs 100-102 (enabled via `opt='m'`).
- `bookTicker`: Mapped to custom IDs 103-104 (enabled via `opt='t'`).

Sources: [py-hftbacktest/hftbacktest/data/utils/binancefutures.py:20-297]()

## Bybit Data Conversion

Bybit conversion supports fusing multiple depth levels (e.g., Level 1 BBO and Level 50 depth) into a single market depth representation.

### Fused Conversion: `bybit.convert_fused()`

This function uses a `_Fuse` wrapper around `FuseMarketDepth` to process "snapshot" and "delta" message types from Bybit's V5 API.

```python
# Example Usage
data = bybit.convert_fused(
    input_filename="btcusdt_20250926.gz",
    tick_size=0.1,
    lot_size=0.001
)
```

Sources: [py-hftbacktest/hftbacktest/data/utils/bybit.py:111-239](), [examples/example_bybit.py:24-32]()

## Hyperliquid and MEXC Conversion

These utilities handle raw JSON stream recordings from Hyperliquid and MEXC Spot.

### Hyperliquid: `hyperliquid.convert()`
Uses `DiffOrderBookSnapshot` to reconstruct the order book from incremental updates and trades. It maps Hyperliquid's `l2Book` and `trades` channels to HftBacktest events.

Sources: [py-hftbacktest/hftbacktest/data/utils/hyperliquid.py:23-33]()

### MEXC: `mexc.convert()`
Processes `spot@public.increase.depth.v3.api` (deltas) and `spot@public.limit.depth.v3.api` (snapshots) streams.

Sources: [py-hftbacktest/hftbacktest/data/utils/mexc.py:17-50]()

## DataBento L3 Conversion

The `databento.convert()` utility processes Market-By-Order (MBO) data from DataBento's DBN format.

**Key Features:**
- Supports `ADD_ORDER_EVENT`, `CANCEL_ORDER_EVENT`, `MODIFY_ORDER_EVENT`, and `FILL_EVENT`.
- Adjusts timestamps for Start-of-Day (SOD) snapshots to ensure correct price-time priority.
- Automatically invokes `correct_local_timestamp` and `correct_event_order`.

Sources: [py-hftbacktest/hftbacktest/data/utils/databento.py:22-127]()

## Data Validation and Correction

After conversion, data is passed through validation and correction routines to ensure it is ready for the backtesting engine.

### Timestamp Correction: `correct_local_timestamp()`
Adjusts local timestamps if feed latency is negative (due to clock skew between exchange and local machine).
`adjusted_local_timestamp = local_timestamp + min(feed_latency, 0) + base_latency`.

Sources: [py-hftbacktest/hftbacktest/data/validation.py:16-50]()

### Event Order Correction: `correct_event_order()`
Splits rows into separate exchange and local events to handle cases where exchange timestamps are reversed. It ensures that events are processed in the correct order for both the exchange matching engine and the local strategy.

```mermaid
graph LR
    Input["Raw Converted Data"]
    SortExch["np.argsort(exch_ts)"]
    SortLocal["np.argsort(local_ts)"]
    Correction["correct_event_order()"]
    Validation["validate_event_order()"]
    
    Input --> SortExch
    Input --> SortLocal
    SortExch --> Correction
    SortLocal --> Correction
    Correction --> Validation
```

**Diagram: Post-Conversion Correction Pipeline**

Sources: [py-hftbacktest/hftbacktest/data/validation.py:54-136](), [py-hftbacktest/hftbacktest/data/validation.py:139-153]()

---

# Page: Performance Analysis

# Performance Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/backtester.rst](docs/reference/backtester.rst)
- [docs/reference/initialization.rst](docs/reference/initialization.rst)
- [docs/reference/stats.rst](docs/reference/stats.rst)
- [docs/requirements.txt](docs/requirements.txt)
- [hftbacktest/src/backtest/recorder.rs](hftbacktest/src/backtest/recorder.rs)
- [hftbacktest/src/live/recorder.rs](hftbacktest/src/live/recorder.rs)
- [py-hftbacktest/README.md](py-hftbacktest/README.md)
- [py-hftbacktest/hftbacktest/intrinsic.py](py-hftbacktest/hftbacktest/intrinsic.py)
- [py-hftbacktest/hftbacktest/recorder.py](py-hftbacktest/hftbacktest/recorder.py)
- [py-hftbacktest/hftbacktest/state.py](py-hftbacktest/hftbacktest/state.py)
- [py-hftbacktest/hftbacktest/stats/metrics.py](py-hftbacktest/hftbacktest/stats/metrics.py)
- [py-hftbacktest/hftbacktest/stats/stats.py](py-hftbacktest/hftbacktest/stats/stats.py)
- [py-hftbacktest/hftbacktest/stats/utils.py](py-hftbacktest/hftbacktest/stats/utils.py)
- [py-hftbacktest/rustfmt.toml](py-hftbacktest/rustfmt.toml)
- [py-hftbacktest/src/order.rs](py-hftbacktest/src/order.rs)

</details>



This document covers the performance analysis system in `hftbacktest`, which provides comprehensive recording, statistical analysis, and visualization capabilities for evaluating trading strategy performance. The system captures strategy state values during backtesting execution and computes various financial metrics to assess strategy effectiveness.

## Recording System

The performance analysis begins with data recording during strategy execution. The `Recorder` implementations capture state snapshots, which are then saved to disk and analyzed using the stats module.

### Core Entities and Flow

```mermaid
graph TB
    subgraph "Execution Layer"
        BOT_TRAIT["Bot<MD> Trait"]
        STATE_VALS["StateValues"]
        HBT_INST["Backtest / LiveBot"]
    end
    
    subgraph "Recording Layer"
        REC_TRAIT["Recorder Trait"]
        BT_REC["BacktestRecorder (Rust)"]
        LOG_REC["LoggingRecorder (Rust)"]
        PY_REC["Recorder (Python/Numba)"]
    end
    
    subgraph "Persistence"
        TO_NPZ["to_npz()"]
        TO_CSV["to_csv()"]
        NPZ_FILE["*.npz (NumPy)"]
    end
    
    HBT_INST -- "implements" --> BOT_TRAIT
    HBT_INST -- "provides" --> STATE_VALS
    BT_REC -- "record(hbt)" --> HBT_INST
    PY_REC -- "record(hbt)" --> HBT_INST
    
    BT_REC -- "saves to" --> TO_NPZ
    BT_REC -- "saves to" --> TO_CSV
    PY_REC -- "saves to" --> TO_NPZ
    TO_NPZ --> NPZ_FILE
```
Sources: [hftbacktest/src/backtest/recorder.rs:33-64](), [py-hftbacktest/hftbacktest/recorder.py:11-37](), [hftbacktest/src/live/recorder.rs:12-58]()

### Implementation Details

The system provides three primary recorder implementations:

1.  **`BacktestRecorder` (Rust)**: High-performance recorder for Rust-based backtests. It stores `Record` structs in memory and supports exporting to `.csv` or compressed `.npz` files. [hftbacktest/src/backtest/recorder.rs:33-141]()
2.  **`Recorder` (Python)**: A Numba-jitted class (`Recorder_`) designed for Python strategies. It uses a pre-allocated NumPy array to store snapshots without incurring Python overhead during the strategy loop. [py-hftbacktest/hftbacktest/recorder.py:11-49]()
3.  **`LoggingRecorder` (Live)**: Used in live trading to log state changes (position, balance, price) to the console/log file whenever an update occurs. [hftbacktest/src/live/recorder.rs:12-58]()

### Recorded State Fields
The `Record` struct (Rust) and `record_dtype` (Python) capture the following fields at every `record()` call:

| Field | Type | Description |
|-------|------|-------------|
| `timestamp` | `i64` | Event timestamp in nanoseconds |
| `price` | `f64` | Mid-price ( (Best Bid + Best Ask) / 2 ) |
| `position` | `f64` | Current open position [py-hftbacktest/hftbacktest/state.py:17-21]() |
| `balance` | `f64` | Current cash balance [py-hftbacktest/hftbacktest/state.py:24-28]() |
| `fee` | `f64` | Accumulated trading fees [py-hftbacktest/hftbacktest/state.py:31-35]() |
| `num_trades`| `i64` | Total count of executed trades [py-hftbacktest/hftbacktest/state.py:38-42]() |
| `trading_volume`| `f64` | Total quantity traded [py-hftbacktest/hftbacktest/state.py:45-49]() |
| `trading_value` | `f64` | Total value traded in quote currency [py-hftbacktest/hftbacktest/state.py:52-56]() |

Sources: [hftbacktest/src/backtest/recorder.rs:18-27](), [py-hftbacktest/hftbacktest/recorder.py:25-32]()

## Data Processing Pipeline

Once the backtest is complete and data is saved to an `.npz` file, the Python `stats` module is used to process and analyze the results.

```mermaid
graph LR
    subgraph "Raw Input"
        NPZ["NPZ Archive"]
        ARRAY["Structured Array"]
    end
    
    subgraph "Object Mapping"
        LAR["LinearAssetRecord"]
        IAR["InverseAssetRecord"]
    end
    
    subgraph "Processing Steps"
        PREPARE["prepare(): Calc Equity"]
        RESAMPLE["resample(): Time Alignment"]
        PARTITION["monthly/daily(): Splits"]
    end
    
    subgraph "Analysis"
        STATS_OBJ["Stats Object"]
        METRICS["compute_metrics()"]
    end
    
    NPZ -- "load" --> ARRAY
    ARRAY -- "wrap" --> LAR
    ARRAY -- "wrap" --> IAR
    LAR -- "pipe" --> PREPARE
    IAR -- "pipe" --> PREPARE
    PREPARE --> RESAMPLE
    RESAMPLE --> PARTITION
    PARTITION --> STATS_OBJ
    STATS_OBJ -- "calls" --> METRICS
```
Sources: [py-hftbacktest/hftbacktest/stats/stats.py:47-66](), [py-hftbacktest/hftbacktest/stats/stats.py:275-300]()

### Asset Type Logic
The system differentiates between Linear and Inverse assets to correctly calculate equity:

*   **`LinearAssetRecord`**: Equity is calculated as `balance + position * price * contract_size`. [py-hftbacktest/hftbacktest/stats/stats.py:428-433]()
*   **`InverseAssetRecord`**: Equity is calculated as `-balance - position / price * contract_size`. [py-hftbacktest/hftbacktest/stats/stats.py:451-456]()

## Metrics System

The metrics system uses a pluggable architecture where each metric is a class inheriting from `Metric`. [py-hftbacktest/hftbacktest/stats/metrics.py:10-14]()

### Key Metrics Implementations

| Metric Class | Logic |
|--------------|-------|
| `SR` | Sharpe Ratio. Annualized using `sqrt(samples_per_day * trading_days_per_year)`. [py-hftbacktest/hftbacktest/stats/metrics.py:91-102]() |
| `Sortino` | Sortino Ratio. Uses downside deviation (minimum of 0 and PnL). [py-hftbacktest/hftbacktest/stats/metrics.py:105-130]() |
| `MaxDrawdown`| Maximum peak-to-trough decline in equity. [py-hftbacktest/hftbacktest/stats/metrics.py:170-189]() |
| `Ret` | Total PnL (Equity change) optionally divided by `book_size`. [py-hftbacktest/hftbacktest/stats/metrics.py:28-49]() |
| `DailyTradingValue`| Average trading value per day (Turnover). [py-hftbacktest/hftbacktest/stats/metrics.py:255-267]() |

### Metric Computation Logic
The `compute_metrics` function dynamically instantiates metric classes and passes a shared `context` dictionary, allowing metrics to build upon previous calculations (e.g., `ReturnOverMDD` uses `Return` and `MaxDrawdown`). [py-hftbacktest/hftbacktest/stats/stats.py:23-44](), [py-hftbacktest/hftbacktest/stats/metrics.py:133-149]()

## Visualization

The `Stats` class provides two backends for visualizing equity and positions:

1.  **Matplotlib**: Static charts suitable for reports. [py-hftbacktest/hftbacktest/stats/stats.py:182-247]()
2.  **HoloViews**: Interactive charts with tooltips and zooming. [py-hftbacktest/hftbacktest/stats/stats.py:99-180]()

### Plot Components
*   **Equity Curve**: Plots `equity_wo_fee - fee` vs `equity_wo_fee` to visualize the impact of trading costs. [py-hftbacktest/hftbacktest/stats/stats.py:105-106]()
*   **Position vs Price**: A dual-axis plot showing the strategy's inventory levels relative to the asset's mid-price. [py-hftbacktest/hftbacktest/stats/stats.py:177-178]()

**Example Usage:**
```python
import numpy as np
from hftbacktest.stats import LinearAssetRecord

data = np.load('results.npz')['0']
stats = (
    LinearAssetRecord(data)
    .resample('1s')
    .daily()
    .stats(book_size=100000)
)
stats.summary()
stats.plot(backend='holoviews')
```
Sources: [py-hftbacktest/hftbacktest/stats/stats.py:47-65]()

---

# Page: Python Interface

# Python Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [py-hftbacktest/hftbacktest/__init__.py](py-hftbacktest/hftbacktest/__init__.py)
- [py-hftbacktest/hftbacktest/binding.py](py-hftbacktest/hftbacktest/binding.py)
- [py-hftbacktest/pyproject.toml](py-hftbacktest/pyproject.toml)
- [py-hftbacktest/src/depth.rs](py-hftbacktest/src/depth.rs)
- [py-hftbacktest/src/fuse.rs](py-hftbacktest/src/fuse.rs)

</details>



## Purpose and Scope

This page provides an overview of the Python interface to HftBacktest, explaining how Python code interacts with the Rust core engine, the module structure, configuration objects, and builder functions. The Python interface is designed to provide a user-friendly configuration layer while enabling high-performance strategy execution through Numba JIT compilation.

For detailed information on specific topics, see:
- Getting started with example strategies: [Getting Started](#3.1)
- FFI implementation and ctypes bindings: [Python-Rust Integration](#3.2)
- Complete strategy API method reference: [Bot API Reference](#3.3)
- Market depth access patterns: [Market Depth API](#3.4)
- Data conversion and preprocessing: [Data Utilities](#3.5)

For general backtesting concepts and engine architecture, see [Backtesting](#2). For live trading deployment, see [Live Trading](#4).

## Module Structure

The `hftbacktest` Python package is organized into several modules that provide different aspects of functionality. The main entry point is `hftbacktest.__init__`, which re-exports key components from submodules and the Rust extension.

### Core Modules

| Module | Purpose | Key Components |
|--------|---------|----------------|
| `hftbacktest` | Main entry point and public API | `BacktestAsset`, `HashMapMarketDepthBacktest`, `ROIVectorMarketDepthBacktest` |
| `hftbacktest._hftbacktest` | Rust extension module (PyO3) | `build_hashmap_backtest`, `build_roivec_backtest`, `BacktestAsset_`, `LiveInstrument` |
| `hftbacktest.binding` | Numba-compatible wrapper classes | `HashMapMarketDepthBacktest_`, `ROIVectorMarketDepthBacktest_`, `event_dtype` |
| `hftbacktest.order` | Order-related constants | `BUY`, `SELL`, `GTC`, `GTX`, `LIMIT`, `MARKET`, `NEW`, `FILLED`, `CANCELED` |
| `hftbacktest.types` | Event type bit flags | `DEPTH_EVENT`, `TRADE_EVENT`, `EXCH_EVENT`, `LOCAL_EVENT`, `ALL_ASSETS` |
| `hftbacktest.recorder` | Performance tracking utilities | `Recorder` class |

The package conditionally imports live trading features when the `live` feature flag is enabled during compilation [py-hftbacktest/hftbacktest/__init__.py:51-64]().

### Python-Rust Module Hierarchy

```mermaid
graph TB
    subgraph "User_Code"
        NOTEBOOKS["Jupyter_Notebooks"]
        SCRIPTS["Python_Scripts"]
        STRATEGY["@njit_Strategy_Functions"]
    end
    
    subgraph "hftbacktest_Package"
        INIT["__init__.py<br/>Public_API"]
        BINDING["binding.py<br/>Numba_Wrappers"]
        ORDER["order.py<br/>Constants"]
        TYPES["types.py<br/>Event_Flags"]
        RECORDER["recorder.py<br/>Analytics"]
    end
    
    subgraph "Rust_Extension_(_hftbacktest)"
        BUILD_HM["build_hashmap_backtest"]
        BUILD_ROI["build_roivec_backtest"]
        BUILD_HM_LIVE["build_hashmap_livebot"]
        BUILD_ROI_LIVE["build_roivec_livebot"]
        BA_RUST["BacktestAsset_"]
        LI_RUST["LiveInstrument"]
    end
    
    subgraph "Rust_Core_(hftbacktest_crate)"
        BACKTEST["Backtest<Asset>"]
        LIVEBOT["LiveBot<Instrument>"]
    end
    
    NOTEBOOKS --> INIT
    SCRIPTS --> INIT
    STRATEGY --> BINDING
    
    INIT --> BA_RUST
    INIT --> LI_RUST
    INIT --> BUILD_HM
    INIT --> BUILD_ROI
    INIT --> BINDING
    INIT --> ORDER
    INIT --> TYPES
    
    BA_RUST --> BUILD_HM
    BA_RUST --> BUILD_ROI
    LI_RUST --> BUILD_HM_LIVE
    LI_RUST --> BUILD_ROI_LIVE
    
    BUILD_HM --> BACKTEST
    BUILD_ROI --> BACKTEST
    BUILD_HM_LIVE --> LIVEBOT
    BUILD_ROI_LIVE --> LIVEBOT
    
    BINDING --> BACKTEST
    BINDING --> LIVEBOT
```

Sources: [py-hftbacktest/hftbacktest/__init__.py:1-236](), [py-hftbacktest/hftbacktest/binding.py:1-31]()

## Configuration Objects

### BacktestAsset

The `BacktestAsset` class is the primary configuration object for backtesting. It extends the Rust `BacktestAsset_` class with Python-friendly methods for data handling [py-hftbacktest/hftbacktest/__init__.py:118-187]().

#### Key Configuration Methods

| Method | Arguments | Purpose |
|--------|-----------|---------|
| `data()` | `str | List[str] | EVENT_ARRAY | List[EVENT_ARRAY]` | Sets feed data from `.npz` files or NumPy arrays |
| `add_data()` | `EVENT_ARRAY` | Adds a NumPy array to data sources |
| `add_file()` | `str` | Adds a file path to data sources |
| `intp_order_latency()` | `str | NDArray | List[str], latency_offset: int` | Configures interpolated order latency model |
| `initial_snapshot()` | `str | np.ndarray` | Sets initial market depth snapshot |

The class supports method chaining for fluent configuration:

```python
asset = BacktestAsset() \
    .data(['file1.npz', 'file2.npz']) \
    .intp_order_latency('latency.npz', latency_offset=1000) \
    .initial_snapshot('snapshot.npz')
```

#### Data Handling Implementation

The `data()` method accepts multiple input types and delegates to appropriate internal methods [py-hftbacktest/hftbacktest/__init__.py:123-145]():

- **String**: Calls `add_file()` to load from `.npz` file.
- **NumPy array**: Calls `add_data()` which uses `_add_data_ndarray()` to pass the array's ctypes data pointer and length to Rust [py-hftbacktest/hftbacktest/__init__.py:119-121]().
- **List**: Iterates and handles each element based on its type.

The `intp_order_latency()` method similarly handles both file paths and NumPy arrays, passing raw pointers to the Rust core when arrays are provided [py-hftbacktest/hftbacktest/__init__.py:147-171]().

### LiveInstrument

The `LiveInstrument` class (imported from `_hftbacktest`) is the live trading equivalent of `BacktestAsset`. It configures instruments for real-time trading without requiring historical data files [py-hftbacktest/hftbacktest/__init__.py:10](). For complete details, see [Live Trading](#4).

Sources: [py-hftbacktest/hftbacktest/__init__.py:118-187](), [py-hftbacktest/hftbacktest/__init__.py:6-11]()

## Builder Functions

Builder functions construct backtest or live bot instances from configuration objects. They return Numba-compatible wrappers that can be used inside `@njit`-decorated strategy functions.

### Builder Function Workflow

```mermaid
graph LR
    subgraph "Configuration_(Normal_Python)"
        BA1["BacktestAsset<br/>asset1"]
        BA2["BacktestAsset<br/>asset2"]
        LIST["assets_=_&#91;asset1,_asset2&#93;"]
    end
    
    subgraph "Builder_Functions"
        HM_FUNC["HashMapMarketDepthBacktest(assets)"]
        ROI_FUNC["ROIVectorMarketDepthBacktest(assets)"]
    end
    
    subgraph "Rust_Extension_FFI"
        BUILD_HM["build_hashmap_backtest()"]
        BUILD_ROI["build_roivec_backtest()"]
        PTR["ptr:_usize<br/>(opaque_pointer)"]
    end
    
    subgraph "Numba_Wrapper"
        HM_WRAP["HashMapMarketDepthBacktest_<br/>(ptr)"]
        ROI_WRAP["ROIVectorMarketDepthBacktest_<br/>(ptr)"]
    end
    
    subgraph "Strategy_Execution"
        NJIT["@njit<br/>def_strategy(hbt)"]
        METHODS["hbt.elapse()<br/>hbt.submit_order()<br/>hbt.depth()"]
    end
    
    BA1 --> LIST
    BA2 --> LIST
    LIST --> HM_FUNC
    LIST --> ROI_FUNC
    
    HM_FUNC --> BUILD_HM
    ROI_FUNC --> BUILD_ROI
    
    BUILD_HM --> PTR
    BUILD_ROI --> PTR
    
    PTR --> HM_WRAP
    PTR --> ROI_WRAP
    
    HM_WRAP --> NJIT
    ROI_WRAP --> NJIT
    
    NJIT --> METHODS
```

Sources: [py-hftbacktest/hftbacktest/__init__.py:189-218]()

### Backtesting Builders

**`HashMapMarketDepthBacktest(assets: List[BacktestAsset])`** [py-hftbacktest/hftbacktest/__init__.py:189-202]()

Constructs a backtest instance using `HashMapMarketDepth` for all assets. This depth implementation provides general-purpose storage suitable for most use cases.

**`ROIVectorMarketDepthBacktest(assets: List[BacktestAsset])`** [py-hftbacktest/hftbacktest/__init__.py:205-218]()

Constructs a backtest instance using `ROIVectorMarketDepth` for all assets. This depth implementation is optimized for strategies operating within a specific price range of interest (ROI), providing O(1) access within the configured bounds.

### Live Trading Builders

When the `live` feature is enabled during compilation, additional builder functions are available [py-hftbacktest/hftbacktest/__init__.py:51-64]():

**`ROIVectorMarketDepthLiveBot(assets: List[LiveInstrument])`** [py-hftbacktest/hftbacktest/__init__.py:222-235]()

Constructs a live bot instance using `ROIVectorMarketDepth`. The bot communicates with a connector process via Iceoryx2 IPC.

Sources: [py-hftbacktest/hftbacktest/__init__.py:51-64](), [py-hftbacktest/hftbacktest/__init__.py:189-235]()

## Constants and Types

### Order Constants

The package exports constants for order configuration imported from `hftbacktest.order` [py-hftbacktest/hftbacktest/__init__.py:20-32]():

| Category | Constants | Description |
|----------|-----------|-------------|
| **Side** | `BUY`, `SELL` | Order side (1, 2) |
| **Status** | `NONE`, `NEW`, `EXPIRED`, `FILLED`, `CANCELED` | Order status codes |
| **Time-In-Force** | `GTC`, `GTX` | Good-Till-Cancel, Good-Till-Crossing |
| **Order Type** | `LIMIT`, `MARKET` | Limit order vs market order |

### Event Type Flags

The `hftbacktest.types` module exports bit flags for identifying event types [py-hftbacktest/hftbacktest/__init__.py:34-50]():

| Event Flag | Purpose |
|------------|---------|
| `DEPTH_EVENT` | Market depth update (L2) |
| `TRADE_EVENT` | Trade execution occurred |
| `DEPTH_CLEAR_EVENT` | Clear all depth levels |
| `DEPTH_SNAPSHOT_EVENT` | Full order book snapshot |
| `DEPTH_BBO_EVENT` | Best bid/offer update (L1) |
| `ADD_ORDER_EVENT` | Add order to book (L3) |
| `CANCEL_ORDER_EVENT` | Cancel order from book (L3) |
| `MODIFY_ORDER_EVENT` | Modify existing order (L3) |
| `FILL_EVENT` | Order fill notification |
| `EXCH_EVENT` | Event at exchange |
| `LOCAL_EVENT` | Event at local processor |
| `BUY_EVENT` | Buy side event |
| `SELL_EVENT` | Sell side event |

### Event Data Type

The `event_dtype` NumPy structured data type defines the standardized format for all market events [py-hftbacktest/hftbacktest/binding.py:30]().

```python
event_dtype = np.dtype([
    ('ev', 'u8'),        # Event flags (64-bit unsigned)
    ('exch_ts', 'i8'),   # Exchange timestamp (nanoseconds)
    ('local_ts', 'i8'),  # Local receipt timestamp (nanoseconds)
    ('px', 'f8'),        # Price (float64)
    ('qty', 'f8')        # Quantity (float64)
])
```

Sources: [py-hftbacktest/hftbacktest/__init__.py:20-50](), [py-hftbacktest/hftbacktest/binding.py:30]()

## Python-Rust Wrapper Pattern

The Python interface employs a three-layer wrapper pattern to bridge Python configuration code and Numba-compiled strategies with the Rust core engine.

### Three-Layer Architecture

```mermaid
graph TB
    subgraph "Layer_1:_Configuration_(Normal_Python)"
        PY_CONFIG["BacktestAsset"]
        PY_METHODS["Method_Chaining:<br/>.data()<br/>.tick_size()<br/>.lot_size()"]
    end
    
    subgraph "Layer_2:_FFI_Boundary_(PyO3)"
        BUILDER["build_hashmap_backtest(assets)"]
        RUST_CONFIG["BacktestAsset_struct<br/>(Rust_side)"]
        RUST_ENGINE["Backtest&lt;Asset&gt;_struct"]
        PTR["usize_pointer"]
    end
    
    subgraph "Layer_3:_Execution_(Numba_+_ctypes)"
        NUMBA_WRAPPER["HashMapMarketDepthBacktest_"]
        NUMBA_METHODS["Bot_trait_methods_via_ctypes:<br/>hashmapdepth_best_bid<br/>hashmapdepth_snapshot"]
    end
    
    subgraph "Strategy_Code_(@njit)"
        STRATEGY["def_strategy(hbt)"]
        CALLS["hbt.elapse(10_000_000)<br/>hbt.submit_order()<br/>hbt.best_bid"]
    end
    
    PY_CONFIG --> PY_METHODS
    PY_METHODS --> BUILDER
    
    BUILDER --> RUST_CONFIG
    RUST_CONFIG --> RUST_ENGINE
    RUST_ENGINE --> PTR
    
    PTR --> NUMBA_WRAPPER
    NUMBA_WRAPPER --> NUMBA_METHODS
    
    NUMBA_METHODS --> STRATEGY
    STRATEGY --> CALLS
```

Sources: [py-hftbacktest/hftbacktest/__init__.py:118-218](), [py-hftbacktest/hftbacktest/binding.py:85-185]()

### Layer Responsibilities

**Layer 1 - Configuration**: Python classes like `BacktestAsset` extend Rust structs with Python-friendly methods. They handle multiple input types and convert them to formats the FFI layer can consume [py-hftbacktest/hftbacktest/__init__.py:118-187]().

**Layer 2 - FFI Boundary**: Builder functions are Rust functions exposed via PyO3. They consume Python configuration objects, construct the Rust engine on the heap, and return an opaque pointer [py-hftbacktest/hftbacktest/__init__.py:201]().

**Layer 3 - Execution**: Numba-compatible wrapper classes (e.g., `HashMapMarketDepth_`) store the opaque pointer and expose Bot trait methods via `ctypes` function pointers [py-hftbacktest/hftbacktest/binding.py:85-185](). These wrappers can be used inside `@njit` functions because they only contain primitive types and pointers.

### Type Hints vs Runtime Classes

The package uses separate type hint classes for IDE support [py-hftbacktest/hftbacktest/__init__.py:12-19]():
- `HashMapMarketDepthBacktest_`: The actual `jitclass` used at runtime [py-hftbacktest/hftbacktest/binding.py:185]().
- `HashMapMarketDepthBacktest`: The type hint exported for user code [py-hftbacktest/hftbacktest/__init__.py:191]().

Sources: [py-hftbacktest/hftbacktest/__init__.py:12-19](), [py-hftbacktest/hftbacktest/binding.py:85-185]()

## Numba Integration

The entire bot interface is designed for use within Numba's `@njit` (no-python mode) compilation.

### Numba Compatibility Requirements

```mermaid
graph TB
    subgraph "Normal_Python_(Configuration)"
        NORMAL["BacktestAsset_configuration<br/>List_creation<br/>File_I/O"]
    end
    
    subgraph "Numba_@njit_Boundary"
        TRANSITION["Builder_function_call<br/>Returns_pointer-based_wrapper"]
    end
    
    subgraph "Numba-Compiled_Code"
        TYPES["Allowed_Types:<br/>-Primitives<br/>-NumPy_arrays<br/>-ctypes_pointers"]
        NO_PYTHON["Restrictions:<br/>-No_Python_objects<br/>-Static_typing_only"]
        FPTR["FFI_via_ctypes:<br/>-Function_pointers<br/>-Primitive_returns"]
    end
    
    subgraph "Rust_Core_(Native_Code)"
        RUST["Bot_trait_implementation<br/>Direct_memory_access"]
    end
    
    NORMAL --> TRANSITION
    TRANSITION --> TYPES
    TYPES --> FPTR
    NO_PYTHON --> FPTR
    FPTR --> RUST
```

### Design Principles

1. **No Python Objects in @njit**: Wrapper classes contain only primitive types (pointer) and `ctypes` function pointers.
2. **Static Function Signatures**: Bot methods have fixed signatures with primitive types or NumPy arrays.
3. **Zero-Copy Data Transfer**: NumPy arrays are passed by pointer to Rust. Market depth snapshots are returned as `numba.carray` views into Rust-managed memory [py-hftbacktest/hftbacktest/binding.py:171-179]().
4. **GIL-Free Execution**: Numba-compiled code calling Rust functions can release the Python GIL for parallel execution.

For detailed information on the FFI implementation and ctypes bindings, see [Python-Rust Integration](#3.2).

Sources: [py-hftbacktest/hftbacktest/binding.py:1-185](), [py-hftbacktest/hftbacktest/__init__.py:189-218]()

## Package Metadata and Dependencies

### Python Dependencies

The package dependencies are specified in [py-hftbacktest/pyproject.toml:13-19]():

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `numpy` | >=2.0, <2.3 | Array operations, `event_dtype` definition |
| `numba` | ~= 0.61 | JIT compilation of strategy functions |
| `polars` | Latest | Data manipulation in utility functions |
| `matplotlib` | Latest | Plotting backtest results |
| `holoviews` | Latest | Interactive visualization |

### Build System Configuration

The package uses Maturin for building the Python extension [py-hftbacktest/pyproject.toml:1-3](). The module name for the Rust extension is `hftbacktest._hftbacktest` [py-hftbacktest/pyproject.toml:49]().

### Version Management

The package version is maintained in multiple locations:
- [py-hftbacktest/pyproject.toml:11](): `version = "2.4.4"`
- [py-hftbacktest/hftbacktest/__init__.py:115](): `__version__ = '2.4.4'`

Current version: **2.4.4**

Sources: [py-hftbacktest/pyproject.toml:1-50](), [py-hftbacktest/hftbacktest/__init__.py:115]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/data.rst](docs/data.rst)
- [docs/jit_compilation_overhead.rst](docs/jit_compilation_overhead.rst)
- [docs/latency_models.rst](docs/latency_models.rst)
- [examples/GLFT Market Making Model and Grid Trading.ipynb](examples/GLFT Market Making Model and Grid Trading.ipynb)
- [examples/Getting Started.ipynb](examples/Getting Started.ipynb)
- [examples/High-Frequency Grid Trading.ipynb](examples/High-Frequency Grid Trading.ipynb)
- [examples/Impact of Order Latency.ipynb](examples/Impact of Order Latency.ipynb)
- [examples/Making Multiple Markets.ipynb](examples/Making Multiple Markets.ipynb)
- [examples/Working with Market Depth and Trades.ipynb](examples/Working with Market Depth and Trades.ipynb)
- [py-hftbacktest/hftbacktest/__init__.py](py-hftbacktest/hftbacktest/__init__.py)
- [py-hftbacktest/pyproject.toml](py-hftbacktest/pyproject.toml)

</details>



This page provides a quick start guide to using HftBacktest from Python. You will learn how to install the library, configure a basic backtest, write a simple market making strategy, and run your first simulation. 

For detailed API documentation of Bot methods, see [Bot API Reference](#3.3). For information about data preparation and conversion utilities, see [Data Preparation](#2.10) and [Data Utilities](#3.5). For advanced topics like custom latency models and queue position simulation, see sections under [Backtesting](#2).

## Installation

HftBacktest requires Python 3.11 or later. Install the library using pip:

```bash
pip install hftbacktest
```

To verify the installation, check the version:

```python
import hftbacktest
print(hftbacktest.__version__)
```

The library will install pre-compiled binary wheels for common platforms (Linux, macOS, Windows on x86_64 and ARM64). If a binary wheel is not available for your platform, pip will attempt to build from source, which requires Rust to be installed. The build system is based on `maturin`.

Sources: [py-hftbacktest/pyproject.toml:1-19](), [py-hftbacktest/hftbacktest/__init__.py:115-115]()

## Basic Workflow

The typical workflow for backtesting a strategy in HftBacktest follows these steps:

```mermaid
graph LR
    A["Prepare Market Data<br/>(NPZ files)"]
    B["Configure BacktestAsset<br/>(data, models, params)"]
    C["Build Backtest Instance<br/>HashMapMarketDepthBacktest<br/>or ROIVectorMarketDepthBacktest"]
    D["Define Strategy Function<br/>(@njit decorated)"]
    E["Run Backtest<br/>(pass bot to strategy)"]
    F["Analyze Results<br/>(Recorder, metrics)"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

**Key Steps:**

| Step | Purpose | Main Components |
|------|---------|-----------------|
| **Data Preparation** | Convert raw exchange data to HftBacktest format | `tardis.convert()`, `binancefutures.convert()` |
| **Asset Configuration** | Define backtesting parameters and data sources | `BacktestAsset` class |
| **Build Backtest** | Instantiate the backtesting engine with configured assets | `HashMapMarketDepthBacktest()`, `ROIVectorMarketDepthBacktest()` |
| **Strategy Definition** | Write trading logic as a Numba JIT-compiled function | `@njit` decorator, Bot interface methods |
| **Execution** | Run the simulation by calling the strategy function | Strategy function invocation |
| **Analysis** | Examine performance metrics and trade statistics | `Recorder` class, `LinearAssetRecord` |

Sources: [examples/Getting Started.ipynb:25-120](), [py-hftbacktest/hftbacktest/__init__.py:118-218]()

## Core Components

### BacktestAsset Configuration

The `BacktestAsset` class configures a single tradable asset for backtesting. It supports lazy loading of data files in `.npz` or `.npy` format.

```mermaid
graph TB
    subgraph "BacktestAsset Configuration"
        BA["BacktestAsset()"]
        
        DATA["data(List[str])<br/>NPZ files or arrays"]
        TICK["tick_size(float)<br/>Price precision"]
        LOT["lot_size(float)<br/>Quantity precision"]
        LINEAR["linear_asset(float)<br/>Contract size"]
        LATENCY["constant_latency(int, int)<br/>intp_order_latency(List[str])"]
        QUEUE["risk_adverse_queue_model()<br/>power_prob_queue_model(float)"]
        FEE["trading_value_fee_model(float, float)"]
        
        BA --> DATA
        BA --> TICK
        BA --> LOT
        BA --> LINEAR
        BA --> LATENCY
        BA --> QUEUE
        BA --> FEE
    end
```

Sources: [py-hftbacktest/hftbacktest/__init__.py:118-187](), [examples/Getting Started.ipynb:59-114]()

### Market Depth Implementations

HftBacktest provides two main market depth implementations for backtesting. Both are constructed by passing a list of `BacktestAsset` objects.

| Implementation | Constructor | Use Case |
|---------------|------------|----------|
| **HashMap** | `HashMapMarketDepthBacktest` | General purpose, handles full depth via Rust `HashMap`. |
| **ROIVector** | `ROIVectorMarketDepthBacktest` | Optimized for speed; uses a fixed-size vector for a specific ROI (Range of Interest). |

```mermaid
graph TB
    subgraph "Market Depth Construction"
        ASSETS["List[BacktestAsset]"]
        
        BUILD_HM["build_hashmap_backtest(assets)"]
        BUILD_ROI["build_roivec_backtest(assets)"]
        
        HM_PTR["Rust Pointer<br/>HashMapMarketDepth"]
        ROI_PTR["Rust Pointer<br/>ROIVectorMarketDepth"]
        
        HM_WRAP["HashMapMarketDepthBacktest(ptr)"]
        ROI_WRAP["ROIVectorMarketDepthBacktest(ptr)"]
        
        HM_BOT["Strategy Bot<br/>(JIT-compatible)"]
        ROI_BOT["Strategy Bot<br/>(JIT-compatible)"]
    end
    
    ASSETS --> BUILD_HM
    ASSETS --> BUILD_ROI
    
    BUILD_HM --> HM_PTR
    BUILD_ROI --> ROI_PTR
    
    HM_PTR --> HM_WRAP
    ROI_PTR --> ROI_WRAP
    
    HM_WRAP --> HM_BOT
    ROI_WRAP --> ROI_BOT
```

Sources: [py-hftbacktest/hftbacktest/__init__.py:189-218](), [examples/Working with Market Depth and Trades.ipynb:158-161]()

### Bot Interface

The Bot interface provides methods to interact with the backtesting engine. Since HftBacktest is designed for high performance, these methods are called within `numba.njit` functions.

**Key Methods:**
- `elapse(duration)`: Advances simulation time (in nanoseconds). Returns 0 if successful. [examples/Getting Started.ipynb:37-37]()
- `depth(asset_no)`: Returns the market depth for the specified asset index. [examples/Getting Started.ipynb:39-39]()
- `position(asset_no)`: Returns the current position. [examples/High-Frequency Grid Trading.ipynb:56-56]()
- `orders(asset_no)`: Returns a dictionary-like object of active orders. [examples/High-Frequency Grid Trading.ipynb:57-57]()
- `submit_buy_order(...)` / `submit_sell_order(...)`: Submits a limit or market order. [examples/High-Frequency Grid Trading.ipynb:109-114]()
- `cancel(asset_no, order_id, wait)`: Cancels an existing order. [examples/High-Frequency Grid Trading.ipynb:104-104]()
- `clear_inactive_orders(asset_no)`: Clears filled, cancelled, or expired orders from the local state. [examples/High-Frequency Grid Trading.ipynb:53-53]()

Sources: [examples/Getting Started.ipynb:31-47](), [examples/High-Frequency Grid Trading.ipynb:41-118]()

## Minimal Example

This example demonstrates how to print the best bid and ask prices every 60 seconds.

### Step 1: Define the Strategy

```python
from numba import njit
import numpy as np

@njit
def print_bbo(hbt):
    # Advance 60 seconds (60 * 1e9 nanoseconds) per iteration
    while hbt.elapse(60 * 1e9) == 0:        
        depth = hbt.depth(0)
        print(
            'current_timestamp:', hbt.current_timestamp,
            ', best_bid:', np.round(depth.best_bid, 1),
            ', best_ask:', np.round(depth.best_ask, 1)
        )
    return True
```

### Step 2: Configure and Run

```python
from hftbacktest import BacktestAsset, HashMapMarketDepthBacktest

asset = (
    BacktestAsset()
        .data(['usdm/btcusdt_20240809.npz'])
        .initial_snapshot('usdm/btcusdt_20240808_eod.npz')
        .linear_asset(1.0) 
        .constant_latency(10_000_000, 10_000_000) # 10ms
        .risk_adverse_queue_model() 
        .no_partial_fill_exchange()
        .trading_value_fee_model(0.0002, 0.0007)
        .tick_size(0.1)
        .lot_size(0.001)
)

hbt = HashMapMarketDepthBacktest([asset])
print_bbo(hbt)
hbt.close()
```

Sources: [examples/Getting Started.ipynb:25-180]()

## Strategy Execution Flow

The backtest execution involves a synchronized loop between the local strategy state and the exchange simulation.

```mermaid
sequenceDiagram
    participant S as "Strategy (@njit)"
    participant B as "Bot (Python/Rust Binding)"
    participant E as "Exchange Simulator (Rust)"
    
    S->>B: elapse(nanoseconds)
    B->>E: process_events(until_timestamp)
    E->>E: Match Orders
    E->>E: Update Market Depth
    E-->>B: Event Updates
    B-->>S: return status
    
    S->>B: submit_buy_order(price, qty)
    B->>E: new_order_request
    Note over B,E: Latency Applied
    E->>E: Insert into Orderbook
```

**Execution Constraints:**
- **JIT Overhead**: The first run of an `@njit` function will incur a compilation delay. Use `cache=True` in the `njit` decorator to store the compiled binary. [docs/jit_compilation_overhead.rst:4-17]()
- **Resource Management**: A backtest instance (`hbt`) cannot be reused. Always call `hbt.close()` after execution to release Rust-side resources. [examples/Getting Started.ipynb:168-178]()

Sources: [docs/jit_compilation_overhead.rst:1-17](), [examples/Getting Started.ipynb:168-178]()

## Time-In-Force and Order Types

HftBacktest supports common high-frequency trading order parameters:

| Constant | Description | File Reference |
|----------|-------------|----------------|
| `GTC` | Good-Til-Cancelled | [py-hftbacktest/hftbacktest/__init__.py:106-106]() |
| `GTX` | Good-Til-Crossing (Post-Only) | [py-hftbacktest/hftbacktest/__init__.py:107-107]() |
| `LIMIT` | Limit Order | [py-hftbacktest/hftbacktest/__init__.py:109-109]() |
| `MARKET` | Market Order | [py-hftbacktest/hftbacktest/__init__.py:110-110]() |

Sources: [py-hftbacktest/hftbacktest/__init__.py:20-32](), [py-hftbacktest/hftbacktest/__init__.py:94-110]()

## Next Steps

1. **Analyze Results**: Use the `Recorder` and `LinearAssetRecord` classes to calculate PnL and Sharpe ratios. [examples/Making Multiple Markets.ipynb:56-58]()
2. **Data Preparation**: Use provided utilities to convert data from Binance, Bybit, or Tardis. [py-hftbacktest/hftbacktest/__init__.py:123-145]()
3. **Advanced Modeling**: Implement `intp_order_latency` using historical latency data for higher fidelity. [py-hftbacktest/hftbacktest/__init__.py:147-171]()
4. **Live Trading**: Use `LiveInstrument` and `build_hashmap_livebot` to run the same strategy code in a live environment. [py-hftbacktest/hftbacktest/__init__.py:52-64]()

Sources: [py-hftbacktest/hftbacktest/__init__.py:33-50](), [examples/Making Multiple Markets.ipynb:107-131]()

---

# Page: Python-Rust Integration

# Python-Rust Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [py-hftbacktest/Cargo.toml](py-hftbacktest/Cargo.toml)
- [py-hftbacktest/hftbacktest/binding.py](py-hftbacktest/hftbacktest/binding.py)
- [py-hftbacktest/src/backtest.rs](py-hftbacktest/src/backtest.rs)
- [py-hftbacktest/src/depth.rs](py-hftbacktest/src/depth.rs)
- [py-hftbacktest/src/fuse.rs](py-hftbacktest/src/fuse.rs)
- [py-hftbacktest/src/lib.rs](py-hftbacktest/src/lib.rs)
- [py-hftbacktest/src/live.rs](py-hftbacktest/src/live.rs)

</details>



## Purpose and Scope

This page explains the FFI (Foreign Function Interface) layer that enables Python strategy code to call into the high-performance Rust backtesting engine. It covers how PyO3 creates the `_hftbacktest` extension module, how ctypes bindings expose Rust functions to Numba-compiled Python code, and how the build system packages everything into distributable wheels.

For information about the Python API that users interact with directly, see [Bot API Reference](#3.3). For details on the build system and development workflow, see [Build System](#6.2).

## Architecture Overview

The integration spans multiple layers, each with specific responsibilities:

```mermaid
graph TB
    subgraph "Python User Code"
        Strategy["@njit decorated strategy<br/>Uses hbt.submit_buy_order(), hbt.depth()"]
    end
    
    subgraph "Python API Layer (py-hftbacktest/hftbacktest/)"
        Init["__init__.py<br/>BacktestAsset, HashMapMarketDepthBacktest"]
        Binding["binding.py<br/>HashMapMarketDepthBacktest_<br/>Numba jitclass wrappers"]
    end
    
    subgraph "FFI Boundary"
        CDLL["CDLL(_hftbacktest.__file__)<br/>Load shared library"]
        CTypes["ctypes function signatures<br/>hashmapdepth_best_bid<br/>hashmapbt_submit_buy_order"]
    end
    
    subgraph "PyO3 Extension (py-hftbacktest/src/)"
        LibRS["lib.rs<br/>build_hashmap_backtest()<br/>BacktestAsset PyClass"]
        DepthRS["depth.rs<br/>hashmapdepth_* C exports"]
        BacktestRS["backtest.rs<br/>hashmapbt_* C exports"]
    end
    
    subgraph "Rust Core (hftbacktest/)"
        Backtest["Backtest<MD><br/>Core backtesting engine"]
        HashMapDepth["HashMapMarketDepth<br/>Market depth implementation"]
    end
    
    subgraph "Build System"
        Maturin["maturin build<br/>Compiles Rust + PyO3"]
        Wheel["_hftbacktest.so / .pyd<br/>Platform-specific binary"]
    end
    
    Strategy --> Init
    Init --> Binding
    Binding --> CDLL
    CDLL --> CTypes
    CTypes --> DepthRS
    CTypes --> BacktestRS
    LibRS --> Backtest
    DepthRS --> HashMapDepth
    BacktestRS --> Backtest
    Maturin --> LibRS
    Maturin --> Wheel
    Init -.imports.-> Wheel
```

**Sources:** [py-hftbacktest/hftbacktest/binding.py:34-83](), [py-hftbacktest/src/lib.rs:108-124](), [py-hftbacktest/src/backtest.rs:34-245]()

## PyO3 Extension Module

PyO3 generates the `_hftbacktest` extension module, which provides Python-callable entry points into Rust code. The module exposes builder functions and configuration classes:

```mermaid
graph LR
    subgraph "Python Imports"
        Import["from _hftbacktest import<br/>build_hashmap_backtest<br/>BacktestAsset<br/>build_hashmap_livebot"]
    end
    
    subgraph "PyO3 Module (_hftbacktest)"
        Module["#[pymodule]<br/>fn _hftbacktest()"]
        BuildHashmap["#[pyfunction]<br/>build_hashmap_backtest()"]
        AssetClass["#[pyclass]<br/>BacktestAsset"]
    end
    
    subgraph "Rust Implementation"
        BacktestStruct["Backtest<HashMapMarketDepth>"]
        AssetStruct["Asset<L, E, Event>"]
    end
    
    Import --> Module
    Module --> BuildHashmap
    Module --> AssetClass
    BuildHashmap --> BacktestStruct
    AssetClass --> AssetStruct
```

The `#[pymodule]` macro (defined in `py-hftbacktest/src/lib.rs`) registers functions and classes that Python can import. Key entities include:

| Python Symbol | Rust Function/Struct | Purpose |
|--------------|---------------------|---------|
| `build_hashmap_backtest()` | [py-hftbacktest/src/lib.rs:515-568]() | Constructs `Backtest<HashMapMarketDepth>` from assets |
| `BacktestAsset` | [py-hftbacktest/src/lib.rs:109-124]() | Builder for configuring backtesting assets |
| `build_hashmap_livebot()` | [py-hftbacktest/src/lib.rs:711-759]() | Constructs `LiveBot` for real-time trading |

These functions return raw pointers (casted to `usize`) that are later wrapped by Python classes in `binding.py`.

**Sources:** [py-hftbacktest/src/lib.rs:109-759](), [py-hftbacktest/hftbacktest/binding.py:26-32]()

## FFI Boundary and C Exports

The FFI boundary uses C-compatible functions marked with `#[unsafe(no_mangle)]` and `extern "C"`. These functions operate on raw pointers and are called from Python via `ctypes`:

```mermaid
graph TB
    subgraph "Python (Numba JIT)"
        JitClass["@jitclass<br/>HashMapMarketDepth_"]
        Property["def best_bid(self) -> float64:<br/>    return hashmapdepth_best_bid(self.ptr)"]
    end
    
    subgraph "ctypes Bindings"
        Signature["hashmapdepth_best_bid = lib.hashmapdepth_best_bid<br/>hashmapdepth_best_bid.restype = c_double<br/>hashmapdepth_best_bid.argtypes = [c_void_p]"]
    end
    
    subgraph "Rust C Exports (depth.rs)"
        CExport["#[unsafe(no_mangle)]<br/>pub extern 'C' fn hashmapdepth_best_bid(<br/>    ptr: *const HashMapMarketDepth<br/>) -> f64"]
        Deref["let depth = unsafe { &*ptr };<br/>depth.best_bid()"]
    end
    
    subgraph "Rust Core"
        Impl["impl HashMapMarketDepth {<br/>    pub fn best_bid(&self) -> f64"]
    end
    
    JitClass --> Property
    Property --> Signature
    Signature --> CExport
    CExport --> Deref
    Deref --> Impl
```

Each C export function follows a pattern:
1. Takes a raw pointer (`*const` or `*mut`) as the first argument.
2. Dereferences the pointer using `unsafe { &*ptr }`.
3. Calls the safe Rust method.
4. Returns a C-compatible type (`f64`, `i64`, `bool`, `*const T`).

Example from [py-hftbacktest/src/depth.rs:26-30]():
- `hashmapdepth_best_bid` → returns `f64`.
- `hashmapbt_submit_buy_order` [py-hftbacktest/src/backtest.rs:131-152]() → returns `i64` (status code).

The corresponding `ctypes` signatures are defined in [py-hftbacktest/hftbacktest/binding.py:34-83]().

**Sources:** [py-hftbacktest/src/depth.rs:13-196](), [py-hftbacktest/src/backtest.rs:34-245](), [py-hftbacktest/hftbacktest/binding.py:34-83]()

## Numba Integration

Numba JIT compilation allows Python strategy code to achieve near-native performance. The integration uses `@jitclass` decorators to create JIT-compiled classes that wrap Rust pointers.

### Pointer-Based Objects

Python objects that wrap Rust pointers are defined as jitclasses:

| Class | Purpose | Pointer Type |
|-------|---------|--------------|
| `HashMapMarketDepth_` | [py-hftbacktest/hftbacktest/binding.py:185]() | Wraps `*const HashMapMarketDepth` |
| `ROIVectorMarketDepth_` | [py-hftbacktest/hftbacktest/binding.py:382]() | Wraps `*const ROIVectorMarketDepth` |
| `HashMapMarketDepthBacktest_` | [py-hftbacktest/hftbacktest/binding.py:988]() | Wraps `*mut Backtest<HashMapMarketDepth>` |

### Array Handling in Numba

Numba's `carray` is used to create zero-copy NumPy views over Rust-allocated memory. For example, the `snapshot()` method in [py-hftbacktest/hftbacktest/binding.py:171-179]() retrieves a snapshot of market depth:

1. Calls Rust `hashmapdepth_snapshot` to get a raw pointer and length.
2. Uses `numba.carray(ptr, length, event_dtype)` to wrap the pointer in a NumPy array.
3. Provides a `snapshot_free` method [py-hftbacktest/hftbacktest/binding.py:181-182]() to release the Rust-allocated `Vec`.

**Sources:** [py-hftbacktest/hftbacktest/binding.py:85-185](), [py-hftbacktest/src/depth.rs:80-98]()

## Type System Mapping

The type system ensures data structures have identical memory layouts in Python and Rust.

### Memory Layout Requirements

The Rust structs use `#[repr(C)]` to ensure a stable layout. The Python side defines matching `numpy.dtype` descriptors:

- **Event**: [py-hftbacktest/hftbacktest/types.py]() defines `event_dtype`.
- **Order**: [py-hftbacktest/hftbacktest/order.py:28]() defines `order_dtype`.

When passing data from Python to Rust, such as in `BacktestAsset._add_data_ndarray` [py-hftbacktest/src/lib.rs:206-211](), the raw memory address and length are passed. Rust then reconstructs a slice:
```rust
let arr = slice_from_raw_parts_mut(data as *mut u8, len * size_of::<Event>());
```

**Sources:** [py-hftbacktest/src/lib.rs:206-211](), [py-hftbacktest/hftbacktest/binding.py:171-179]()

## Build Process

Maturin orchestrates the build, combining Rust compilation with Python packaging.

### Build Configuration

The key configuration files:

- **[py-hftbacktest/Cargo.toml:6-8]()**: Defines the crate name as `hftbacktest` and the type as `cdylib`.
- **[py-hftbacktest/Cargo.toml:14-17]()**: Links to the core `hftbacktest` crate and `hftbacktest-derive`.

### Code Generation with build_asset! Macro

The `build_asset!` procedural macro (from `hftbacktest-derive`) generates the necessary boilerplate to handle all combinations of asset types, latency models, and queue models. This macro is invoked in [py-hftbacktest/src/lib.rs:528-560]() for backtesting and [py-hftbacktest/src/lib.rs:723-751]() for live trading.

It handles variants like:
- **AssetType**: `LinearAsset`, `InverseAsset` [py-hftbacktest/src/lib.rs:66-69]()
- **LatencyModel**: `ConstantLatency`, `IntpOrderLatency` [py-hftbacktest/src/lib.rs:72-81]()
- **QueueModel**: `RiskAdverse`, `ProbQueue`, `L3FIFO` [py-hftbacktest/src/lib.rs:84-92]()

**Sources:** [py-hftbacktest/Cargo.toml:1-17](), [py-hftbacktest/src/lib.rs:528-751]()

## Memory Management

Cross-language memory management requires careful ownership tracking:

1. **Rust Ownership**: When a `Backtest` or `LiveBot` object is created, it is boxed and converted to a raw pointer via `Box::into_raw`.
2. **Python Reference**: Python holds this pointer as a `voidptr` in a jitclass.
3. **Cleanup**: Explicit `close()` methods (e.g., `hashmapbt_close` [py-hftbacktest/src/backtest.rs:74-86]()) are used to reclaim memory by converting the pointer back to a `Box` and dropping it:
   ```rust
   let mut hbt = unsafe { Box::from_raw(hbt_ptr) };
   // hbt is dropped here
   ```

**Sources:** [py-hftbacktest/src/backtest.rs:74-86](), [py-hftbacktest/src/live.rs:74-86](), [py-hftbacktest/hftbacktest/binding.py:85-90]()

---

# Page: Bot API Reference

# Bot API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/backtester.rst](docs/reference/backtester.rst)
- [docs/reference/initialization.rst](docs/reference/initialization.rst)
- [docs/reference/stats.rst](docs/reference/stats.rst)
- [hftbacktest/src/live/bot.rs](hftbacktest/src/live/bot.rs)
- [hftbacktest/src/live/mod.rs](hftbacktest/src/live/mod.rs)
- [hftbacktest/src/types.rs](hftbacktest/src/types.rs)
- [py-hftbacktest/hftbacktest/binding.py](py-hftbacktest/hftbacktest/binding.py)
- [py-hftbacktest/hftbacktest/state.py](py-hftbacktest/hftbacktest/state.py)
- [py-hftbacktest/src/depth.rs](py-hftbacktest/src/depth.rs)
- [py-hftbacktest/src/fuse.rs](py-hftbacktest/src/fuse.rs)

</details>



This document provides a comprehensive reference for the `Bot` trait and its implementations in the `hftbacktest` framework. The `Bot` interface is unified across both backtesting and live trading, allowing strategies to run in both environments with minimal code changes.

## Core Bot Interface

The `Bot` trait defines the standard set of methods for time management, order execution, and state access. In the Python API, these are exposed through `jitclass` wrappers that bridge to the Rust implementation via FFI.

### Bot API Architecture

The following diagram illustrates how the Python `Bot` methods interact with the underlying Rust `LiveBot` or `Backtest` engines.

```mermaid
graph TD
    subgraph "Python Strategy (Numba @njit)"
        STRAT["Strategy Logic"]
    end

    subgraph "Python Binding (binding.py)"
        PY_BOT["HashMapMarketDepthBacktest_ / LiveBot_"]
        PY_DEPTH["HashMapMarketDepth_"]
        PY_STATE["StateValues_"]
    end

    subgraph "Rust Core (hftbacktest crate)"
        R_BOT_TRAIT["trait Bot"]
        R_LIVE_BOT["struct LiveBot"]
        R_BACKTEST["struct MultiAssetBacktest"]
        R_MD["trait MarketDepth"]
    end

    STRAT -->|calls| PY_BOT
    PY_BOT -->|FFI| R_BOT_TRAIT
    R_BOT_TRAIT --> R_LIVE_BOT
    R_BOT_TRAIT --> R_BACKTEST
    
    PY_BOT -->|depth| PY_DEPTH
    PY_DEPTH -->|FFI| R_MD
```
Sources: [py-hftbacktest/hftbacktest/binding.py:647-988](), [hftbacktest/src/live/bot.rs:192-198](), [hftbacktest/src/types.rs:15-35]()

---

## Time Management Methods

These methods control the progression of time and the handling of market events.

### `elapse(duration)`
Advances the local time by a specified duration. In backtesting, this triggers the processing of all scheduled events (market data, order responses) within that window. In live trading, it typically sleeps or waits for a specific duration.

*   **Parameters**: `duration` (int64) - Nanoseconds to advance.
*   **Returns**: `int64` - Result code (0 for success, 1 for end of data).

### `wait_next_feed(include_resp, timeout)`
Blocks until the next market data feed or order response is received.
*   **Parameters**:
    *   `include_resp` (bool): If true, returns when an order response is received.
    *   `timeout` (int64): Maximum nanoseconds to wait (primarily for live trading).
*   **Returns**: `int64` - Event type code (2 for Market Feed, 3 for Order Response).

Sources: [py-hftbacktest/hftbacktest/binding.py:846-865](), [hftbacktest/src/live/bot.rs:205-231]()

---

## Order Management Methods

The Bot API provides methods for the full order lifecycle. Orders are identified by a user-provided `order_id`.

### `submit_buy_order` / `submit_sell_order`
Submits a new limit or market order to the exchange.

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `asset_no` | `uint64` | Index of the asset in the bot. |
| `order_id` | `uint64` | Unique ID for the order. |
| `price` | `float64` | Order price. |
| `qty` | `float64` | Order quantity. |
| `time_in_force` | `uint8` | `GTC` (0) or `GTX` (1). |
| `order_type` | `uint8` | `LIMIT` (0) or `MARKET` (1). |
| `wait` | `bool` | If true, blocks until the order is acknowledged. |

*   **Returns**: `int64` - Result code.

### `cancel(asset_no, order_id, wait)`
Requests the cancellation of an existing order.
*   **Returns**: `int64` - Result code.

### `modify(asset_no, order_id, price, qty, wait)`
Requests modification of an existing order's price or quantity. Note: Some exchanges implement this as a cancel-replace.

Sources: [py-hftbacktest/hftbacktest/binding.py:734-806](), [hftbacktest/src/live/bot.rs:324-347]()

---

## State and Data Access

These methods provide access to the current state of the bot and market.

### `depth(asset_no)`
Returns a reference to the `MarketDepth` object for the specified asset. This object provides access to the order book (L2/L3 depending on configuration).

### `position(asset_no)`
Returns the current net position for the specified asset.

### `orders(asset_no)`
Returns an `OrderDict` containing all active orders for the asset. This allows for iterating through open orders to manage risk or adjust spreads.

### `state_values(asset_no)`
Returns a `StateValues` object containing accumulated metrics:
*   `balance`: Current cash balance.
*   `fee`: Total accumulated trading fees.
*   `num_trades`: Total count of fills.
*   `trading_volume`: Total quantity traded.

Sources: [py-hftbacktest/hftbacktest/binding.py:686-732](), [py-hftbacktest/hftbacktest/state.py:10-57](), [hftbacktest/src/live/mod.rs:16-27]()

---

## Data Flow: Order Submission

The following diagram tracks the data flow when a strategy calls `submit_buy_order`.

```mermaid
sequenceDiagram
    participant S as Strategy (@njit)
    participant B as Bot Binding (Python)
    participant R as LiveBot/Backtest (Rust)
    participant C as Connector/Exchange (Live/Sim)

    S->>B: submit_buy_order(asset_no, id, px, qty, ...)
    B->>R: FFI: hashmapbt_submit_buy_order
    Note over R: Create Order object
    R->>C: LiveRequest::Order / Process order
    C-->>R: LiveEvent::Order / Fill/Ack
    R->>R: Update local OrderDict
    R-->>B: Return Status Code
    B-->>S: Return int64
```
Sources: [hftbacktest/src/live/bot.rs:324-347](), [hftbacktest/src/types.rs:135-138](), [py-hftbacktest/hftbacktest/binding.py:734-754]()

## Summary of Return Codes

Methods like `elapse` and `wait_next_feed` return status codes to signal the state of the simulation or live connection.

| Code | Constant Name | Description |
| :--- | :--- | :--- |
| `0` | `SUCCESS` | Operation completed successfully. |
| `1` | `FAILURE` | General failure or end of data in backtest. |
| `2` | `FEED` | A market data update was received. |
| `3` | `ORDER_RESP` | An order response (Ack, Fill, Cancel) was received. |

Sources: [py-hftbacktest/hftbacktest/binding.py:846-865](), [hftbacktest/src/live/bot.rs:211-231]()

---

# Page: Market Depth API

# Market Depth API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/data.rst](docs/data.rst)
- [docs/jit_compilation_overhead.rst](docs/jit_compilation_overhead.rst)
- [docs/latency_models.rst](docs/latency_models.rst)
- [examples/Working with Market Depth and Trades.ipynb](examples/Working with Market Depth and Trades.ipynb)
- [hftbacktest/src/depth/btreemarketdepth.rs](hftbacktest/src/depth/btreemarketdepth.rs)
- [hftbacktest/src/depth/fuse.rs](hftbacktest/src/depth/fuse.rs)
- [hftbacktest/src/depth/hashmapmarketdepth.rs](hftbacktest/src/depth/hashmapmarketdepth.rs)
- [hftbacktest/src/depth/mod.rs](hftbacktest/src/depth/mod.rs)
- [hftbacktest/src/depth/roivectormarketdepth.rs](hftbacktest/src/depth/roivectormarketdepth.rs)
- [py-hftbacktest/hftbacktest/binding.py](py-hftbacktest/hftbacktest/binding.py)
- [py-hftbacktest/src/depth.rs](py-hftbacktest/src/depth.rs)
- [py-hftbacktest/src/fuse.rs](py-hftbacktest/src/fuse.rs)

</details>



This page documents the Python API for accessing market depth data in HftBacktest. The Market Depth API provides methods to query the current state of the order book, including best bid/ask prices, quantities at specific price levels, and full depth snapshots. This API is used within trading strategies to make decisions based on the order book state.

For information about configuring which market depth implementation to use during backtesting, see [Market Depth Models](#2.3). For information about how to interact with the backtester itself (submitting orders, checking positions, etc.), see [Bot API Reference](#3.3).

## Overview

Market depth objects are obtained from the `Bot` instance using the `depth(asset_no)` method. Depending on the backtesting configuration, this returns one of several implementations defined in the core:

- **`HashMapMarketDepth`**: General-purpose depth representation that stores prices and quantities in a hash map [hftbacktest/src/depth/hashmapmarketdepth.rs:21-32]().
- **`ROIVectorMarketDepth`**: Performance-optimized depth representation that stores quantities in contiguous arrays within a Range of Interest (ROI) [hftbacktest/src/depth/roivectormarketdepth.rs:15-28]().
- **`BTreeMarketDepth`**: A B-Tree based implementation used when data integrity is high [hftbacktest/src/depth/btreemarketdepth.rs:24-33]().
- **`FusedHashMapMarketDepth`**: Used within the `FuseMarketDepth` wrapper for event fusion and handling out-of-order data [hftbacktest/src/depth/fuse.rs:23-35]().

All market depth classes are JIT-compiled using Numba and can be used efficiently within `@njit` decorated strategy functions [py-hftbacktest/hftbacktest/binding.py:185]().

## Market Depth Class Hierarchy

Title: Python to Rust Market Depth Mapping
```mermaid
graph TB
    subgraph "Python Layer (binding.py)"
        HMD["HashMapMarketDepth<br/>Lines 85-183"]
        ROIVMD["ROIVectorMarketDepth<br/>Lines 245-380"]
        FMD["FuseMarketDepth<br/>Lines 1448-1506"]
    end
    
    subgraph "Bot Classes"
        HMBT["HashMapMarketDepthBacktest<br/>Lines 647-988"]
        ROIBT["ROIVectorMarketDepthBacktest<br/>Lines 1090-1428"]
    end
    
    subgraph "FFI Layer (ctypes / Rust FFI)"
        HMD_FFI["hashmapdepth_*<br/>Functions"]
        ROI_FFI["roivecdepth_*<br/>Functions"]
        FUSE_FFI["fusemarketdepth_*<br/>Functions"]
    end
    
    subgraph "Rust Core (hftbacktest::depth)"
        RUST_HMD["HashMapMarketDepth<br/>hashmapmarketdepth.rs"]
        RUST_ROI["ROIVectorMarketDepth<br/>roivectormarketdepth.rs"]
        RUST_FUSE["FusedHashMapMarketDepth<br/>fuse.rs"]
    end
    
    HMBT -->|"depth(asset_no)"| HMD
    ROIBT -->|"depth(asset_no)"| ROIVMD
    
    HMD --> HMD_FFI
    ROIVMD --> ROI_FFI
    FMD --> FUSE_FFI
    
    HMD_FFI --> RUST_HMD
    ROI_FFI --> RUST_ROI
    FUSE_FFI --> RUST_FUSE
```

**Sources:** [py-hftbacktest/hftbacktest/binding.py:85-1506](), [py-hftbacktest/src/depth.rs:1-196](), [hftbacktest/src/depth/mod.rs:1-186]()

## Common Market Depth API

Both `HashMapMarketDepth` and `ROIVectorMarketDepth` implement the `MarketDepth` trait interface [hftbacktest/src/depth/mod.rs:27-61]().

### Best Bid/Ask Properties

| Property | Return Type | Description |
|----------|-------------|-------------|
| `best_bid_tick` | `int64` | Best bid price in ticks. Returns `INVALID_MIN` if no bid [hftbacktest/src/depth/mod.rs:38](). |
| `best_ask_tick` | `int64` | Best ask price in ticks. Returns `INVALID_MAX` if no ask [hftbacktest/src/depth/mod.rs:42](). |
| `best_bid` | `float64` | Best bid price. Returns `NaN` if no bid [hftbacktest/src/depth/mod.rs:30](). |
| `best_ask` | `float64` | Best ask price. Returns `NaN` if no ask [hftbacktest/src/depth/mod.rs:34](). |
| `best_bid_qty` | `float64` | Quantity available at the best bid price [hftbacktest/src/depth/mod.rs:45](). |
| `best_ask_qty` | `float64` | Quantity available at the best ask price [hftbacktest/src/depth/mod.rs:48](). |
| `tick_size` | `float64` | Minimum price increment for the instrument [hftbacktest/src/depth/mod.rs:51](). |
| `lot_size` | `float64` | Minimum quantity increment for the instrument [hftbacktest/src/depth/mod.rs:54](). |

**Sources:** [py-hftbacktest/hftbacktest/binding.py:92-145](), [hftbacktest/src/depth/mod.rs:27-61](), [py-hftbacktest/src/depth.rs:14-59]()

### Quantity at Specific Price Levels

The API provides methods to query the quantity available at any price level by its tick value:

```python
def bid_qty_at_tick(self, price_tick: int64) -> float64:
    """Returns quantity at bid market depth for a given price in ticks."""

def ask_qty_at_tick(self, price_tick: int64) -> float64:
    """Returns quantity at ask market depth for a given price in ticks."""
```

**Sources:** [py-hftbacktest/hftbacktest/binding.py:147-169](), [hftbacktest/src/depth/mod.rs:57-60](), [py-hftbacktest/src/depth.rs:61-77]()

## FFI Binding Architecture

Title: Market Depth Data Flow (Python to Rust)
```mermaid
graph LR
    subgraph "Python Strategy (@njit)"
        STRAT["Strategy Function"]
    end
    
    subgraph "Python Wrapper Classes"
        PY_DEPTH["HashMapMarketDepth<br/>or ROIVectorMarketDepth"]
        PY_PTR["self.ptr: voidptr"]
    end
    
    subgraph "ctypes FFI Functions"
        FFI_BEST_BID["hashmapdepth_best_bid<br/>CDLL function"]
        FFI_QTY["hashmapdepth_bid_qty_at_tick<br/>CDLL function"]
        FFI_SNAP["hashmapdepth_snapshot<br/>CDLL function"]
    end
    
    subgraph "Rust Core (libhftbacktest.so)"
        RUST_HMD["HashMapMarketDepth"]
        RUST_BID_MAP["bid_depth: HashMap<i64, f64>"]
        RUST_ASK_MAP["ask_depth: HashMap<i64, f64>"]
    end
    
    STRAT -->|"depth.best_bid"| PY_DEPTH
    PY_DEPTH -->|"self.ptr"| PY_PTR
    PY_PTR --> FFI_BEST_BID
    FFI_BEST_BID -->|"extern C"| RUST_HMD
    
    PY_DEPTH -->|"bid_qty_at_tick(tick)"| FFI_QTY
    FFI_QTY --> RUST_BID_MAP
    
    PY_DEPTH -->|"snapshot()"| FFI_SNAP
    FFI_SNAP --> RUST_BID_MAP
    FFI_SNAP --> RUST_ASK_MAP
```

**Sources:** [py-hftbacktest/hftbacktest/binding.py:34-83](), [py-hftbacktest/src/depth.rs:1-99](), [hftbacktest/src/depth/hashmapmarketdepth.rs:21-32]()

## HashMapMarketDepth API

`HashMapMarketDepth` is considered more robust for L2 feeds as it tracks best bid/ask prices explicitly, allowing for natural refresh even with missing feeds [hftbacktest/src/depth/hashmapmarketdepth.rs:10-20]().

### Snapshot Methods

```python
def snapshot(self) -> EVENT_ARRAY:
    """Returns a snapshot of the current market depth as an array of Events."""

def snapshot_free(self, arr: EVENT_ARRAY):
    """Frees memory allocated for a snapshot array."""
```

The `snapshot()` method returns the full order book state. In Rust, this is implemented by the `ApplySnapshot` trait [hftbacktest/src/depth/mod.rs:98-104]().

**Important:** You must call `snapshot_free()` to release the memory allocated in Rust [py-hftbacktest/hftbacktest/binding.py:181-182]().

**Sources:** [py-hftbacktest/hftbacktest/binding.py:171-183](), [py-hftbacktest/src/depth.rs:79-98](), [hftbacktest/src/depth/mod.rs:98-104]()

## ROIVectorMarketDepth API

`ROIVectorMarketDepth` uses contiguous vectors for the Range of Interest (ROI), improving performance for strategies that frequently compute values around the mid-price [hftbacktest/src/depth/roivectormarketdepth.rs:10-14]().

### Depth Array Properties

```python
@property
def bid_depth(self) -> np.ndarray[Any, float64]:
    """Returns the bid market depth array for the ROI."""

@property
def ask_depth(self) -> np.ndarray[Any, float64]:
    """Returns the ask market depth array for the ROI."""
```

The length of these arrays is calculated as `roi_ub_tick + 1 - roi_lb_tick` [hftbacktest/src/depth/roivectormarketdepth.rs:59]().

### ROI Bounds Properties

```python
@property
def roi_lb_tick(self) -> int64:
    """Returns the lower bound of the ROI in ticks."""

@property
def roi_ub_tick(self) -> int64:
    """Returns the upper bound of the ROI in ticks."""
```

**Sources:** [py-hftbacktest/hftbacktest/binding.py:331-380](), [hftbacktest/src/depth/roivectormarketdepth.rs:106-136](), [py-hftbacktest/src/depth.rs:166-195]()

## FuseMarketDepth API

`FuseMarketDepth` wraps `FusedHashMapMarketDepth` to combine L1 and L2 streams into a unified high-frequency feed [py-hftbacktest/src/fuse.rs:17-20](). It handles `DEPTH_BBO_EVENT`, `DEPTH_EVENT`, and `DEPTH_CLEAR_EVENT` [py-hftbacktest/src/fuse.rs:48-84]().

### Methods

```python
def process_event(self, ev: EVENT_ARRAY, index: uint64, add: bool) -> bool:
    """Processes an event and optionally adds generated events to the fused buffer."""

@property
def fused_events(self) -> EVENT_ARRAY:
    """Returns the buffer of fused events."""

def close(self) -> None:
    """Frees the native FuseMarketDepth instance."""
```

The internal `FusedHashMapMarketDepth` logic handles crossing logic: if a new bid crosses existing asks, it generates deletion events for the crossed ask levels [hftbacktest/src/depth/fuse.rs:148-179]().

**Sources:** [py-hftbacktest/hftbacktest/binding.py:1448-1506](), [py-hftbacktest/src/fuse.rs:41-96](), [hftbacktest/src/depth/fuse.rs:75-189]()

## Price and Tick Conversions

Prices are stored internally as ticks (`int64`) to avoid floating point issues during order book matching.

| Representation | Type | Description |
|----------------|------|-------------|
| **Price** | `float64` | Actual market price |
| **Ticks** | `int64` | `round(price / tick_size)` |

**Constants:**
- `INVALID_MIN`: `i64::MIN`, represents no best bid [hftbacktest/src/depth/mod.rs:21]().
- `INVALID_MAX`: `i64::MAX`, represents no best ask [hftbacktest/src/depth/mod.rs:24]().

**Sources:** [hftbacktest/src/depth/mod.rs:20-25](), [hftbacktest/src/depth/hashmapmarketdepth.rs:92-93]()

---

# Page: Data Utilities

# Data Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reference/data_utilities.rst](docs/reference/data_utilities.rst)
- [examples/bybit/btcusdt_20250926.gz](examples/bybit/btcusdt_20250926.gz)
- [examples/example.py](examples/example.py)
- [examples/example_bybit.py](examples/example_bybit.py)
- [hftbacktest/examples/3_convert.py](hftbacktest/examples/3_convert.py)
- [py-hftbacktest/hftbacktest/data/__init__.py](py-hftbacktest/hftbacktest/data/__init__.py)
- [py-hftbacktest/hftbacktest/data/utils/__init__.py](py-hftbacktest/hftbacktest/data/utils/__init__.py)
- [py-hftbacktest/hftbacktest/data/utils/binancefutures.py](py-hftbacktest/hftbacktest/data/utils/binancefutures.py)
- [py-hftbacktest/hftbacktest/data/utils/binancehistmktdata.py](py-hftbacktest/hftbacktest/data/utils/binancehistmktdata.py)
- [py-hftbacktest/hftbacktest/data/utils/bybit.py](py-hftbacktest/hftbacktest/data/utils/bybit.py)
- [py-hftbacktest/hftbacktest/data/utils/databento.py](py-hftbacktest/hftbacktest/data/utils/databento.py)
- [py-hftbacktest/hftbacktest/data/utils/hyperliquid.py](py-hftbacktest/hftbacktest/data/utils/hyperliquid.py)
- [py-hftbacktest/hftbacktest/data/utils/mexc.py](py-hftbacktest/hftbacktest/data/utils/mexc.py)
- [py-hftbacktest/hftbacktest/data/utils/snapshot.py](py-hftbacktest/hftbacktest/data/utils/snapshot.py)
- [py-hftbacktest/hftbacktest/data/utils/tardis.py](py-hftbacktest/hftbacktest/data/utils/tardis.py)
- [py-hftbacktest/hftbacktest/data/validation.py](py-hftbacktest/hftbacktest/data/validation.py)

</details>



## Purpose and Scope

The Data Utilities module provides tools for converting, validating, and preprocessing market data from various sources into HftBacktest's standardized event format. This module handles historical data from exchanges like Binance, Bybit, Hyperliquid, and MEXC, as well as data vendors like Tardis.dev and DataBento, transforming raw feeds into the precise event streams required for accurate backtesting.

## Data Conversion Pipeline

```mermaid
flowchart TB
    subgraph "Raw Data Sources"
        Tardis["Tardis.dev Files<br/>trades, depth, book_ticker"]
        BinanceFutures["Binance Futures Streams<br/>depthUpdate, trade"]
        BybitFeed["Bybit Stream<br/>orderbook, publicTrade"]
        HyperliquidFeed["Hyperliquid Stream<br/>l2Book, trades"]
        Databento["DataBento MBO<br/>*.mbo.dbn.zst"]
    end
    
    subgraph "Conversion Functions"
        TardisConv["tardis.convert()"]
        BybitConv["bybit.convert_fused()"]
        HLConv["hyperliquid.convert()"]
        DBConv["databento.convert()"]
        MEXCConv["mexc.convert()"]
    end
    
    subgraph "Validation Layer"
        CorrectTS["correct_local_timestamp()"]
        CorrectOrder["correct_event_order()"]
        Validate["validate_event_order()"]
    end
    
    subgraph "Standardized Format"
        EventArray["EVENT_ARRAY<br/>event_dtype structured array"]
        NPZ["NPZ Compressed File<br/>data=array"]
    end
    
    subgraph "Data Fusion"
        FuseDepth["FuseMarketDepth<br/>Combines L1/L2/Trades"]
    end
    
    Tardis --> TardisConv
    BybitFeed --> BybitConv
    HyperliquidFeed --> HLConv
    Databento --> DBConv
    
    TardisConv --> CorrectTS
    BybitConv --> FuseDepth
    HLConv --> CorrectTS
    DBConv --> CorrectTS
    
    FuseDepth --> CorrectTS
    
    CorrectTS --> CorrectOrder
    CorrectOrder --> Validate
    
    Validate --> EventArray
    EventArray --> NPZ
```

**Sources:** [py-hftbacktest/hftbacktest/data/utils/tardis.py:56-96](), [py-hftbacktest/hftbacktest/data/utils/bybit.py:111-152](), [py-hftbacktest/hftbacktest/data/utils/hyperliquid.py:23-33](), [py-hftbacktest/hftbacktest/data/validation.py:15-152]()

## Event Data Structure

All conversion utilities produce a standardized NumPy structured array with the `event_dtype` schema:

| Field | Type | Description |
|-------|------|-------------|
| `ev` | uint64 | Event flags (type and side) |
| `exch_ts` | int64 | Exchange timestamp (nanoseconds) |
| `local_ts` | int64 | Local receipt timestamp (nanoseconds) |
| `px` | float64 | Price |
| `qty` | float64 | Quantity |
| `order_id` | uint64 | Order identifier (L3 only) |
| `ival` | int64 | Reserved integer value |
| `fval` | float64 | Reserved float value |

**Event Type Flags:**
- `DEPTH_EVENT` (0x1): Order book update [py-hftbacktest/hftbacktest/types.py:13]()
- `DEPTH_CLEAR_EVENT` (0x100000000): Clear depth range [py-hftbacktest/hftbacktest/types.py:14]()
- `DEPTH_SNAPSHOT_EVENT` (0x200000000): Snapshot event [py-hftbacktest/hftbacktest/types.py:15]()
- `TRADE_EVENT` (0x2): Trade execution [py-hftbacktest/hftbacktest/types.py:16]()
- `BUY_EVENT` (0x1000000): Buy side [py-hftbacktest/hftbacktest/types.py:17]()
- `SELL_EVENT` (0x2000000): Sell side [py-hftbacktest/hftbacktest/types.py:18]()

**Sources:** [py-hftbacktest/hftbacktest/types.py:1-23]()

## Conversion Utilities

### Tardis.dev Data Conversion

The `tardis.convert()` function processes standard Tardis.dev incremental book and trade files using Polars for high-performance CSV parsing [py-hftbacktest/hftbacktest/data/utils/tardis.py:134-169]().

Key parameters:
- `input_files`: List of filenames. Trade files should be input before depth files to prevent double-counting traded quantity [py-hftbacktest/hftbacktest/data/utils/tardis.py:75-80]().
- `snapshot_mode`: Controls how Start-of-Day (SOD) snapshots are handled (`'process'`, `'ignore_sod'`, or `'ignore'`) [py-hftbacktest/hftbacktest/data/utils/tardis.py:86-93]().

**Sources:** [py-hftbacktest/hftbacktest/data/utils/tardis.py:56-96]()

### Bybit Stream Conversion

Bybit conversion supports two modes:
1. **Fused Conversion (`convert_fused`)**: Uses `FuseMarketDepth` to merge multiple depth levels (e.g., Level 1, Level 50, Level 200) into a single representation [py-hftbacktest/hftbacktest/data/utils/bybit.py:111-152]().
2. **Single Depth Conversion (`convert_depth`)**: Processes only a specific depth level from the feed [examples/example_bybit.py:34-37]().

**Sources:** [py-hftbacktest/hftbacktest/data/utils/bybit.py:111-152](), [examples/example_bybit.py:24-39]()

### Hyperliquid and MEXC Conversion

These utilities process raw JSON-per-line feed logs.
- **Hyperliquid**: Uses `DiffOrderBookSnapshot` to manage order book state transitions [py-hftbacktest/hftbacktest/data/utils/hyperliquid.py:8-12]().
- **MEXC**: Processes `spot@public.increase.depth` for incremental updates and `spot@public.limit.depth` for periodic snapshots [py-hftbacktest/hftbacktest/data/utils/mexc.py:69-128]().

**Sources:** [py-hftbacktest/hftbacktest/data/utils/hyperliquid.py:23-33](), [py-hftbacktest/hftbacktest/data/utils/mexc.py:17-50]()

### DataBento MBO Conversion

The `databento.convert()` function handles Level-3 Market-By-Order (MBO) data. It maps DataBento actions ('A'dd, 'C'ancel, 'M'odify, 'F'ill) to HftBacktest's L3 event types like `ADD_ORDER_EVENT` and `FILL_EVENT` [py-hftbacktest/hftbacktest/data/utils/databento.py:77-109]().

**Sources:** [py-hftbacktest/hftbacktest/data/utils/databento.py:22-48]()

## Data Validation and Correction

### Timestamp Correction

The `correct_local_timestamp()` function addresses clock skew between exchange and local systems. If the local clock is ahead of the exchange clock (negative latency), it offsets all local timestamps to ensure they are at least `base_latency` ahead of the exchange [py-hftbacktest/hftbacktest/data/validation.py:16-50]().

```python
# Implementation logic
latency = min(local_ts - exch_ts)
if latency < 0:
    data.local_ts += (-latency + base_latency)
```

**Sources:** [py-hftbacktest/hftbacktest/data/validation.py:16-50]()

### Event Order Correction

The `correct_event_order()` function ensures data is correctly ordered for both the exchange and local perspectives. It duplicates rows so that an event appears once at its `exch_ts` (tagged with `EXCH_EVENT`) and once at its `local_ts` (tagged with `LOCAL_EVENT`) [py-hftbacktest/hftbacktest/data/validation.py:54-136]().

**Sources:** [py-hftbacktest/hftbacktest/data/validation.py:54-136]()

### Validation

The `validate_event_order()` function verifies that:
1. Exchange events (`EXCH_EVENT`) are monotonically increasing by `exch_ts` [py-hftbacktest/hftbacktest/data/validation.py:149-150]().
2. Local events (`LOCAL_EVENT`) are monotonically increasing by `local_ts` [py-hftbacktest/hftbacktest/data/validation.py:151-152]().

**Sources:** [py-hftbacktest/hftbacktest/data/validation.py:139-153]()

## Data Fusion with FuseMarketDepth

The `FuseMarketDepth` class (Python binding for Rust core) merges multiple market depth streams.

```mermaid
flowchart TB
    subgraph "Bybit/Tardis Input"
        L1["L1 (BBO) Updates"]
        L2["L2 (Incremental) Updates"]
    end
    
    subgraph "FuseMarketDepth Entity"
        Init["FuseMarketDepth(tick_size, lot_size)"]
        Proc["process_event(event, row_num, True)"]
        State["Internal Order Book State"]
    end
    
    L1 --> Proc
    L2 --> Proc
    Proc --> State
    State --> Fused["fused_events property"]
```

**Sources:** [py-hftbacktest/hftbacktest/data/utils/bybit.py:36-108](), [py-hftbacktest/hftbacktest/data/__init__.py:6-12]()

## Snapshot Utilities

The `create_last_snapshot()` function in `snapshot.py` allows users to generate an initial state for a backtest by processing a data file to its end and capturing the final order book state [py-hftbacktest/hftbacktest/data/utils/snapshot.py:9-55]().

**Sources:** [py-hftbacktest/hftbacktest/data/utils/snapshot.py:9-55]()

## Module Structure

```mermaid
graph TD
    subgraph "hftbacktest.data.utils"
        Tardis["tardis.py"]
        Binance["binancefutures.py"]
        Bybit["bybit.py"]
        HL["hyperliquid.py"]
        DB["databento.py"]
        MEXC["mexc.py"]
        Snap["snapshot.py"]
    end
    
    subgraph "hftbacktest.data"
        Valid["validation.py"]
        Base["__init__.py"]
    end
    
    Tardis -.-> Valid
    Binance -.-> Valid
    Bybit -.-> Base
    HL -.-> Valid
    Base --> Valid
```

**Sources:** [py-hftbacktest/hftbacktest/data/utils/__init__.py:1-10](), [py-hftbacktest/hftbacktest/data/__init__.py:1-13]()

---

# Page: Live Trading

# Live Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [collector/src/binance/mod.rs](collector/src/binance/mod.rs)
- [collector/src/binancefuturescm/mod.rs](collector/src/binancefuturescm/mod.rs)
- [collector/src/binancefuturesum/mod.rs](collector/src/binancefuturesum/mod.rs)
- [collector/src/hyperliquid/http.rs](collector/src/hyperliquid/http.rs)
- [hftbacktest/src/backtest/data/npy/parser.rs](hftbacktest/src/backtest/data/npy/parser.rs)
- [hftbacktest/src/live/bot.rs](hftbacktest/src/live/bot.rs)
- [hftbacktest/src/live/ipc/config.rs](hftbacktest/src/live/ipc/config.rs)
- [hftbacktest/src/live/ipc/iceoryx.rs](hftbacktest/src/live/ipc/iceoryx.rs)
- [hftbacktest/src/live/mod.rs](hftbacktest/src/live/mod.rs)
- [hftbacktest/src/types.rs](hftbacktest/src/types.rs)

</details>



This page provides an overview of the live trading system in HftBacktest, which enables strategies developed in backtesting to be deployed for real-time trading on cryptocurrency exchanges. The live trading system maintains the same `Bot` trait interface as backtesting, allowing strategies to run with minimal or no code changes.

For detailed information on specific topics, see:
- IPC communication mechanism: [IPC Communication](#4.2)
- Connector implementation details: [Connector Architecture](#4.3)
- Exchange-specific integrations: [Binance Integration](#4.4), [Bybit Integration](#4.5)
- Order lifecycle in live trading: [Order Management](#4.6)
- Recording live data for backtesting: [Data Collection](#4.7)

---

## Architecture Overview

The live trading system uses a **multi-process architecture** that separates the trading strategy execution from exchange communication. This design provides isolation, fault tolerance, and low-latency inter-process communication.

### Multi-Process Design

```mermaid
graph TB
    subgraph BotProcess["Bot Process (Python or Rust)"]
        Strategy["Trading Strategy<br/>@njit decorated function"]
        LiveBot["LiveBot Instance<br/>hftbacktest/src/live/bot.rs"]
        Instruments["Instrument Collection<br/>Vec&lt;Instrument&lt;MD&gt;&gt;"]
        LocalDepth["Local Market Depth<br/>MD: MarketDepth trait"]
        LocalOrders["Local Order HashMap<br/>HashMap&lt;OrderId, Order&gt;"]
    end
    
    subgraph IPCLayer["IPC Layer (Iceoryx2)"]
        FromBotChannel["FromBot Channel<br/>LiveRequest messages"]
        ToBotChannel["ToBot Channel<br/>LiveEvent messages"]
        ZeroCopy["Zero-copy shared memory<br/>Microsecond latency"]
    end
    
    subgraph ConnectorProcess["Connector Process (Rust)"]
        ReceiveTask["run_receive_task()<br/>connector/src/main.rs:57-115"]
        PublishTask["run_publish_task()<br/>connector/src/main.rs:117-203"]
        ConnectorImpl["Connector Implementation<br/>Binance/Bybit/etc"]
        OrderManager["Order Manager<br/>Validation & Tracking"]
        FusedDepth["FusedHashMapMarketDepth<br/>Multi-stream fusion"]
    end
    
    subgraph Exchange["Exchange API"]
        PublicWS["Public WebSocket<br/>Market Data"]
        PrivateWS["Private WebSocket<br/>Account/Orders"]
        TradeWS["Trade WebSocket<br/>Execution Reports"]
        REST["REST API<br/>Order Submission"]
    end
    
    Strategy --> LiveBot
    LiveBot --> Instruments
    LiveBot --> LocalDepth
    LiveBot --> LocalOrders
    
    LiveBot --> FromBotChannel
    ToBotChannel --> LiveBot
    
    FromBotChannel --> ZeroCopy
    ZeroCopy --> ToBotChannel
    
    ZeroCopy --> ReceiveTask
    PublishTask --> ZeroCopy
    
    ReceiveTask --> OrderManager
    ReceiveTask --> ConnectorImpl
    
    ConnectorImpl --> FusedDepth
    ConnectorImpl --> OrderManager
    FusedDepth --> PublishTask
    OrderManager --> PublishTask
    
    ConnectorImpl --> REST
    PublicWS --> ConnectorImpl
    PrivateWS --> ConnectorImpl
    TradeWS --> ConnectorImpl
```

**Process Separation Benefits:**
- **Isolation**: Strategy logic runs independently from network I/O.
- **Fault Tolerance**: Connector crashes don't terminate the bot process.
- **Performance**: Zero-copy IPC minimizes data transfer overhead.
- **Flexibility**: Multiple bots can connect to the same connector instance.

Sources: [hftbacktest/src/live/bot.rs:192-198](), [hftbacktest/src/live/ipc/iceoryx.rs:210-230](), [hftbacktest/src/live/mod.rs:16-27]()

---

## Key Components

### LiveBot

`LiveBot<CH, MD>` implements the `Bot` trait, providing the same interface as backtesting engines. It manages local state including market depth, orders, and positions, and communicates with the connector process via an IPC channel.

| Component | Type | Location | Purpose |
|-----------|------|----------|---------|
| `LiveBot` | Struct | [hftbacktest/src/live/bot.rs:192-198]() | Main bot instance for live trading |
| `LiveBotBuilder` | Builder | [hftbacktest/src/live/bot.rs:68-168]() | Constructs `LiveBot` with instruments |
| `Instrument<MD>` | Struct | [hftbacktest/src/live/mod.rs:16-58]() | Per-instrument state (depth, orders, symbol) |
| `CH: Channel` | Trait | [hftbacktest/src/live/ipc/mod.rs:21-41]() | IPC channel abstraction |
| `IceoryxChannel` | Implementation | [hftbacktest/src/live/ipc/iceoryx.rs:210-230]() | Iceoryx2 zero-copy implementation |

**Key Methods:**

`LiveBot` implements the `Bot` trait ([hftbacktest/src/types.rs:778-962]()):
- `submit_buy_order()` / `submit_sell_order()` - Place orders [hftbacktest/src/live/bot.rs:483-503]()
- `cancel()` - Cancel existing orders [hftbacktest/src/live/bot.rs:505-520]()
- `depth()` - Access local market depth [hftbacktest/src/live/bot.rs:522-526]()
- `orders()` - Get local order hashmap [hftbacktest/src/live/bot.rs:553-557]()
- `position()` - Get current position [hftbacktest/src/live/bot.rs:538-542]()
- `elapse()` / `wait_next_feed()` - Process events [hftbacktest/src/live/bot.rs:413-481]()

Sources: [hftbacktest/src/live/bot.rs:192-656](), [hftbacktest/src/live/mod.rs:16-58](), [hftbacktest/src/types.rs:778-962]()

### Connector Process

The connector process runs independently and handles all exchange communication. It consists of two main async tasks:

| Task | Function | Responsibility |
|------|----------|----------------|
| Receive Task | `run_receive_task()` | Receives requests from bots via IPC |
| Publish Task | `run_publish_task()` | Publishes market data and order updates to bots |

**Connector Trait:**

The `Connector` trait defines the interface that all exchange implementations must follow:
- `register(&mut self, symbol: String)` - Subscribe to instrument feeds.
- `run(&mut self, tx: UnboundedSender<PublishEvent>)` - Start exchange connections.
- `submit(...)` - Submit new order (non-blocking).
- `cancel(...)` - Cancel order (non-blocking).
- `order_manager()` - Get order manager reference.

### IPC Messages

Communication between bot and connector uses two message types:

#### LiveRequest (Bot → Connector)

Defined at [hftbacktest/src/types.rs:717-727]():
- `Order { symbol, order }` - Submit or cancel order (distinguished by `order.req` field).
- `RegisterInstrument { symbol, tick_size, lot_size }` - Register trading instrument.

#### LiveEvent (Connector → Bot)

Defined at [hftbacktest/src/types.rs:127-145]():

| Variant | Fields | Purpose |
|---------|--------|---------|
| `BatchStart` | - | Marks beginning of batch event processing |
| `BatchEnd` | - | Marks end of batch |
| `Feed` | `symbol`, `event: Event` | Market data update (depth, trade) |
| `Order` | `symbol`, `order: Order` | Order status update |
| `Position` | `symbol`, `qty`, `exch_ts` | Position update |
| `Error` | `LiveError` | Error notification |

Sources: [hftbacktest/src/types.rs:127-145](), [hftbacktest/src/types.rs:717-727]()

---

## Message Flow and Event Processing

### Request Flow: Bot → Exchange

```mermaid
sequenceDiagram
    participant Strategy as "Trading Strategy"
    participant LiveBot as "LiveBot::submit_order()"
    participant IPC as "Iceoryx2 Channel"
    participant RecvTask as "Connector::run_receive_task()"
    participant ConnImpl as "Connector Implementation"
    participant REST as "Exchange REST API"
    
    Strategy->>LiveBot: submit_buy_order(asset_no, order_id, price, qty)
    LiveBot->>LiveBot: Create Order struct
    LiveBot->>LiveBot: Insert into local orders HashMap
    LiveBot->>IPC: Send LiveRequest::Order
    IPC->>RecvTask: Receive LiveRequest
    RecvTask->>ConnImpl: connector.submit(symbol, order, tx)
    ConnImpl->>REST: HTTP POST /order (async)
```

**Code Path:**
1. Strategy calls `submit_buy_order()` at [hftbacktest/src/live/bot.rs:483-503]().
2. `LiveBot::submit_order()` internal method at [hftbacktest/src/live/bot.rs:360-410]().
3. Creates `Order` struct and inserts into `instrument.orders` HashMap.
4. Sends `LiveRequest::Order` via `channel.send()` at [hftbacktest/src/live/bot.rs:402-403]().

Sources: [hftbacktest/src/live/bot.rs:360-410](), [hftbacktest/src/live/bot.rs:483-503]()

### Event Flow: Exchange → Bot

```mermaid
sequenceDiagram
    participant Exchange as "Exchange WebSocket"
    participant ConnImpl as "Connector Implementation"
    participant PubTask as "Connector::run_publish_task()"
    participant IPC as "Iceoryx2 Channel"
    participant LiveBot as "LiveBot::elapse_()"
    participant Strategy as "Trading Strategy"
    
    Exchange->>ConnImpl: Market depth update (WebSocket)
    ConnImpl->>PubTask: Send PublishEvent::LiveEvent
    PubTask->>IPC: bot_tx.send(LiveEvent::Feed)
    IPC->>LiveBot: Receive LiveEvent
    LiveBot->>LiveBot: process_event() updates local depth
    LiveBot-->>Strategy: Return from elapse() / wait_next_feed()
```

**Code Path:**
1. `LiveBot::elapse_()` at [hftbacktest/src/live/bot.rs:290-357]() receives from channel.
2. `process_event()` at [hftbacktest/src/live/bot.rs:205-288]() updates local state.
3. If the event is a `Feed` type, it updates the local `MarketDepth` at [hftbacktest/src/live/bot.rs:212-231]().

Sources: [hftbacktest/src/live/bot.rs:205-357](), [hftbacktest/src/live/ipc/iceoryx.rs:194-208]()

---

## Error Handling

The live trading system propagates errors through `LiveEvent::Error` messages containing `LiveError` structs.

### Error Types

Defined at [hftbacktest/src/types.rs:118-124]():
- `ConnectionInterrupted`: WebSocket connection lost.
- `CriticalConnectionError`: Unrecoverable connection error.
- `OrderError`: Order rejected by exchange.
- `Custom(i64)`: Implementation-specific error.

### Error Handler Registration

Register a custom error handler at bot creation ([hftbacktest/src/live/bot.rs:105-113]()):

```rust
let bot = LiveBotBuilder::new()
    .error_handler(|live_error| {
        // Handle error
        Ok(())
    })
    .build()?;
```

Sources: [hftbacktest/src/types.rs:90-124](), [hftbacktest/src/live/bot.rs:105-113]()

---

## Data Collection

HftBacktest provides collector tools to record live market data for future backtesting. These collectors handle WebSocket connections, depth snapshots, and rate-limiting.

| Collector | Source File | Features |
|-----------|-------------|----------|
| Binance | [collector/src/binance/mod.rs:78-99]() | Handles `depthUpdate`, fetches snapshots on gaps |
| Binance Futures (UM/CM) | [collector/src/binancefuturesum/mod.rs:79-100]() | Specific logic for USD-M and COIN-M futures |
| Hyperliquid | [collector/src/hyperliquid/http.rs:93-146]() | Custom JSON ping/pong, automatic reconnection |

Collectors use a `Throttler` to manage exchange rate limits when fetching snapshots [collector/src/binance/mod.rs:88-91]().

Sources: [collector/src/binance/mod.rs:1-100](), [collector/src/hyperliquid/http.rs:1-147]()

---

# Page: Live Trading Overview

# Live Trading Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hftbacktest/src/live/bot.rs](hftbacktest/src/live/bot.rs)
- [hftbacktest/src/live/mod.rs](hftbacktest/src/live/mod.rs)
- [hftbacktest/src/types.rs](hftbacktest/src/types.rs)
- [py-hftbacktest/src/backtest.rs](py-hftbacktest/src/backtest.rs)
- [py-hftbacktest/src/lib.rs](py-hftbacktest/src/lib.rs)
- [py-hftbacktest/src/live.rs](py-hftbacktest/src/live.rs)

</details>



This document provides an overview of the live trading system in HftBacktest, explaining the architectural design, the differences between `LiveBot` and backtesting components, and the separation between bot logic and exchange connectivity.

The live trading system enables the same strategy code used in backtesting to execute against real exchange APIs with minimal modification. This unified codebase approach reduces the gap between simulation and production deployment.

## System Architecture

HftBacktest's live trading system uses a **multi-process architecture** that separates trading logic from exchange connectivity. This design provides isolation, stability, and allows multiple bots to share a single exchange connection.

```mermaid
graph TB
    subgraph BOT_PROC["Bot Process (Python/Rust)"]
        STRATEGY["Strategy Code<br/>(@njit function)"]
        LIVEBOT["LiveBot instance"]
        DEPTH_LOCAL["Local MarketDepth"]
        ORDERS_LOCAL["Local Orders HashMap"]
    end
    
    subgraph IPC_LAYER["IPC Layer (Iceoryx2)"]
        FROM_BOT["FromBot Channel<br/>(LiveRequest)"]
        TO_BOT["ToBot Channel<br/>(LiveEvent)"]
    end
    
    subgraph CONN_PROC["Connector Process (Rust)"]
        RECV_TASK["Receive Task"]
        PUB_TASK["Publish Task"]
        CONNECTOR["Connector impl"]
        ORDER_MGR["OrderManager"]
    end
    
    subgraph EXCHANGE["Exchange API"]
        WS["WebSockets<br/>(Public/Private)"]
        REST["REST API<br/>(Orders)"]
    end
    
    STRATEGY --> LIVEBOT
    LIVEBOT --> DEPTH_LOCAL
    LIVEBOT --> ORDERS_LOCAL
    LIVEBOT --> FROM_BOT
    TO_BOT --> LIVEBOT
    
    FROM_BOT --> RECV_TASK
    RECV_TASK --> CONNECTOR
    
    CONNECTOR --> WS
    CONNECTOR --> REST
    
    ORDER_MGR --> PUB_TASK
    PUB_TASK --> TO_BOT
```

**Multi-Process Live Trading Architecture**

The system consists of two independent processes:

| Process | Executable | Purpose | Key Components |
|---------|-----------|---------|----------------|
| Bot Process | User's Python/Rust program | Executes trading strategy | `LiveBot`, `Instrument`, strategy function |
| Connector Process | Exchange-specific binary | Manages exchange connectivity | `Connector` trait implementations, WebSocket streams |

Sources: [hftbacktest/src/live/bot.rs:170-198](), [hftbacktest/src/live/bot.rs:192-198]()

## LiveBot vs Backtest

The `LiveBot` struct implements the same `Bot` trait as backtesting components, enabling strategy code to run unchanged in both environments. However, the internal implementations differ significantly.

### Interface Compatibility

Both `LiveBot` and backtest components expose identical methods through the `Bot` trait:

| Method Category | Methods | Purpose |
|----------------|---------|---------|
| Time Management | `current_timestamp()`, `elapse()`, `wait_next_feed()` | Control time progression |
| Market Data | `depth()`, `last_trades()` | Access market information |
| Order Management | `submit_buy_order()`, `submit_sell_order()`, `cancel()`, `modify()` | Execute orders |
| State Queries | `position()`, `orders()`, `state_values()` | Query account state |

Sources: [hftbacktest/src/types.rs:777-897](), [hftbacktest/src/live/bot.rs:413-656](), [py-hftbacktest/src/live.rs:34-233]()

### Implementation Differences

```mermaid
graph TB
    subgraph BACKTEST["Backtest Implementation"]
        BT_ASSET["Asset struct"]
        BT_LOCAL["LocalProcessor"]
        BT_EXCH["ExchangeProcessor"]
        BT_EVENTSET["EventSet (priority queue)"]
        
        BT_ASSET --> BT_LOCAL
        BT_ASSET --> BT_EXCH
        BT_LOCAL --> BT_EVENTSET
        BT_EXCH --> BT_EVENTSET
    end
    
    subgraph LIVE["LiveBot Implementation"]
        LB_INST["Instrument struct"]
        LB_DEPTH["MarketDepth"]
        LB_ORDERS["HashMap&lt;OrderId, Order&gt;"]
        LB_CHANNEL["Channel (IPC)"]
        
        LB_INST --> LB_DEPTH
        LB_INST --> LB_ORDERS
        LB_INST --> LB_CHANNEL
    end
    
    STRATEGY["Strategy Code<br/>(Bot Trait)"] --> BACKTEST
    STRATEGY --> LIVE
```

**Backtest vs Live Implementation**

| Aspect | Backtest | LiveBot |
|--------|----------|---------|
| Time Source | Historical data timestamps | System clock (`Utc::now()`) |
| Market Data | Pre-recorded NPZ files | Real-time WebSocket streams via IPC |
| Order Execution | Simulated via `ExchangeProcessor` | Real exchange via REST/WebSocket |
| Latency | Modeled via `LatencyModel` | Actual network latency |
| State Management | Local state + Exchange state | `Instrument` state synced via IPC |

Sources: [hftbacktest/src/live/bot.rs:200-289](), [py-hftbacktest/src/backtest.rs:12-250](), [py-hftbacktest/src/live.rs:12-250]()

## Connector-Bot Separation

The separation between bot logic and exchange connectivity is a core architectural decision.

### Communication Protocol

The bot and connector processes communicate via an IPC `Channel` (typically `IceoryxUnifiedChannel`) using two message types:

**LiveRequest** (Bot → Connector):
Sent by the bot to request actions from the exchange.
- `RegisterInstrument`: Registers a symbol with its `tick_size` and `lot_size`. [hftbacktest/src/types.rs:721-727]()
- `Order`: Submits an `OrderRequest`. [hftbacktest/src/types.rs:718-720]()

**LiveEvent** (Connector → Bot):
Sent by the connector to update the bot on market or account state. [hftbacktest/src/types.rs:128-145]()
- `Feed`: Market data updates (Price/Qty).
- `Order`: Order status updates (New, Filled, Canceled).
- `Position`: Account position updates.
- `Error`: Exchange or connection errors conveyed via `LiveError`. [hftbacktest/src/types.rs:91-115]()

Sources: [hftbacktest/src/types.rs:716-727](), [hftbacktest/src/types.rs:128-145](), [hftbacktest/src/live/bot.rs:147-158]()

## Bot Process Components

### LiveBot Structure

The `LiveBot` struct coordinates with the connector process through an IPC channel:

| Field | Type | Purpose |
|-------|------|---------|
| `id` | `u64` | Unique bot identifier for IPC routing. |
| `channel` | `CH` | IPC implementation (e.g., `IceoryxUnifiedChannel`). |
| `instruments` | `Vec<Instrument<MD>>` | Local state for each registered asset. |
| `error_handler` | `Option<ErrorHandler>` | Callback for `LiveError` events. |

Sources: [hftbacktest/src/live/bot.rs:192-198](), [py-hftbacktest/src/live.rs:12-13]()

### Instrument State

Each `Instrument` maintains the local view of the market and account:

```mermaid
graph TB
    INST["Instrument&lt;MD&gt;"]
    INST --> DEPTH["depth: MD<br/>(Local MarketDepth copy)"]
    INST --> TRADES["last_trades: Vec&lt;Event&gt;<br/>(Trade history)"]
    INST --> ORDERS["orders: HashMap&lt;OrderId, Order&gt;<br/>(Active orders)"]
    INST --> STATE["state: StateValues<br/>(Position/Balance)"]
```

Sources: [hftbacktest/src/live/mod.rs:16-27](), [hftbacktest/src/live/mod.rs:29-58]()

### Event Processing

The `LiveBot` processes incoming events in the `process_event` method. It updates local depth for `LOCAL_BID_DEPTH_EVENT` and `LOCAL_ASK_DEPTH_EVENT`, and tracks trade events like `LOCAL_BUY_TRADE_EVENT`.

Sources: [hftbacktest/src/live/bot.rs:205-288](), [hftbacktest/src/types.rs:198-226]()

## Deployment Considerations

### Instrument Registration

During initialization, the `LiveBotBuilder` registers instruments with the connector. This ensures the connector starts streaming the necessary symbols and synchronizes tick/lot sizes.

Sources: [hftbacktest/src/live/bot.rs:141-158](), [hftbacktest/src/live/bot.rs:81-132]()

### Error Handling

Errors from the exchange (e.g., `OrderError`, `ConnectionInterrupted`) are wrapped in `LiveError` and sent to the bot. The bot can handle these via a registered `ErrorHandler`.

Sources: [hftbacktest/src/types.rs:119-124](), [hftbacktest/src/live/bot.rs:105-113]()

---

# Page: IPC Communication

# IPC Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [collector/src/binance/mod.rs](collector/src/binance/mod.rs)
- [collector/src/binancefuturescm/mod.rs](collector/src/binancefuturescm/mod.rs)
- [collector/src/binancefuturesum/mod.rs](collector/src/binancefuturesum/mod.rs)
- [collector/src/hyperliquid/http.rs](collector/src/hyperliquid/http.rs)
- [hftbacktest/src/backtest/data/npy/parser.rs](hftbacktest/src/backtest/data/npy/parser.rs)
- [hftbacktest/src/live/bot.rs](hftbacktest/src/live/bot.rs)
- [hftbacktest/src/live/ipc/config.rs](hftbacktest/src/live/ipc/config.rs)
- [hftbacktest/src/live/ipc/iceoryx.rs](hftbacktest/src/live/ipc/iceoryx.rs)
- [hftbacktest/src/live/ipc/mod.rs](hftbacktest/src/live/ipc/mod.rs)
- [hftbacktest/src/live/mod.rs](hftbacktest/src/live/mod.rs)
- [hftbacktest/src/types.rs](hftbacktest/src/types.rs)

</details>



## Purpose and Scope

This document describes the Inter-Process Communication (IPC) layer used in HftBacktest's live trading system. The IPC mechanism enables zero-copy message passing between the bot process (where trading strategies run) and connector processes (which interface with exchanges). This architectural separation provides fault isolation and performance benefits.

For information about configuring live trading bots, see [Live Trading Overview](#4.1). For details on specific connector implementations, see [Connector Architecture](#4.3).

## Architecture Overview

The live trading system uses a multi-process architecture where the bot and connector run in separate processes that communicate via shared memory IPC based on **iceoryx2**.

### Process Separation Model

```mermaid
graph TB
    subgraph BotProcess["Bot Process (Strategy)"]
        Strategy["Trading Strategy"]
        LiveBot["LiveBot<br/>hftbacktest::live::bot::LiveBot"]
        BotChannel["IceoryxUnifiedChannel<br/>hftbacktest::live::ipc::iceoryx"]
    end
    
    subgraph IPCLayer["IPC Layer - iceoryx2"]
        SHM["Shared Memory<br/>Zero-Copy Buffers"]
        ToBotService["ToBot Service<br/>{name}/ToBot"]
        FromBotService["FromBot Service<br/>{name}/FromBot"]
    end
    
    subgraph ConnectorProcess["Connector Process"]
        ReceiveTask["Receive Task<br/>LiveRequest Handler"]
        PublishTask["Publish Task<br/>LiveEvent Publisher"]
        ConnectorImpl["Connector Implementation<br/>Binance/Bybit/Hyperliquid"]
    end
    
    subgraph Exchange["Exchange"]
        ExchangeAPI["Exchange API<br/>WebSocket + REST"]
    end
    
    Strategy --> LiveBot
    LiveBot --> BotChannel
    BotChannel -->|"LiveRequest<br/>(Order, RegisterInstrument)"| FromBotService
    FromBotService --> SHM
    SHM --> FromBotService
    FromBotService --> ReceiveTask
    
    ReceiveTask --> ConnectorImpl
    ConnectorImpl --> PublishTask
    PublishTask -->|"LiveEvent<br/>(Feed, Order, Position)"| ToBotService
    ToBotService --> SHM
    SHM --> ToBotService
    ToBotService --> BotChannel
    
    ConnectorImpl <--- ExchangeAPI
```

**Sources:** [hftbacktest/src/live/bot.rs:170-198](), [hftbacktest/src/live/ipc/iceoryx.rs:249-284]()

The bot and connector processes communicate through named iceoryx2 services. Each connector is identified by a unique name, and two pub-sub services are created:
- `{name}/FromBot`: Bot sends `LiveRequest` messages to connector.
- `{name}/ToBot`: Connector sends `LiveEvent` messages to bot.

This separation provides:
- **Fault Isolation**: Connector crashes do not cause the bot process to crash.
- **Zero-Copy Performance**: Messages are passed via shared memory without serialization overhead using iceoryx2's `loan_slice_uninit` mechanism. [hftbacktest/src/live/ipc/iceoryx.rs:170-182]()
- **Multi-Bot Support**: Multiple bot processes can connect to the same connector service. [hftbacktest/src/live/ipc/config.rs:6-7]()

## Message Protocol

The IPC layer uses two primary message types defined in the system protocol.

### LiveRequest Messages

`LiveRequest` represents requests from the bot to the connector:

- **`Order`**: Submit a new order or cancel an existing order.
- **`RegisterInstrument`**: Add an instrument for trading. The connector will subscribe to market data and send current state (orders, positions, market depth) to the bot. [hftbacktest/src/live/bot.rs:139-158]()

### LiveEvent Messages

`LiveEvent` represents events from the connector to the bot:

- **`BatchStart`/`BatchEnd`**: Delimits a batch of related events that should be processed together. [hftbacktest/src/types.rs:129-130]()
- **`Feed`**: Market data event (depth update, trade, BBO change). [hftbacktest/src/types.rs:131-134]()
- **`Order`**: Order state update (new, filled, canceled, rejected). [hftbacktest/src/types.rs:135-138]()
- **`Position`**: Position update from the exchange. [hftbacktest/src/types.rs:139-143]()
- **`Error`**: Error notification conveyed through `LiveError`. [hftbacktest/src/types.rs:144-144]()

**Sources:** [hftbacktest/src/types.rs:126-145]()

## Channel Structure

The IPC implementation uses iceoryx2's publish-subscribe pattern with custom headers for message routing.

### CustomHeader and Message Routing

```mermaid
graph TB
    subgraph "hftbacktest::live::ipc::iceoryx::CustomHeader"
        ID["id: u64<br/>(Bot ID or TO_ALL)"]
        LEN["len: usize<br/>(Bincode Payload Length)"]
    end
    
    subgraph "Routing Logic in IceoryxUnifiedChannel::recv_timeout"
        CheckID["Check header.id"]
        ToAll["id == 0 (TO_ALL)"]
        ToSpecific["id == self.id"]
        Ignore["Ignore Message"]
        Process["Process Message"]
        
        CheckID --> ToAll
        CheckID --> ToSpecific
        CheckID --> Ignore
        ToAll --> Process
        ToSpecific --> Process
    end
```

**Sources:** [hftbacktest/src/live/ipc/iceoryx.rs:34-39](), [hftbacktest/src/live/ipc/iceoryx.rs:326-348]()

The `CustomHeader` struct is marked `#[repr(C)]` and `#[derive(ZeroCopySend)]`, enabling it to be transmitted via shared memory. The `id` field enables message routing:
- `id = 0` (or `TO_ALL` constant): Message broadcast to all bots. [hftbacktest/src/live/ipc/mod.rs:12-12]()
- `id = bot_id`: Message targeted to a specific bot.

### IceoryxBuilder Pattern

The `IceoryxBuilder` constructs sender/receiver pairs with proper service configuration:

When `bot=true`:
- Sender publishes to `{name}/FromBot` service.
- Receiver subscribes to `{name}/ToBot` service.

**Sources:** [hftbacktest/src/live/ipc/iceoryx.rs:82-104](), [hftbacktest/src/live/ipc/iceoryx.rs:123-145]()

### Service Configuration

Services are created with specific limits defined in `ChannelConfig`:

| Parameter | Default Value | Source |
|-----------|---------------|---------|
| `max_bots` | `200` | [hftbacktest/src/live/ipc/config.rs:6-6]() |
| `buffer_size` | `10000` | [hftbacktest/src/live/ipc/config.rs:7-7]() |
| `MAX_PAYLOAD_SIZE` | `512` bytes | [hftbacktest/src/live/ipc/config.rs:5-5]() |

## Channel Implementation

The IPC layer provides abstraction layers over iceoryx2's primitives via the `Channel` trait. [hftbacktest/src/live/ipc/mod.rs:15-31]()

### Core Components

- **`IceoryxSender<T>`**: Generic wrapper around `iceoryx2::port::publisher::Publisher`. It loans a slice, encodes the data using `bincode`, and sends it. [hftbacktest/src/live/ipc/iceoryx.rs:160-183]()
- **`IceoryxReceiver<T>`**: Generic wrapper around `iceoryx2::port::subscriber::Subscriber`. It decodes the `bincode` payload from the shared memory sample. [hftbacktest/src/live/ipc/iceoryx.rs:185-208]()
- **`IceoryxChannel`**: Pairs a sender and receiver with a `symbol_to_inst_no` mapping to translate exchange symbols to internal instrument indices. [hftbacktest/src/live/ipc/iceoryx.rs:210-214]()
- **`IceoryxUnifiedChannel`**: Supports multiple connectors in a single bot by multiplexing several `IceoryxChannel` instances. [hftbacktest/src/live/ipc/iceoryx.rs:249-254]()

### IceoryxUnifiedChannel Implementation

The `IceoryxUnifiedChannel` implements the `Channel` trait:

1. **`build()`**: Groups instruments by connector name and creates unique `IceoryxChannel` instances. [hftbacktest/src/live/ipc/iceoryx.rs:287-324]()
2. **`recv_timeout()`**: Performs round-robin polling across all unique channels. It uses `node.wait(Duration::from_micros(1))` to check for events without heavy blocking. [hftbacktest/src/live/ipc/iceoryx.rs:326-369]()
3. **`send()`**: Routes a `LiveRequest` to the specific connector associated with the given instrument index. [hftbacktest/src/live/ipc/iceoryx.rs:371-379]()

## Configuration

IPC behavior is configured through environment variables or a TOML file.

| Parameter | Description |
|-----------|-------------|
| `HFTBACKTEST_CHANNEL_CONFIG` | Environment variable pointing to a TOML config file. [hftbacktest/src/live/ipc/config.rs:17-17]() |
| `buffer_size` | The number of samples the subscriber buffer can hold. [hftbacktest/src/live/ipc/config.rs:11-11]() |
| `max_bots` | Maximum number of bots that can connect to a single connector. [hftbacktest/src/live/ipc/config.rs:12-12]() |

**Sources:** [hftbacktest/src/live/ipc/config.rs:1-34]()

## Usage Patterns

### Bot-side: Event Processing Loop

The `LiveBot` uses the channel to receive events and updates its internal state (market depth, orders, positions).

```mermaid
sequenceDiagram
    participant S as Strategy
    participant B as LiveBot
    participant C as IceoryxUnifiedChannel
    participant K as Connector
    
    S->>B: elapse(duration)
    B->>C: recv_timeout(id, timeout)
    C->>K: (iceoryx2 shared memory)
    K-->>C: LiveEvent::Feed
    C-->>B: (inst_no, LiveEvent)
    B->>B: process_event(ev)
    B->>B: update_depth / update_orders
    B-->>S: ElapseResult::MarketFeed
```

**Sources:** [hftbacktest/src/live/bot.rs:205-288](), [hftbacktest/src/live/bot.rs:290-357]()

### Connector-side: Message Distribution

Connectors typically broadcast market data (`LiveEvent::Feed`) to all bots using `TO_ALL` (ID 0) to minimize memory usage and overhead. Private events like `LiveEvent::Order` or `LiveEvent::Position` are sent to specific bot IDs.

**Sources:** [hftbacktest/src/live/ipc/mod.rs:12-12](), [hftbacktest/src/live/ipc/iceoryx.rs:169-182]()

---

# Page: Connector Architecture

# Connector Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [connector/README.md](connector/README.md)
- [connector/src/bybit/mod.rs](connector/src/bybit/mod.rs)
- [connector/src/connector.rs](connector/src/connector.rs)
- [connector/src/main.rs](connector/src/main.rs)
- [connector/src/utils.rs](connector/src/utils.rs)
- [hftbacktest/src/backtest/data/npy/mod.rs](hftbacktest/src/backtest/data/npy/mod.rs)

</details>



## Purpose and Scope

This document describes the architecture of the connector process in the live trading system. The connector is responsible for interfacing with cryptocurrency exchanges, managing WebSocket connections for market data and order updates, executing orders via REST API, and maintaining consistent state across multiple bot processes through IPC.

For information about how bots communicate with connectors via IPC, see [IPC Communication](#4.2). For exchange-specific implementation details, see [Binance Integration](#4.4) and [Bybit Integration](#4.5).

---

## Overview

The connector operates as a separate process from the trading bot, providing isolation between strategy execution and exchange communication. This separation allows multiple bot instances to share a single connector, improves fault tolerance, and enables the connector to maintain persistent state (market depth, orders, positions) independent of any individual bot's lifecycle [connector/README.md:2-5]().

**Multi-Process Design**

```mermaid
graph TB
    subgraph "Bot Process(es)"
        BOT1["LiveBot Instance 1"]
        BOT2["LiveBot Instance 2"]
        BOTn["LiveBot Instance N"]
    end
    
    subgraph "Connector Process"
        MAIN["main()<br/>connector/src/main.rs"]
        RECV["run_receive_task()<br/>Processes LiveRequest"]
        PUB["run_publish_task()<br/>Broadcasts LiveEvent"]
        
        CONN["Box&lt;dyn Connector&gt;<br/>Exchange Implementation"]
        OM["OrderManager<br/>Order State Tracking"]
        DEPTH["HashMap&lt;String, FusedHashMapMarketDepth&gt;<br/>Multi-Stream Fusion"]
        POS["HashMap&lt;String, Position&gt;<br/>Position Tracking"]
    end
    
    subgraph "IPC Layer"
        CH_FROM["IceoryxChannel<br/>FromBot"]
        CH_TO["IceoryxChannel<br/>ToBot"]
    end
    
    subgraph "Exchange"
        PUB_WS["Public WebSocket<br/>Market Data"]
        PRIV_WS["Private WebSocket<br/>Account Updates"]
        TRADE_WS["Trade WebSocket<br/>Execution Reports"]
        REST["REST API<br/>Order Submission"]
    end
    
    BOT1 --> CH_FROM
    BOT2 --> CH_FROM
    BOTn --> CH_FROM
    
    CH_FROM --> RECV
    RECV --> CONN
    RECV --> PUB
    
    PUB --> CH_TO
    
    CH_TO --> BOT1
    CH_TO --> BOT2
    CH_TO --> BOTn
    
    CONN --> OM
    CONN --> REST
    
    PUB_WS --> CONN
    PRIV_WS --> CONN
    TRADE_WS --> CONN
    
    PUB --> DEPTH
    PUB --> POS
    
    DEPTH --> CH_TO
    POS --> CH_TO
```

Sources: [connector/src/main.rs:57-317](), [connector/src/connector.rs:10-59]()

The connector process consists of two main asynchronous tasks running concurrently:

1. **Receive Task**: Listens for `LiveRequest` messages from bots via IPC and dispatches them to the appropriate connector implementation [connector/src/main.rs:57-115]().
2. **Publish Task**: Receives `PublishEvent` messages from the connector and broadcasts `LiveEvent` messages to subscribed bots [connector/src/main.rs:117-203]().

---

## Main Components

### Entry Point and Initialization

The connector process starts from `main()` which parses command-line arguments using `clap`, loads configuration, and initializes the appropriate connector implementation [connector/src/main.rs:334-445]().

**Connector Initialization Flow**

```mermaid
graph LR
    MAIN["main()<br/>Parse Args"] --> LOAD["Load Config<br/>read_to_string()"]
    LOAD --> BUILD["ConnectorBuilder::build_from()<br/>binancefutures/bybit/binancespot"]
    BUILD --> RUN["connector.run()<br/>Start WebSocket Tasks"]
    RUN --> SPAWN["Spawn Threads<br/>receive_task + publish_task"]
```

Sources: [connector/src/main.rs:334-445]()

The connector is selected based on the command-line argument and constructed from a TOML configuration file:

| Command-Line Value | Connector Type | WebSocket Streams | Configuration |
|-------------------|----------------|-------------------|---------------|
| `binancefutures` | `BinanceFutures` | Public, Private | API Key, Secret, URLs |
| `bybit` | `Bybit` | Public, Private, Trade | API Key, Secret, Category |
| `binancespot` | `BinanceSpot` | Public, Private | API Key, Secret, URLs |

Sources: [connector/src/main.rs:382-415](), [connector/src/bybit/mod.rs:105-114]()

### Receive Task

The `run_receive_task` processes incoming `LiveRequest` messages from bots and routes them to the connector implementation [connector/src/main.rs:57-115]().

**Receive Task Message Processing**

```mermaid
stateDiagram-v2
    [*] --> WaitRequest: node.wait()
    WaitRequest --> ProcessRequest: bot_rx.receive()
    
    ProcessRequest --> HandleOrder: LiveRequest::Order
    ProcessRequest --> HandleRegister: LiveRequest::RegisterInstrument
    
    HandleOrder --> SubmitNew: Status::New
    HandleOrder --> SubmitCancel: Status::Canceled
    HandleOrder --> Error: Invalid Status
    
    SubmitNew --> Connector: connector.submit()
    SubmitCancel --> Connector: connector.cancel()
    
    HandleRegister --> NotifyPublish: pub_tx.send()
    HandleRegister --> Subscribe: connector.register()
    
    Connector --> WaitRequest
    NotifyPublish --> WaitRequest
    Subscribe --> WaitRequest
    Error --> WaitRequest
```

Sources: [connector/src/main.rs:57-115]()

Key responsibilities:
- Receives `LiveRequest::Order` messages with `Status::New` → calls `connector.submit()` [connector/src/main.rs:77-80]().
- Receives `LiveRequest::Order` messages with `Status::Canceled` → calls `connector.cancel()` [connector/src/main.rs:81-84]().
- Receives `LiveRequest::RegisterInstrument` → notifies publish task and calls `connector.register()` [connector/src/main.rs:89-105]().
- Runs in a tight loop with 1μs cycle time using `node.wait()` [connector/src/main.rs:68-69]().

### Publish Task

The `run_publish_task` receives events from the connector implementation and broadcasts them to bots, while maintaining shared state like market depth and positions [connector/src/main.rs:117-203]().

**Publish Task State Management**

```mermaid
graph TB
    RX["rx: UnboundedReceiver&lt;PublishEvent&gt;"] --> SELECT["select! loop"]
    SELECT --> HandleRegister["RegisterInstrument"]
    SELECT --> HandleEvent["LiveEvent"]
    SELECT --> HandleBatch["BatchStart/BatchEnd"]
    
    HandleRegister --> SendBatch["Send BatchStart"]
    SendBatch --> SendOrders["Send Current Orders"]
    SendOrders --> SendPosition["Send Current Position"]
    SendPosition --> SendDepth["Send Market Depth Snapshot"]
    SendDepth --> SendBatchEnd["Send BatchEnd"]
    
    HandleEvent --> ProcessDepth["handle_ev()<br/>Update depth HashMap"]
    ProcessDepth --> Broadcast["bot_tx.send(TO_ALL)"]
    
    HandleBatch --> DirectSend["bot_tx.send(id)"]
    
    STATE["State"]
    STATE --> DEPTH_MAP["depth: HashMap&lt;String, FusedHashMapMarketDepth&gt;"]
    STATE --> POS_MAP["position: HashMap&lt;String, Position&gt;"]
    STATE --> OM["order_manager: Arc&lt;Mutex&lt;dyn GetOrders&gt;&gt;"]
```

Sources: [connector/src/main.rs:117-203](), [connector/src/main.rs:205-317]()

Key responsibilities:
- Maintains `HashMap<String, FusedHashMapMarketDepth>` for all registered instruments [connector/src/main.rs:123]().
- Maintains `HashMap<String, Position>` for position tracking [connector/src/main.rs:124]().
- Handles `RegisterInstrument` by sending current state (orders, positions, depth) in batch mode [connector/src/main.rs:134-185]().
- Processes `LiveEvent` through `handle_ev()` to update local state and filter stale data [connector/src/main.rs:186-191]().
- Broadcasts events to all subscribed bots using `TO_ALL` constant [connector/src/main.rs:189]().

---

## Connector Trait Interface

The `Connector` trait defines the interface that all exchange implementations must satisfy [connector/src/connector.rs:32-54]().

**Connector Trait Definition**

| Method | Purpose | Blocking? |
|--------|---------|-----------|
| `register(&mut self, symbol: String)` | Subscribe to feeds for an instrument | No |
| `order_manager(&self) -> Arc<Mutex<dyn GetOrders>>` | Return order manager for state queries | No |
| `run(&mut self, tx: UnboundedSender<PublishEvent>)` | Start all WebSocket connections | No |
| `submit(&self, symbol: String, order: Order, tx: ...)` | Submit new order | No |
| `cancel(&self, symbol: String, order: Order, tx: ...)` | Cancel existing order | No |

Sources: [connector/src/connector.rs:32-54]()

All methods are non-blocking. Responses are delivered asynchronously through the `UnboundedSender<PublishEvent>` channel.

**ConnectorBuilder Trait**

```rust
pub trait ConnectorBuilder {
    type Error: Debug;

    fn build_from(config: &str) -> Result<Self, Self::Error>
    where
        Self: Sized;
}
```

Implementations parse configuration and construct the connector with appropriate credentials and URLs [connector/src/connector.rs:23-29]().

---

## WebSocket Stream Management

Each connector implementation manages multiple WebSocket streams. The typical pattern uses separate connections for different data types to optimize latency and reliability.

### Stream Architecture (Bybit Example)

```mermaid
graph TB
    subgraph "Bybit Connector"
        BYBIT["Bybit Struct"]
        PUB_STREAM["PublicStream<br/>Market Data Feed"]
        PRIV_STREAM["PrivateStream<br/>Position & Orders"]
        TRADE_STREAM["TradeStream<br/>Order Execution"]
        
        SYM_TX["symbol_tx: Sender&lt;String&gt;<br/>Broadcast Channel"]
        ORDER_TX["order_tx: Sender&lt;OrderOp&gt;<br/>Broadcast Channel"]
    end
    
    subgraph "Public WebSocket"
        PUB_WS["wss://stream.bybit.com/v5/public/"]
    end
    
    subgraph "Private WebSocket"
        PRIV_WS["wss://stream.bybit.com/v5/private"]
    end
    
    subgraph "Trade WebSocket"
        TRADE_WS["wss://stream.bybit.com/v5/trade"]
    end
    
    BYBIT --> SYM_TX
    BYBIT --> ORDER_TX
    
    SYM_TX --> PUB_STREAM
    SYM_TX --> PRIV_STREAM
    
    ORDER_TX --> TRADE_STREAM
    
    PUB_STREAM --> PUB_WS
    PRIV_STREAM --> PRIV_WS
    TRADE_STREAM --> TRADE_WS
```

Sources: [connector/src/bybit/mod.rs:118-256]()

### Public Stream

The public stream provides market data feeds (order book updates, trades) for registered instruments [connector/src/bybit/mod.rs:128-166]().

Key characteristics:
- **Unauthenticated**: No API credentials required.
- **Dynamic Subscription**: New instruments added via broadcast channel `symbol_tx` [connector/src/bybit/mod.rs:146]().
- **Resilience**: Uses `Retry` with `ExponentialBackoff` to handle connection failures [connector/src/bybit/mod.rs:134-164]().

### Private Stream

The private stream provides account-level updates including position changes and order status updates [connector/src/bybit/mod.rs:168-221]().

Key characteristics:
- **Authenticated**: Requires API key/secret signature [connector/src/bybit/mod.rs:171-172]().
- **Account-Wide**: Receives updates for all instruments associated with the account.

### Trade Stream

The trade stream handles bidirectional order communication, specifically order submission and cancellation requests [connector/src/bybit/mod.rs:223-255]().

---

## REST API Integration

While WebSocket streams provide real-time updates, REST API is used for initialization and supplemental operations. The Bybit implementation uses a dedicated `BybitClient` for these interactions [connector/src/bybit/mod.rs:17]().

REST requests typically include:
- **Authentication**: HMAC-SHA256 signature [connector/src/utils.rs:133-142]().
- **Data Parsing**: Custom Serde visitors for robust type conversion (e.g., `from_str_to_f64`) [connector/src/utils.rs:101-108]().

---

## Order Management

The `OrderManager` tracks the lifecycle of orders and provides state queries via the `GetOrders` trait [connector/src/connector.rs:57-59]().

**Key Methods**

```rust
pub trait GetOrders {
    fn orders(&self, symbol: Option<String>) -> Vec<Order>;
}
```

This trait allows the publish task to query current orders when a bot registers an instrument [connector/src/main.rs:144]().

---

## Market Depth Fusion

The publish task uses `FusedHashMapMarketDepth` to combine market data from multiple streams with different update frequencies [connector/src/main.rs:167-182]().

**Fusion Logic**

The `handle_ev()` function processes incoming depth events and determines whether they should be published to bots based on exchange timestamps [connector/src/main.rs:205-317]().

1. **L2 Depth Update**: Full order book snapshot or delta update.
2. **L1 BBO Update**: Best bid/ask with potentially newer timestamp.

If a BBO update arrives with a newer timestamp than the L2 depth, the BBO update overwrites the L1 levels in the local depth state to prevent stale data delivery [connector/src/main.rs:218-280]().

---

## Error Handling and Connection Resilience

The connector implements comprehensive error handling to maintain reliable exchange connectivity.

### Retry Logic with Exponential Backoff

The `ExponentialBackoff` strategy handles reconnection delays [connector/src/utils.rs:179-229]().

**ExponentialBackoff Configuration**

| Parameter | Default Value | Purpose |
|-----------|--------------|---------|
| `min_delay` | 100ms | Initial retry delay [connector/src/utils.rs:195](). |
| `max_delay` | 60s | Maximum retry delay [connector/src/utils.rs:196](). |
| `factor` | 2 | Exponential growth factor [connector/src/utils.rs:192](). |
| `reset_interval` | 300s | Reset backoff after successful connection [connector/src/utils.rs:194](). |

### Utility Functions

The connector utilities provide common functionality for exchange communication:

| Function | Purpose | Source |
|----------|---------|--------|
| `sign_hmac_sha256()` | HMAC-SHA256 signature for authentication | [connector/src/utils.rs:133-142]() |
| `sign_ed25519()` | Ed25519 signature for authentication | [connector/src/utils.rs:144-148]() |
| `get_timestamp()` | Current UTC timestamp in milliseconds | [connector/src/utils.rs:150-152]() |
| `parse_depth()` | Parsing bid/ask strings into floats | [connector/src/utils.rs:156-169]() |

Sources: [connector/src/utils.rs:1-229]()

---

# Page: Binance Integration

# Binance Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [connector/examples/binancefutures.toml](connector/examples/binancefutures.toml)
- [connector/examples/binancespot.toml](connector/examples/binancespot.toml)
- [connector/src/binancefutures/market_data_stream.rs](connector/src/binancefutures/market_data_stream.rs)
- [connector/src/binancefutures/mod.rs](connector/src/binancefutures/mod.rs)
- [connector/src/binancefutures/ordermanager.rs](connector/src/binancefutures/ordermanager.rs)
- [connector/src/binancefutures/rest.rs](connector/src/binancefutures/rest.rs)
- [connector/src/binancefutures/user_data_stream.rs](connector/src/binancefutures/user_data_stream.rs)
- [connector/src/binancespot/market_data_stream.rs](connector/src/binancespot/market_data_stream.rs)
- [connector/src/binancespot/mod.rs](connector/src/binancespot/mod.rs)
- [connector/src/binancespot/msg/mod.rs](connector/src/binancespot/msg/mod.rs)
- [connector/src/binancespot/msg/rest.rs](connector/src/binancespot/msg/rest.rs)
- [connector/src/binancespot/msg/stream.rs](connector/src/binancespot/msg/stream.rs)
- [connector/src/binancespot/ordermanager.rs](connector/src/binancespot/ordermanager.rs)
- [connector/src/binancespot/rest.rs](connector/src/binancespot/rest.rs)
- [connector/src/binancespot/user_data_stream.rs](connector/src/binancespot/user_data_stream.rs)

</details>



This page provides a guide to using the Binance connectors for live trading with HftBacktest. The framework supports Binance USD-M Futures and Binance Spot markets through dedicated connector implementations.

For general live trading concepts and architecture, see [Live Trading Overview](4.1). For details on the IPC communication layer, see [IPC Communication](4.2). For information on collecting historical Binance data, see [Data Collection](4.7).

---

## Overview

The Binance integration consists of two main components:

1.  **Connector Process**: A standalone Rust executable that maintains WebSocket connections to Binance and handles REST API order submissions.
2.  **Bot Interface**: Python or Rust code using `LiveBot` to send orders and receive market data through IPC.

The connector process acts as a bridge between your trading bot and Binance's API, managing connection stability, message routing, and order lifecycle tracking via an `OrderManager`.

### System Architecture

```mermaid
graph TB
    subgraph "Bot Process"
        LIVEBOT["LiveBot"]
        STRATEGY["Trading Strategy"]
    end
    
    subgraph "IPC Layer (Iceoryx2)"
        FROMBOT["FromBot Channel<br/>LiveRequest"]
        TOBOT["ToBot Channel<br/>LiveEvent"]
    end
    
    subgraph "Connector Process (connector binary)"
        RECV["run_receive_task<br/>Processes LiveRequest"]
        PUB["run_publish_task<br/>Broadcasts LiveEvent"]
        BINANCE_CONN["BinanceFutures / BinanceSpot<br/>Connector Implementation"]
        ORDER_MGR["OrderManager"]
    end
    
    subgraph "Binance Exchange"
        PUB_WS["Public WebSocket<br/>Market Data Streams"]
        USER_WS["User Data Stream<br/>Account/Order Updates"]
        REST["REST API<br/>/fapi/v1/order or /api/v3/order"]
    end
    
    STRATEGY --> LIVEBOT
    LIVEBOT --> FROMBOT
    TOBOT --> LIVEBOT
    
    FROMBOT --> RECV
    RECV --> ORDER_MGR
    RECV --> BINANCE_CONN
    
    BINANCE_CONN --> PUB_WS
    BINANCE_CONN --> USER_WS
    BINANCE_CONN --> REST
    
    PUB_WS --> PUB
    USER_WS --> ORDER_MGR
    REST --> ORDER_MGR
    
    ORDER_MGR --> PUB
    PUB --> TOBOT
```

**Sources:** [connector/src/binancefutures/mod.rs:101-188](), [connector/src/binancespot/mod.rs:104-191]()

---

## Supported Products

HftBacktest provides two primary Binance connector variants:

| Connector Name | Product | Configuration | Symbology |
| :--- | :--- | :--- | :--- |
| `binancefutures` | USD-M Futures | `Config` struct | e.g., `btcusdt` |
| `binancespot` | Spot | `Config` struct | e.g., `btcusdt` |

**Sources:** [connector/src/binancefutures/mod.rs:87-97](), [connector/src/binancespot/mod.rs:87-100]()

---

## Configuration

Each Binance connector requires a configuration block (typically loaded from TOML) containing API credentials and endpoint URLs.

### Binance Futures Configuration
```toml
stream_url = "wss://fstream.binance.com/stream"
api_url = "https://fapi.binance.com"
api_key = "your_api_key"
secret = "your_secret"
order_prefix = "hft"
```
**Sources:** [connector/src/binancefutures/mod.rs:87-97]()

### Binance Spot Configuration
The Spot connector includes an additional `ws_api_url` for the WebSocket API (used for session logon).
```toml
stream_url = "wss://stream.binance.com:9443/stream"
api_url = "https://api.binance.com"
ws_api_url = "wss://ws-api.binance.com:443/ws-api/v3"
api_key = "your_api_key"
secret = "your_secret"
order_prefix = "hft"
```
**Sources:** [connector/src/binancespot/mod.rs:87-100]()

---

## Connector Architecture

### Market Data Streams
The `MarketDataStream` classes handle public WebSocket connections. They process `DepthUpdate` and `Trade` events, converting them into internal `LiveEvent::Feed` events.

*   **Futures**: Uses `market_data_stream::MarketDataStream` to parse `EventStream::DepthUpdate` [connector/src/binancefutures/market_data_stream.rs:65-151]().
*   **Spot**: Uses `market_data_stream::MarketDataStream` to parse `MarketEventStream::DepthUpdate` [connector/src/binancespot/market_data_stream.rs:65-151]().

If a depth update is received but the connector has no previous state, it automatically triggers a REST call to `get_depth` to initialize the order book [connector/src/binancefutures/market_data_stream.rs:72-90](), [connector/src/binancespot/market_data_stream.rs:72-90]().

### User Data Streams
The `UserDataStream` manages private account data, including positions and order execution reports.

*   **Listen Key**: For Futures, the connector requests a `listenKey` via REST [connector/src/binancefutures/user_data_stream.rs:58-60](). For Spot, it performs a `session.logon` over WebSocket using Ed25519 signatures [connector/src/binancespot/user_data_stream.rs:126-141]().
*   **Initial State**: Upon connection, both connectors call `cancel_all` and `get_position_information` to ensure the bot starts from a clean, synchronized state [connector/src/binancefutures/user_data_stream.rs:128-150](), [connector/src/binancespot/user_data_stream.rs:143-165]().

### Order Management
The `OrderManager` is a critical component that reconciles order updates from two asynchronous channels: the REST API response and the WebSocket User Data Stream.

```mermaid
sequenceDiagram
    participant Bot as LiveBot
    participant OM as OrderManager
    participant REST as Binance REST API
    participant WS as Binance User Stream
    
    Bot->>REST: submit_order()
    REST-->>OM: OrderResponse (REST)
    WS-->>OM: OrderTradeUpdate / ExecutionReport (WS)
    
    Note over OM: Reconcile based on exch_timestamp
    
    OM->>Bot: LiveEvent::Order
```

**Key Behaviors:**
*   **Deletions**: An order is only fully removed from the `OrderManager` memory once both the WebSocket and REST channels have confirmed the terminal state (Filled/Canceled) [connector/src/binancefutures/ordermanager.rs:31-42]().
*   **ID Mapping**: Maps the bot's `order_id` to the exchange's `client_order_id` using the configured `order_prefix` [connector/src/binancefutures/ordermanager.rs:44-48]().
*   **Rejection Handling**: Handles specific Binance error codes, such as `-5022` (GTX rejection) or `-2019` (Insufficient margin) [connector/src/binancefutures/ordermanager.rs:117-133]().

**Sources:** [connector/src/binancefutures/ordermanager.rs:50-109](), [connector/src/binancespot/ordermanager.rs:45-94]()

---

## Implementation Details

### Data Flow: Market Depth
1.  WebSocket message received as `EventStream::DepthUpdate` [connector/src/binancefutures/market_data_stream.rs:67]().
2.  Parsed into price/quantity tuples using `parse_depth` [connector/src/binancefutures/market_data_stream.rs:105]().
3.  Wrapped in `PublishEvent::BatchStart` and `BatchEnd` to ensure atomic updates in the bot [connector/src/binancefutures/market_data_stream.rs:107-145]().
4.  Timestamps are converted to nanoseconds (`exch_ts` from Binance milliseconds * 1,000,000) [connector/src/binancefutures/market_data_stream.rs:115]().

### Data Flow: User Trades
1.  `OrderTradeUpdate` (Futures) or `ExecutionReport` (Spot) received via WebSocket [connector/src/binancefutures/user_data_stream.rs:79](), [connector/src/binancespot/user_data_stream.rs:84]().
2.  `OrderManager` updates the local order state, checking if the update is newer than the existing state via `exch_timestamp` [connector/src/binancefutures/ordermanager.rs:72-84]().
3.  The updated `Order` object is published to the bot via `LiveEvent::Order` [connector/src/binancefutures/user_data_stream.rs:83-87]().

### Error Handling and Retries
Both connectors use an `ExponentialBackoff` retry mechanism for stream connections. If a connection is interrupted, the connector sends a `LiveEvent::Error` to the bot [connector/src/binancefutures/mod.rs:117-130](), [connector/src/binancespot/mod.rs:120-133]().

**Sources:** [connector/src/binancefutures/mod.rs:32-55](), [connector/src/binancespot/mod.rs:32-56]()

---

# Page: Bybit Integration

# Bybit Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [connector/examples/bybit.toml](connector/examples/bybit.toml)
- [connector/src/bybit/ordermanager.rs](connector/src/bybit/ordermanager.rs)
- [connector/src/bybit/private_stream.rs](connector/src/bybit/private_stream.rs)
- [connector/src/bybit/public_stream.rs](connector/src/bybit/public_stream.rs)
- [connector/src/bybit/rest.rs](connector/src/bybit/rest.rs)
- [connector/src/bybit/trade_stream.rs](connector/src/bybit/trade_stream.rs)

</details>



This page documents the Bybit connector implementation for live trading on the Bybit exchange. The connector enables real-time market data streaming, order execution, and position tracking for Bybit Linear Futures (perpetual contracts).

For information about the live trading system architecture, see [Live Trading Overview](#4.1). For details on the Binance integration, see [Binance Integration](#4.4). For order lifecycle management across all connectors, see [Order Management](#4.6).

## Overview

The Bybit connector provides three independent WebSocket connections to the Bybit V5 API:

1. **Public Stream**: Market depth (orderbook) and trade data (`public_stream.rs`). [connector/src/bybit/public_stream.rs:40-43]()
2. **Private Stream**: Position updates and execution reports (`private_stream.rs`). [connector/src/bybit/private_stream.rs:35-44]()
3. **Trade Stream**: Order submission and cancellation operations via WebSocket (`trade_stream.rs`). [connector/src/bybit/trade_stream.rs:36-42]()

The connector maintains a `BybitClient` for fetching initial snapshots (positions) and performing synchronous operations like cancelling all orders on startup. [connector/src/bybit/rest.rs:13-18]()

**Sources**: [connector/src/bybit/public_stream.rs:1-164](), [connector/src/bybit/private_stream.rs:1-67](), [connector/src/bybit/trade_stream.rs:1-59]()

## Connector Architecture

```mermaid
graph TB
    subgraph "Bybit Connector Process"
        BYBIT["Bybit Struct"]
        CLIENT["BybitClient<br/>rest.rs"]
        ORDMGR["OrderManager<br/>ordermanager.rs"]
        SYMBOLS["SharedSymbolSet<br/>Arc&lt;Mutex&lt;HashSet&lt;String&gt;&gt;&gt;"]
        
        ORDTX["order_tx<br/>broadcast::Sender&lt;OrderOp&gt;"]
    end
    
    subgraph "WebSocket Streams"
        PUBSTREAM["PublicStream<br/>public_stream.rs"]
        PRIVSTREAM["PrivateStream<br/>private_stream.rs"]
        TRADESTREAM["TradeStream<br/>trade_stream.rs"]
    end
    
    subgraph "Exchange API Endpoints"
        PUB_WS["wss://.../v5/public/linear"]
        PRIV_WS["wss://.../v5/private"]
        TRADE_WS["wss://.../v5/trade"]
        REST_API["https://api.bybit.com/v5"]
    end
    
    subgraph "Bot Communication"
        EVTX["ev_tx<br/>UnboundedSender&lt;PublishEvent&gt;"]
        IPCCH["IPC Channel"]
    end
    
    BYBIT --> CLIENT
    BYBIT --> ORDMGR
    BYBIT --> SYMBOLS
    BYBIT --> ORDTX
    
    PUBSTREAM --> PUB_WS
    PRIVSTREAM --> PRIV_WS
    TRADESTREAM --> TRADE_WS
    
    PUBSTREAM -->|"LiveEvent::Feed"| EVTX
    PRIVSTREAM -->|"LiveEvent::Order<br/>LiveEvent::Position"| EVTX
    TRADESTREAM -->|"LiveEvent::Order"| EVTX
    
    EVTX --> IPCCH
    
    ORDTX -->|"OrderOp"| TRADESTREAM
    CLIENT -.->|"cancel_all_orders"| REST_API
```

**Diagram: Bybit Connector Component Architecture**

The `Bybit` struct coordinates three asynchronous tasks. The `OrderManager` tracks all orders and maps internal `OrderId` to Bybit's `order_link_id`. [connector/src/bybit/ordermanager.rs:28-32]() The `TradeStream` acts as the execution gateway, receiving `OrderOp` commands and translating them into `TradeOp` JSON messages for the Bybit Trade WebSocket. [connector/src/bybit/trade_stream.rs:72-120]()

**Sources**: [connector/src/bybit/trade_stream.rs:92-121](), [connector/src/bybit/private_stream.rs:69-156](), [connector/src/bybit/ordermanager.rs:1-41]()

## Configuration

The Bybit connector is configured via TOML as shown in the example file:

| Field | Description |
|-------|-------------|
| `public_url` | WebSocket URL for public market data (e.g., `wss://stream.bybit.com/v5/public/linear`) |
| `private_url` | WebSocket URL for private data (e.g., `wss://stream.bybit.com/v5/private`) |
| `trade_url` | WebSocket URL for order operations (e.g., `wss://stream.bybit.com/v5/trade`) |
| `rest_url` | Base URL for REST API (e.g., `https://api.bybit.com`) |
| `category` | Product category, usually "linear" for USDT perpetuals |
| `order_prefix` | String prefix for `order_link_id` to identify orders from this bot |

**Sources**: [connector/examples/bybit.toml:1-24]()

## WebSocket Stream Management

### Public Stream

The `PublicStream` handles market data. It parses `PublicStreamMsg` and routes data based on the topic:

- **Orderbook (L1/L2)**: Maps `orderbook.1` (BBO) to `LOCAL_BID_DEPTH_BBO_EVENT` and `orderbook` (Depth) to `LOCAL_BID_DEPTH_EVENT`. [connector/src/bybit/public_stream.rs:57-134]()
- **Trades**: Maps `publicTrade` to `LOCAL_BUY_TRADE_EVENT` or `LOCAL_SELL_TRADE_EVENT` based on the trade side. [connector/src/bybit/public_stream.rs:135-160]()

### Private Stream

The `PrivateStream` manages the user's account state. Upon connection, it authenticates using HMAC-SHA256 and subscribes to `order`, `position`, and `execution` topics. [connector/src/bybit/private_stream.rs:78-91]()

- **Position Updates**: Converts Bybit position data into `LiveEvent::Position`. [connector/src/bybit/private_stream.rs:157-178]()
- **Execution Reports**: Uses `OrderManager::update_execution` to update local order state and publishes `LiveEvent::Order`. [connector/src/bybit/private_stream.rs:179-204]()
- **Initialization**: On successful subscription, it spawns a task to cancel all existing orders and fetch current positions via REST to ensure a clean state. [connector/src/bybit/private_stream.rs:114-151]()

### Trade Stream

Unlike many connectors that use REST for order placement, Bybit uses a dedicated Trade WebSocket. `TradeStream` handles:

- **Authentication**: Authenticates the connection before accepting orders. [connector/src/bybit/trade_stream.rs:69-80]()
- **Order Submission**: Receives `OrderOp` from the bot, generates a unique `req_id`, and sends a `TradeOp` message. [connector/src/bybit/trade_stream.rs:92-121]()
- **Response Handling**: Processes `order.create` and `order.cancel` responses, updating the `OrderManager` and notifying the bot of failures. [connector/src/bybit/trade_stream.rs:176-210]()

**Sources**: [connector/src/bybit/trade_stream.rs:61-158](), [connector/src/bybit/private_stream.rs:69-204]()

## Order Management

The `OrderManager` is responsible for maintaining the lifecycle of orders and mapping between system entities.

```mermaid
graph TD
    subgraph "Entity Mapping"
        ID_MAP["order_id_map<br/>HashMap&lt;SymbolOrderId, OrderLinkId&gt;"]
        ORDERS["orders<br/>HashMap&lt;OrderLinkId, OrderExt&gt;"]
    end

    subgraph "Functions"
        NEW["new_order()"]
        UPDATE["update_order()"]
        EXEC["update_execution()"]
    end

    NEW -->|"Generate link_id"| ID_MAP
    NEW -->|"Store OrderExt"| ORDERS
    UPDATE -->|"Lookup link_id"| ORDERS
    EXEC -->|"Update Price/Qty"| ORDERS
```

**Diagram: OrderManager State and Entity Mapping**

- **`new_order`**: Generates a unique `OrderLinkId` by combining the `order_prefix` with a random string. It formats the order details (price, qty) according to the asset's precision. [connector/src/bybit/ordermanager.rs:95-159]()
- **`update_order`**: Updates the order status (e.g., `Filled`, `Cancelled`) based on `PrivateOrder` messages from the exchange. If the order is no longer active, it is removed from the internal maps. [connector/src/bybit/ordermanager.rs:43-62]()
- **`update_execution`**: Updates the execution price and quantity from `Execution` reports. [connector/src/bybit/ordermanager.rs:64-77]()

**Sources**: [connector/src/bybit/ordermanager.rs:28-183]()

## REST API Client

The `BybitClient` handles essential synchronous tasks:

- **Authentication**: Implements HMAC-SHA256 signing for all requests using `X-BAPI-SIGN`, `X-BAPI-API-KEY`, and `X-BAPI-TIMESTAMP` headers. [connector/src/bybit/rest.rs:37-47]()
- **`cancel_all_orders`**: Hits `/v5/order/cancel-all` to clear the exchange state on startup. [connector/src/bybit/rest.rs:81-95]()
- **`get_position_information`**: Hits `/v5/position/list` to synchronize the bot's initial position. [connector/src/bybit/rest.rs:97-116]()

**Sources**: [connector/src/bybit/rest.rs:13-117]()

## Implementation Differences from Binance

While both connectors implement the same high-level logic, the Bybit integration has specific characteristics:

| Feature | Bybit Implementation |
|---------|----------------------|
| **Order Placement** | Uses WebSocket (`trade_stream.rs`) instead of REST. [connector/src/bybit/trade_stream.rs:116-120]() |
| **Order ID** | Relies heavily on `order_link_id` (string) for tracking. [connector/src/bybit/ordermanager.rs:20]() |
| **Price Precision** | Uses `get_precision` on `tick_size` to format price strings for the API. [connector/src/bybit/ordermanager.rs:101-124]() |
| **Heartbeats** | Requires explicit `ping` messages every 15-60 seconds across all streams. [connector/src/bybit/public_stream.rs:176-184](), [connector/src/bybit/trade_stream.rs:84-91]() |

**Sources**: [connector/src/bybit/ordermanager.rs:101-124](), [connector/src/bybit/trade_stream.rs:84-120]()

---

# Page: Order Management

# Order Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hftbacktest/examples/algo.rs](hftbacktest/examples/algo.rs)
- [hftbacktest/examples/gridtrading_live.rs](hftbacktest/examples/gridtrading_live.rs)
- [hftbacktest/examples/gridtrading_live_bybit.rs](hftbacktest/examples/gridtrading_live_bybit.rs)
- [hftbacktest/examples/live_order_error_handling.rs](hftbacktest/examples/live_order_error_handling.rs)
- [hftbacktest/examples/logging_order_latency.rs](hftbacktest/examples/logging_order_latency.rs)
- [hftbacktest/src/live/bot.rs](hftbacktest/src/live/bot.rs)
- [hftbacktest/src/live/mod.rs](hftbacktest/src/live/mod.rs)
- [hftbacktest/src/types.rs](hftbacktest/src/types.rs)
- [py-hftbacktest/hftbacktest/order.py](py-hftbacktest/hftbacktest/order.py)
- [py-hftbacktest/hftbacktest/types.py](py-hftbacktest/hftbacktest/types.py)

</details>



Order management in live trading handles the complete lifecycle of orders from submission to final execution or cancellation. This page covers order state tracking, reconciliation between local and exchange states, status transitions, and error handling in the live trading system.

For information about order execution and fill simulation in backtesting, see [Order Execution](#2.9). For details on the connector architecture that implements exchange-specific order management, see [Connector Architecture](#4.3).

**Sources:** [hftbacktest/src/types.rs:488-714](), [hftbacktest/src/live/bot.rs:1-657]()

---

## Order Data Structure

The `Order` struct represents an order throughout its lifecycle in both backtesting and live trading. In live trading, the `q` field (used for queue position modeling in backtesting) is always set to `Box::new(())`.

```mermaid
graph TB
    subgraph "Order Struct Fields"
        CORE["Core Order Properties<br/>order_id: u64<br/>price_tick: i64<br/>tick_size: f64<br/>qty: f64<br/>leaves_qty: f64"]
        
        EXEC["Execution Details<br/>exec_price_tick: i64<br/>exec_qty: f64<br/>maker: bool"]
        
        TIMING["Timestamps<br/>exch_timestamp: i64<br/>local_timestamp: i64"]
        
        STATE["Status Fields<br/>status: Status<br/>req: Status<br/>side: Side<br/>time_in_force: TimeInForce<br/>order_type: OrdType"]
        
        INTERNAL["Internal Data<br/>q: Box&lt;dyn AnyClone + Send&gt;<br/>(unused in live trading)"]
    end
    
    CORE --> ORDER["Order Instance"]
    EXEC --> ORDER
    TIMING --> ORDER
    STATE --> ORDER
    INTERNAL --> ORDER
```

**Order Status and Request Tracking**

| Field | Type | Purpose |
|-------|------|---------|
| `status` | `Status` | Current order state on exchange (New, PartiallyFilled, Filled, Canceled, Rejected, etc.) |
| `req` | `Status` | Pending request state (None, New, Canceled) indicating if a request is in-flight |
| `leaves_qty` | `f64` | Remaining unfilled quantity after partial fills |
| `exec_qty` | `f64` | Quantity filled in the most recent execution event |
| `exec_price_tick` | `i64` | Execution price in ticks for the most recent fill |

**Sources:** [hftbacktest/src/types.rs:488-556](), [hftbacktest/src/types.rs:392-407](), [py-hftbacktest/hftbacktest/order.py:63-218]()

---

## Order Lifecycle State Machine

Orders transition through well-defined states from submission to completion. The `Status` enum defines all possible order states, while the `req` field tracks pending requests.

```mermaid
stateDiagram-v2
    [*] --> None: "Order created locally"
    
    None --> New: "submit_order()<br/>req=New"
    New --> New: "Order accepted<br/>status=New, req=None"
    
    New --> PartiallyFilled: "Partial execution"
    PartiallyFilled --> PartiallyFilled: "Additional fills"
    PartiallyFilled --> Filled: "Complete fill"
    New --> Filled: "Complete fill"
    
    New --> Canceled: "cancel() successful<br/>req=Canceled → status=Canceled"
    PartiallyFilled --> Canceled: "cancel() successful"
    
    New --> Expired: "Time expiration"
    PartiallyFilled --> Expired: "Time expiration"
    
    None --> Rejected: "Validation failed"
    New --> Rejected: "Exchange rejection"
    
    New --> Replaced: "Order modified"
    
    Filled --> [*]: "Terminal state"
    Canceled --> [*]: "Terminal state"
    Expired --> [*]: "Terminal state"
    Rejected --> [*]: "Terminal state"
```

**Status Definitions**

| Status | Description | Is Active | Is Terminal |
|--------|-------------|-----------|-------------|
| `None` | Initial state, not yet submitted | No | No |
| `New` | Accepted by exchange, working | Yes | No |
| `PartiallyFilled` | Partially executed, still working | Yes | No |
| `Filled` | Completely executed | No | Yes |
| `Canceled` | Successfully canceled | No | Yes |
| `Expired` | Expired (time-based) | No | Yes |
| `Rejected` | Rejected by exchange | No | Yes |
| `Replaced` | Modified (replaced by new order) | No | Yes |

**Sources:** [hftbacktest/src/types.rs:392-407](), [hftbacktest/src/types.rs:568-582](), [py-hftbacktest/hftbacktest/order.py:24-41]()

---

## Local vs Exchange State Management

The live trading system maintains two separate order views that must be kept synchronized: the local view (bot's state) and the exchange view (connector's state).

```mermaid
sequenceDiagram
    participant Bot as "LiveBot (Local Orders)"
    participant Channel as "IPC Channel (Iceoryx2)"
    participant Recv as "Receive Task (Connector)"
    participant OrderMgr as "OrderManager (Exchange Orders)"
    participant Exchange as "Exchange (REST/WebSocket)"

    Note over Bot: "Local order tracking<br/>HashMap<OrderId, Order>"
    Note over OrderMgr: "Exchange order tracking<br/>Order validation"

    Bot->>Bot: "Create Order<br/>order_id, price, qty"
    Bot->>Bot: "Insert into local orders<br/>req=New"
    Bot->>Channel: "LiveRequest::Order"
    
    Channel->>Recv: "Receive order request"
    Recv->>OrderMgr: "new_order() validation"
    
    alt Order Valid
        OrderMgr->>OrderMgr: "Store order<br/>Generate exchange order"
        OrderMgr->>Exchange: "Submit via REST/WS"
        Exchange-->>OrderMgr: "Ack/Fill events"
        OrderMgr->>Channel: "LiveEvent::Order<br/>status=New"
        Channel->>Bot: "Order update"
        Bot->>Bot: "Update local order<br/>req=None, status=New"
    else Order Invalid
        OrderMgr->>Channel: "LiveEvent::Error<br/>OrderError"
        Channel->>Bot: "Error event"
        Bot->>Bot: "Error handler"
    end
```

**Local Order Management (Bot Side)**

The `LiveBot` maintains a `HashMap<OrderId, Order>` for each `Instrument`, tracking all orders from the bot's perspective.

**Key Methods:**
- `submit_buy_order()` / `submit_sell_order()` - Create and submit new orders. [hftbacktest/src/live/bot.rs:438-467]()
- `cancel()` - Request order cancellation. [hftbacktest/src/live/bot.rs:559-594]()
- `orders()` - Access current order map. [hftbacktest/src/live/bot.rs:544-547]()
- `clear_inactive_orders()` - Remove terminal state orders. [hftbacktest/src/live/bot.rs:596-610]()

**Sources:** [hftbacktest/src/live/bot.rs:359-410](), [hftbacktest/src/live/mod.rs:15-27]()

---

## Order Submission Process

Order submission involves multiple validation steps and asynchronous communication between bot and connector via the `LiveRequest::Order` variant.

```mermaid
graph TB
    subgraph "Bot Process"
        CHECK_ID["Check OrderId<br/>!orders.contains_key(order_id)"]
        CREATE_ORDER["Create Order Instance<br/>status=New, req=New<br/>local_timestamp=now()"]
        INSERT_LOCAL["Insert into local orders<br/>orders.insert(order_id, order)"]
        SEND_REQ["Send LiveRequest::Order<br/>via IPC channel"]
    end
    
    subgraph "Connector Process"
        RECV_REQ["Receive LiveRequest::Order"]
        VALIDATE["OrderManager Validation<br/>- Check order_id format<br/>- Validate price/qty"]
        SUBMIT_EXCH["Submit to exchange<br/>REST API call"]
    end
    
    subgraph "Exchange Response"
        EXCH_ACK["Exchange acknowledgment"]
        SEND_EVENT["Send LiveEvent::Order<br/>to bot"]
    end
    
    subgraph "Bot Process - Update"
        RECV_EVENT["Receive LiveEvent::Order"]
        UPDATE_LOCAL["Update local order<br/>order.update(&response)<br/>req=None"]
    end
    
    CHECK_ID -->|Unique| CREATE_ORDER
    CREATE_ORDER --> INSERT_LOCAL
    INSERT_LOCAL --> SEND_REQ
    SEND_REQ --> RECV_REQ
    RECV_REQ --> VALIDATE
    VALIDATE --> SUBMIT_EXCH
    SUBMIT_EXCH --> EXCH_ACK
    EXCH_ACK --> SEND_EVENT
    SEND_EVENT --> RECV_EVENT
    RECV_EVENT --> UPDATE_LOCAL
```

**Submission Methods**

The `Bot` trait defines submission methods implemented by `LiveBot`:

```rust
fn submit_buy_order(&mut self, asset_no: usize, order_id: OrderId, price: f64, qty: f64, time_in_force: TimeInForce, order_type: OrdType, wait: bool) -> Result<(), Self::Error>;
fn submit_sell_order(&mut self, asset_no: usize, order_id: OrderId, price: f64, qty: f64, time_in_force: TimeInForce, order_type: OrdType, wait: bool) -> Result<(), Self::Error>;
```

**Wait Flag Behavior:**
- `wait=false`: Method returns immediately after sending request. [hftbacktest/src/live/bot.rs:408]()
- `wait=true`: Method blocks until `LiveEvent::Order` is received via `wait_order_response`. [hftbacktest/src/live/bot.rs:405-407]()

**Sources:** [hftbacktest/src/live/bot.rs:359-410](), [hftbacktest/src/types.rs:820-878]()

---

## Order Reconciliation

The bot and connector maintain separate order state that must be reconciled through `LiveEvent::Order` updates. The reconciliation logic handles out-of-order updates and terminal state protection.

```mermaid
graph TB
    subgraph "LiveEvent::Order Processing"
        RECV_ORDER["Receive LiveEvent::Order"]
        MATCH_INST["Match Instrument<br/>by symbol"]
        LOOKUP_ORDER["Lookup in orders map<br/>entry(order.order_id)"]
    end
    
    subgraph "Existing Order Logic"
        HOOK["Call order_recv_hook()"]
        CHECK_TS["Compare exch_timestamp"]
        UPDATE_EXIST["existing.update(&order)"]
    end
    
    RECV_ORDER --> MATCH_INST
    MATCH_INST --> LOOKUP_ORDER
    LOOKUP_ORDER -->|Occupied| HOOK
    HOOK --> CHECK_TS
    CHECK_TS -->|Newer| UPDATE_EXIST
    LOOKUP_ORDER -->|Vacant| INSERT_NEW["Insert order into map"]
```

**Update Logic Protection**

The `Order::update()` method and the event processing logic implement several protections:

1. **Timestamp Ordering:** Only updates if `order.exch_timestamp >= existing.exch_timestamp`. [hftbacktest/src/types.rs:593-597]()
2. **Terminal State Protection:** Prevents updates to orders already in terminal states (Canceled, Expired, Filled). [hftbacktest/src/types.rs:586-588]()
3. **Request Clearing:** Sets `req = Status::None` when an update is received, signaling the request is no longer in-flight. [hftbacktest/src/types.rs:608]()

**Order Receive Hook**

Users can register an `order_recv_hook` in `LiveBotBuilder` to intercept order updates:

```rust
let mut hbt = LiveBotBuilder::new()
    .order_recv_hook(|req, resp| {
        // Log latency or custom state
        Ok(())
    })
    .build()?;
```

**Sources:** [hftbacktest/src/live/bot.rs:232-272](), [hftbacktest/src/types.rs:584-622](), [hftbacktest/src/live/bot.rs:115-124]()

---

## Error Handling

Order errors are conveyed via `LiveEvent::Error` using `ErrorKind::OrderError`.

```mermaid
graph TB
    subgraph "Error Sources"
        CONN_ERR["LiveEvent::Error"]
        BOT_ERR["BotError Enum"]
    end
    
    subgraph "Order Errors"
        ERR_ID["OrderIdExist"]
        ERR_NOT_FOUND["OrderNotFound"]
        ERR_STATUS["InvalidOrderStatus"]
        ERR_VAL["OrderError (Exchange)"]
    end
    
    CONN_ERR --> ERR_VAL
    BOT_ERR --> ERR_ID
    BOT_ERR --> ERR_NOT_FOUND
    BOT_ERR --> ERR_STATUS
```

**Registering Error Handler**

```rust
.error_handler(|error| {
    match error.kind {
        ErrorKind::OrderError => {
            let error_val = error.value();
            error!(?error_val, "Order rejected by exchange");
        }
        ErrorKind::ConnectionInterrupted => {
            error!("Connection lost");
        }
        _ => {}
    }
    Ok(())
})
```

**Sources:** [hftbacktest/src/types.rs:90-124](), [hftbacktest/src/live/bot.rs:38-54](), [hftbacktest/examples/live_order_error_handling.rs:29-57]()

---

## Order Latency Tracking

The `Instrument` struct tracks the most recent order latency to measure round-trip time.

| Latency Component | Code Entity | Description |
|-------------------|-------------|-------------|
| Local Send | `order.local_timestamp` | When request was sent from bot |
| Exchange TS | `order.exch_timestamp` | When exchange processed order |
| Local Receive | `last_order_latency.2` | When response arrived at bot |

The `LiveBot` updates `last_order_latency` for an instrument whenever an order response is received. [hftbacktest/src/live/bot.rs:242-247]()

**Sources:** [hftbacktest/src/live/mod.rs:25](), [hftbacktest/src/live/bot.rs:242-247](), [hftbacktest/examples/logging_order_latency.rs:16-28]()

---

## Order ID Management

Order IDs in `hftbacktest` are `u64`. [hftbacktest/src/types.rs:302](). Strategies often use price ticks as order IDs for grid trading to simplify tracking. [hftbacktest/examples/algo.rs:76-79]()

**Cancellable Criteria:**
An order is cancellable only if its status is `NEW` or `PARTIALLY_FILLED` and there is no pending request (`req == NONE`). [py-hftbacktest/hftbacktest/order.py:84-91]()

**Sources:** [hftbacktest/src/live/bot.rs:375-377](), [py-hftbacktest/hftbacktest/order.py:84-91](), [hftbacktest/examples/algo.rs:85-93]()

---

# Page: Data Collection

# Data Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [collector/src/binance/http.rs](collector/src/binance/http.rs)
- [collector/src/binance/mod.rs](collector/src/binance/mod.rs)
- [collector/src/binancefuturescm/http.rs](collector/src/binancefuturescm/http.rs)
- [collector/src/binancefuturescm/mod.rs](collector/src/binancefuturescm/mod.rs)
- [collector/src/binancefuturesum/http.rs](collector/src/binancefuturesum/http.rs)
- [collector/src/binancefuturesum/mod.rs](collector/src/binancefuturesum/mod.rs)
- [collector/src/bybit/http.rs](collector/src/bybit/http.rs)
- [collector/src/bybit/mod.rs](collector/src/bybit/mod.rs)
- [collector/src/hyperliquid/http.rs](collector/src/hyperliquid/http.rs)
- [collector/src/hyperliquid/mod.rs](collector/src/hyperliquid/mod.rs)
- [collector/src/main.rs](collector/src/main.rs)
- [hftbacktest/src/backtest/data/npy/parser.rs](hftbacktest/src/backtest/data/npy/parser.rs)
- [hftbacktest/src/live/ipc/config.rs](hftbacktest/src/live/ipc/config.rs)
- [hftbacktest/src/live/ipc/iceoryx.rs](hftbacktest/src/live/ipc/iceoryx.rs)

</details>



## Purpose and Scope

This page describes the data collection system used to record live market data from cryptocurrency exchanges for future backtesting. The collectors are independent processes that subscribe to exchange WebSocket feeds, detect data gaps, recover missing snapshots, and write properly formatted files compatible with the backtesting system.

For information about converting already-downloaded historical data (Tardis, Binance historical data), see [Data Preparation](#2.10). For information about how live trading consumes real-time market data, see [Live Trading Overview](#4.1) and [Connector Architecture](#4.3).

---

## Architecture Overview

The data collection system runs as a separate process from both the backtest and live trading systems. Collectors connect directly to exchange WebSocket feeds and write data to local files, creating a continuous feedback loop where live market data becomes historical data for backtesting.

```mermaid
graph TB
    subgraph ExchangeAPIs["Exchange APIs"]
        PUB_WS["Public WebSocket<br/>Market Depth Streams"]
        REST_API["REST API<br/>Depth Snapshots"]
    end
    
    subgraph CollectorProcess["Collector Process (main.rs)"]
        WS_CONN["WebSocket Connection Manager<br/>keep_connection()"]
        HANDLER["Message Handler<br/>handle()"]
        GAP_DET["Gap Detector<br/>prev_u_map tracking"]
        SNAP_FETCH["Snapshot Fetcher<br/>fetch_depth_snapshot()"]
        THROTTLE["Throttler<br/>Rate Limit Manager"]
        WRITER_TX["Writer Channel<br/>UnboundedSender"]
    end
    
    subgraph OutputSystem["Output System"]
        DATA_WRITER["Data Writer<br/>file::Writer"]
        FILES["Raw Data Files"]
    end
    
    PUB_WS --> WS_CONN
    WS_CONN --> HANDLER
    HANDLER --> GAP_DET
    GAP_DET -->|"Gap Detected"| SNAP_FETCH
    SNAP_FETCH --> THROTTLE
    THROTTLE --> REST_API
    REST_API --> SNAP_FETCH
    SNAP_FETCH --> WRITER_TX
    HANDLER --> WRITER_TX
    WRITER_TX --> DATA_WRITER
    DATA_WRITER --> FILES
    
    style CollectorProcess fill:#f9f9f9
    style ExchangeAPIs fill:#fff4e1
    style OutputSystem fill:#e1f5ff
```

**Collector Process Architecture**

The collector operates independently with three main responsibilities:
1. **Stream Management**: Maintains WebSocket connections to exchange feeds with automatic reconnection via `keep_connection`.
2. **Gap Detection**: Monitors sequence numbers in `handle()` to detect missing depth updates.
3. **Recovery**: Fetches depth snapshots via REST API using `fetch_depth_snapshot()` when gaps are detected.

**Key Design Features**:
- Asynchronous processing using `tokio` for handling multiple streams [collector/src/main.rs:30-31]().
- Rate limiting via `Throttler` to comply with exchange API limits [collector/src/binance/mod.rs:91]().
- Automatic snapshot recovery without data loss.
- Centralized writing via `file::Writer` [collector/src/main.rs:111]().

Sources: [collector/src/binance/mod.rs:1-100](), [collector/src/hyperliquid/http.rs:1-147](), [collector/src/main.rs:1-134]()

---

## Supported Exchanges

The collector crate provides implementations for multiple exchange connectors, each adapted to the specific WebSocket protocol and data format of the exchange.

| Exchange | CLI Argument | Streams Supported | Snapshot API |
|----------|--------|-------------------|--------------|
| **Binance Spot** | `binance` | `trade`, `bookTicker`, `depth` | `/api/v3/depth` |
| **Binance Futures USD-M** | `binancefuturesum` | `trade`, `bookTicker`, `depth` | `/fapi/v1/depth` |
| **Binance Futures Coin-M** | `binancefuturescm` | `trade`, `bookTicker`, `depth` | `/dapi/v1/depth` |
| **Bybit** | `bybit` | `orderbook`, `publicTrade` | Bybit REST API |
| **Hyperliquid** | `hyperliquid` | `trades`, `l2Book`, `bbo` | Hyperliquid WebSocket |

```mermaid
graph LR
    subgraph BinanceFamily["Binance Family"]
        BINANCE_SPOT["binance::run_collection"]
        BINANCE_UM["binancefuturesum::run_collection"]
        BINANCE_CM["binancefuturescm::run_collection"]
    end
    
    subgraph OtherExchanges["Other Exchanges"]
        BYBIT["bybit::run_collection"]
        HYPER["hyperliquid::run_collection"]
    end
    
    BINANCE_SPOT --> COMMON_PATTERN["Common Pattern:<br/>1. WebSocket subscription<br/>2. Gap detection (U/pu)<br/>3. Snapshot recovery<br/>4. Data output"]
    BINANCE_UM --> COMMON_PATTERN
    BINANCE_CM --> COMMON_PATTERN
    
    style BinanceFamily fill:#fff4e1
    style OtherExchanges fill:#e1ffe1
```

**Exchange-Specific Details**

All Binance family connectors share a common implementation pattern:
- Track the `u` (final update ID) and `U`/`pu` (first update ID) fields to detect gaps [collector/src/binance/mod.rs:31-43]().
- Use throttled REST API calls to fetch snapshots when gaps are detected [collector/src/binance/mod.rs:49-51]().
- Write both incremental updates and snapshots to the `writer_tx` channel [collector/src/binance/mod.rs:73]().

Sources: [collector/src/binance/mod.rs:1-100](), [collector/src/binancefuturesum/mod.rs:1-100](), [collector/src/binancefuturescm/mod.rs:1-100](), [collector/src/main.rs:38-105]()

---

## Data Stream Handling

### WebSocket Connection Management

Each exchange collector maintains persistent WebSocket connections with automatic reconnection. The connection lifecycle is managed by the `keep_connection` function.

```mermaid
graph TB
    START["Start"]
    CONNECT["connect()<br/>Establish WebSocket"]
    SUBSCRIBE["Subscribe to Streams<br/>Send subscription messages"]
    RECEIVE["Receive Messages<br/>read.next().await"]
    PROCESS["Process Message<br/>Send to handler"]
    ERROR_CHECK{"Connection<br/>Error?"}
    BACKOFF["Calculate Backoff<br/>Based on error count"]
    SLEEP["Sleep<br/>Exponential delay"]
    
    START --> CONNECT
    CONNECT --> SUBSCRIBE
    SUBSCRIBE --> RECEIVE
    RECEIVE --> PROCESS
    PROCESS --> RECEIVE
    RECEIVE --> ERROR_CHECK
    ERROR_CHECK -->|"Error"| BACKOFF
    BACKOFF --> SLEEP
    SLEEP --> CONNECT
    ERROR_CHECK -->|"Clean Close"| START
    
    style ERROR_CHECK fill:#ffe1e1
```

**Connection Management Features**:
- Maintains connection state across temporary network failures.
- Exponential backoff with increasing delays on failure [collector/src/hyperliquid/http.rs:131-141]().
- Resets error count after successful long-running connections (>30 seconds) [collector/src/hyperliquid/http.rs:127-129]().
- Handles WebSocket ping/pong for keepalive. Hyperliquid uses JSON ping/pong [collector/src/hyperliquid/http.rs:37-52](), while Binance uses standard WebSocket ping/pong [collector/src/binance/http.rs:66-74]().

Sources: [collector/src/hyperliquid/http.rs:93-146](), [collector/src/binance/http.rs:57-125]()

### Depth Snapshot Recovery

When gaps are detected in the incremental depth update stream, the collector automatically fetches a full depth snapshot via REST API.

**Gap Detection Logic**:

For Binance exchanges, the `handle` function monitors sequence numbers:
- `U`: First update ID in the current message [collector/src/binance/mod.rs:37-41]().
- `u`: Final update ID in the current message [collector/src/binance/mod.rs:31-35]().
- `pu`: Previous update ID (Futures only) [collector/src/binancefuturesum/mod.rs:39-43]().

The gap detection condition:
```rust
// For Spot (U field)
if prev_u.is_none() || U != *prev_u.unwrap() + 1 // [collector/src/binance/mod.rs:43]()

// For Futures (pu field)  
if prev_u.is_none() || pu != *prev_u.unwrap() // [collector/src/binancefuturesum/mod.rs:45]()
```

When a gap is detected:
1. Log warning with symbol name [collector/src/binance/mod.rs:44]().
2. Spawn async task to fetch snapshot [collector/src/binance/mod.rs:48-68]().
3. Apply `Throttler` to respect REST API rate limits [collector/src/binance/mod.rs:49]().
4. Send snapshot data through `writer_tx` [collector/src/binance/mod.rs:52]().

Sources: [collector/src/binance/mod.rs:19-76](), [collector/src/binancefuturesum/mod.rs:19-77]()

---

## Throttling and Rate Limiting

To comply with exchange API rate limits, the collector uses a `Throttler` component.

```mermaid
graph TB
    subgraph ThrottlerState["Throttler State"]
        RATE_LIMIT["rate_limit: usize<br/>Max requests per minute"]
        LAST_RESET["last_reset: Instant<br/>Window start time"]
        REQUEST_COUNT["request_count: usize<br/>Requests in current window"]
    end
    
    subgraph ThrottlerLogic["Throttler Logic"]
        EXECUTE["execute(future)"]
        CHECK_WINDOW{"Time since<br/>last_reset<br/>&gt; 60s?"}
        RESET_WINDOW["Reset window<br/>request_count = 0<br/>last_reset = now"]
        CHECK_LIMIT{"request_count<br/>&lt; rate_limit?"}
        ALLOW["Execute Request<br/>request_count += 1"]
        DENY["Return None<br/>Rate Limited"]
    end
    
    EXECUTE --> CHECK_WINDOW
    CHECK_WINDOW -->|"Yes"| RESET_WINDOW
    CHECK_WINDOW -->|"No"| CHECK_LIMIT
    RESET_WINDOW --> CHECK_LIMIT
    CHECK_LIMIT -->|"Yes"| ALLOW
    CHECK_LIMIT -->|"No"| DENY
    
    style DENY fill:#ffe1e1
    style ALLOW fill:#e1ffe1
```

**Usage in Gap Recovery**:

```rust
// [collector/src/binance/mod.rs:49-54]
match throttler_.execute(fetch_depth_snapshot(&symbol_)).await {
    Some(Ok(data)) => {
        let recv_time = Utc::now();
        let _ = writer_tx_.send((recv_time, symbol_, data));
    }
    // ...
}
```

When `None` is returned, the collector logs a warning. The gap will be detected again on the next message, triggering another attempt.

**Rate Limit Configuration**:
For Binance exchanges, the default rate limit per IP is 2,400/min. Snapshot requests (weight 20) allow for roughly 120/min. The collector sets a margin of 100/min [collector/src/binance/mod.rs:87-91]().

Sources: [collector/src/binance/mod.rs:86-91](), [collector/src/binance/mod.rs:49-67]()

---

## Running Collectors

### Process Isolation

Collectors run as separate processes from the trading system.

```mermaid
graph TB
    subgraph System["System Architecture"]
        subgraph CollectorProcs["Collector Process (main.rs)"]
            MAIN["main()"]
            WRITER["file::Writer"]
        end
        
        subgraph TradingSystem["Trading System"]
            LIVEBOT["LiveBot"]
            CONNECTOR["Connector"]
        end
        
        subgraph Storage["Data Storage"]
            RAW_FILES["Raw JSON Files"]
            NPZ_FILES["NPZ Files (after conversion)"]
        end
    end
    
    MAIN --> WRITER
    WRITER --> RAW_FILES
    RAW_FILES -.->|"Conversion Utility"| NPZ_FILES
    NPZ_FILES --> BACKTEST["Backtest Engine"]
    
    style CollectorProcs fill:#fff4e1
    style TradingSystem fill:#ffe1f5
```

**Key Architectural Points**:
- Collectors write raw JSON messages along with receive timestamps to the file system [collector/src/main.rs:120-123]().
- No IPC connection between collectors and trading bots.
- Data must be converted to the `event_dtype` NPZ format before backtesting (see [Data Preparation](#2.10)).

### Execution Flow

The `main` function in `collector/src/main.rs` parses CLI arguments and dispatches to the appropriate exchange module.

1. **CLI Parsing**: Uses `clap` to parse `path`, `exchange`, and `symbols` [collector/src/main.rs:17-28]().
2. **Channel Setup**: Creates an `unbounded_channel` for passing messages to the file writer [collector/src/main.rs:36]().
3. **Dispatch**: Spawns `run_collection` for the specified exchange [collector/src/main.rs:38-109]().
4. **Writer Loop**: Initializes `file::Writer` and enters a loop to write incoming messages until a `ctrl-c` signal is received [collector/src/main.rs:111-130]().

Sources: [collector/src/main.rs:1-134]()

---

# Page: Example Strategies

# Example Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Accelerated Backtesting.ipynb](examples/Accelerated Backtesting.ipynb)
- [examples/Fusing Depth Data.ipynb](examples/Fusing Depth Data.ipynb)
- [examples/GLFT Market Making Model and Grid Trading.ipynb](examples/GLFT Market Making Model and Grid Trading.ipynb)
- [examples/Getting Started.ipynb](examples/Getting Started.ipynb)
- [examples/High-Frequency Grid Trading.ipynb](examples/High-Frequency Grid Trading.ipynb)
- [examples/Impact of Order Latency.ipynb](examples/Impact of Order Latency.ipynb)
- [examples/Making Multiple Markets.ipynb](examples/Making Multiple Markets.ipynb)
- [examples/Market Making with Alpha - APT.ipynb](examples/Market Making with Alpha - APT.ipynb)
- [examples/Market Making with Alpha - Basis.ipynb](examples/Market Making with Alpha - Basis.ipynb)
- [examples/Market Making with Alpha - Order Book Imbalance.ipynb](examples/Market Making with Alpha - Order Book Imbalance.ipynb)

</details>



## Purpose and Scope

This page provides a reference guide to strategy implementation patterns in HftBacktest. It demonstrates how to structure high-frequency trading and market making algorithms using the framework's APIs, covering common patterns for order management, position control, alpha signal integration, and risk management. Each strategy type showcases specific techniques such as grid-based order placement, dynamic spread adjustment, multi-asset coordination, and order book imbalance modeling.

For implementation details of the Bot API methods used in these strategies, see [Bot API Reference](#3.3). For configuring backtest parameters and market models, see [Asset Configuration](#2.2). For transitioning strategies to live trading, see [Live Trading Overview](#4.1).

---

## Strategy Function Structure

All strategies in HftBacktest are implemented as functions decorated with `@njit` (Numba's no-python JIT compiler) that accept a `Bot` instance as their primary parameter. The function executes the trading logic in a loop, advancing time and responding to market events.

```mermaid
graph TB
    subgraph "Strategy Function Anatomy"
        NJIT["@njit Decorator<br/>Numba JIT Compilation"]
        FUNC["strategy_function(hbt: Bot)<br/>Main Entry Point"]
        INIT["Initialization<br/>Extract tick_size, lot_size<br/>Set parameters"]
        LOOP["Main Loop<br/>while hbt.elapse(interval) == 0"]
        LOGIC["Trading Logic<br/>Calculate signals<br/>Manage orders<br/>Control risk"]
        WAIT["Event Synchronization<br/>wait_order_response()<br/>wait_next_feed()"]
    end
    
    subgraph "Bot API Calls"
        TIME["Time Control<br/>elapse(nanos)<br/>current_timestamp"]
        MARKET["Market Data<br/>depth(asset_no)<br/>best_bid/ask<br/>mid_price"]
        STATE["Position State<br/>position(asset_no)<br/>orders(asset_no)"]
        ORDERS["Order Management<br/>submit_buy_order()<br/>submit_sell_order()<br/>cancel()"]
        UTIL["Utilities<br/>clear_inactive_orders()<br/>clear_last_trades()"]
    end
    
    NJIT --> FUNC
    FUNC --> INIT
    INIT --> LOOP
    LOOP --> LOGIC
    LOGIC --> TIME
    LOGIC --> MARKET
    LOGIC --> STATE
    LOGIC --> ORDERS
    LOGIC --> UTIL
    LOGIC --> WAIT
    WAIT --> LOOP
    
    style FUNC fill:#f9f9f9
    style LOOP fill:#f0f0f0
```

**Diagram: Strategy Function Call Flow**

The strategy function follows a standard pattern: initialization, main event loop, and periodic order management synchronized with market data updates and order responses.

Sources: [examples/Getting Started.ipynb:31-48](), [examples/High-Frequency Grid Trading.ipynb:41-118]()

---

## Common Strategy Components

The table below maps high-level strategy components to their corresponding Bot API methods and typical implementation patterns.

| Component | Bot API Methods | Purpose | Typical Usage Pattern |
|-----------|----------------|---------|----------------------|
| **Time Management** | `elapse(duration)`, `current_timestamp` | Control simulation advancement | `while hbt.elapse(100_000_000) == 0:` advances by 100ms [examples/High-Frequency Grid Trading.ipynb:51-51]() |
| **Market Data Access** | `depth(asset_no)`, `best_bid`, `best_ask`, `tick_size` | Read order book state | `depth = hbt.depth(0); mid = (depth.best_bid + depth.best_ask) / 2` [examples/Getting Started.ipynb:39-45]() |
| **Position Monitoring** | `position(asset_no)` | Track current position | `pos = hbt.position(asset_no)` [examples/High-Frequency Grid Trading.ipynb:56-56]() |
| **Order State Query** | `orders(asset_no)` | Retrieve active orders | `orders = hbt.orders(0); order_values = orders.values()` [examples/High-Frequency Grid Trading.ipynb:57-95]() |
| **Order Submission** | `submit_buy_order()`, `submit_sell_order()` | Place new orders | `hbt.submit_buy_order(asset_no, order_id, price, qty, GTX, LIMIT, False)` [examples/High-Frequency Grid Trading.ipynb:109-109]() |
| **Order Cancellation** | `cancel(asset_no, order_id, wait)` | Cancel existing orders | `hbt.cancel(asset_no, order.order_id, False)` [examples/High-Frequency Grid Trading.ipynb:104-104]() |
| **Event-Driven Updates** | `wait_next_feed(False, timeout)` | Wait for next market event | `while hbt.wait_next_feed(False, timeout) in [0, 2]:` [examples/Fusing Depth Data.ipynb:126-126]() |
| **Order Cleanup** | `clear_inactive_orders(asset_no)` | Remove filled/cancelled orders | `hbt.clear_inactive_orders(asset_no)` [examples/High-Frequency Grid Trading.ipynb:53-53]() |

Sources: [examples/High-Frequency Grid Trading.ipynb:41-118](), [examples/Getting Started.ipynb:31-48](), [examples/Fusing Depth Data.ipynb:110-151]()

---

## Strategy Pattern Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        MD["MarketDepth<br/>best_bid_tick<br/>best_ask_tick<br/>bid_depth[]<br/>ask_depth[]"]
        POS["Position State<br/>position<br/>balance<br/>fee"]
        ORDERS["Active Orders<br/>HashMap<br/>price_tick<br/>qty<br/>side"]
    end
    
    subgraph "Signal Generation Layer"
        ALPHA["Alpha Signals<br/>forecast<br/>imbalance<br/>basis<br/>APT factors"]
        VOL["Volatility Measures<br/>high-low range<br/>realized vol<br/>EWMA"]
        FAIR["Fair Value Estimation<br/>mid_price + alpha<br/>underlying + basis<br/>regression model"]
    end
    
    subgraph "Pricing Layer"
        RESERVE["Reservation Price<br/>fair_value - b*risk<br/>Inventory skew"]
        SPREAD["Spread Calculation<br/>half_spread = f(vol, inventory)<br/>GLFT model"]
        QUOTE["Quote Prices<br/>bid = reservation - spread<br/>ask = reservation + spread"]
    end
    
    subgraph "Order Management Layer"
        GRID["Grid Structure<br/>Multiple levels<br/>Queue positioning"]
        CANCEL["Cancel Logic<br/>Price moved<br/>Position limits<br/>Timeout"]
        SUBMIT["Submit Logic<br/>GTX/GTC/IOC/FOK<br/>Lot size rounding"]
    end
    
    subgraph "Risk Management Layer"
        POS_LIMIT["Position Limits<br/>max_position<br/>buy_limit_exceeded<br/>sell_limit_exceeded"]
        PRICE_PROTECT["Price Protection<br/>Stop loss triggers<br/>Market price checks"]
    end
    
    MD --> ALPHA
    MD --> VOL
    MD --> FAIR
    POS --> RESERVE
    FAIR --> RESERVE
    ALPHA --> FAIR
    
    RESERVE --> QUOTE
    VOL --> SPREAD
    SPREAD --> QUOTE
    
    QUOTE --> GRID
    QUOTE --> SUBMIT
    ORDERS --> CANCEL
    POS --> POS_LIMIT
    
    GRID --> SUBMIT
    CANCEL --> SUBMIT
    POS_LIMIT --> CANCEL
    POS_LIMIT --> SUBMIT
    
    style ALPHA fill:#f9f9f9
    style FAIR fill:#f9f9f9
    style RESERVE fill:#f0f0f0
    style POS_LIMIT fill:#f0f0f0
```

**Diagram: Strategy Component Data Flow**

This diagram illustrates the typical data flow in market making strategies, from market data inputs through signal generation, pricing, order management, and risk controls.

Sources: [examples/Market Making with Alpha - Order Book Imbalance.ipynb:101-224](), [examples/GLFT Market Making Model and Grid Trading.ipynb:106-218]()

---

## Strategy Types and Characteristics

| Strategy Type | Primary Mechanism | Key Parameters | Suitable Market Conditions |
|---------------|-------------------|----------------|---------------------------|
| **Basic Market Making** | Place bid/ask at fair price ± spread | `half_spread`, `skew` | Stable, liquid markets |
| **Grid Trading** | Multiple orders at fixed intervals | `grid_num`, `grid_interval`, `max_position` | Range-bound markets [examples/High-Frequency Grid Trading.ipynb:42-49]() |
| **GLFT Market Making** | Dynamic spread based on inventory and volatility | `gamma` (risk aversion), `sigma` (volatility), `A`, `k` (intensity) | Markets with variable volatility [examples/GLFT Market Making Model and Grid Trading.ipynb:36-62]() |
| **Multi-Asset Trading** | Coordinate orders across multiple assets | `asset_no` indexing, normalization | Diversification [examples/Making Multiple Markets.ipynb:12-20]() |
| **Order Book Imbalance** | Alpha signal from depth imbalance | `looking_depth`, `window` | Predictive depth dynamics [examples/Market Making with Alpha - Order Book Imbalance.ipynb:12-24]() |
| **APT-Based** | Fair value from arbitrage pricing theory | Factor loadings, spot-futures basis | Basis arbitrage [examples/Market Making with Alpha - APT.ipynb:12-12]() |
| **Accelerated** | Performance-optimized simulation | Precomputed fill conditions | Rapid parameter optimization [examples/Accelerated Backtesting.ipynb:11-17]() |

---

## GLFT Market Making Pattern

The Guéant–Lehalle–Fernandez-Tapia (GLFT) model implementation demonstrates dynamic pricing based on trading intensity calibration.

```mermaid
graph LR
    subgraph "Intensity Calibration"
        TRADE["last_trades(0)<br/>Market trade arrivals"]
        DEPTH_RECORDS["arrival_depth[]<br/>Record depths"]
        REGRESSION["Linear Regression<br/>Calibrate A and k"]
        VOLATILITY["Volatility Calculation<br/>np.nanstd(mid_price_chg)"]
    end
    
    subgraph "Pricing Logic"
        C_COEFF["compute_coeff()<br/>Calculate c1 and c2"]
        H_SPREAD["half_spread<br/>= c1 + 0.5*delta*c2*vol"]
        SKEW["skew<br/>= c2 * vol * adj"]
        QUOTE["Quotes<br/>bid = mid - (hs + skew*pos)<br/>ask = mid + (hs - skew*pos)"]
    end
    
    TRADE --> DEPTH_RECORDS
    DEPTH_RECORDS --> REGRESSION
    REGRESSION --> C_COEFF
    VOLATILITY --> C_COEFF
    C_COEFF --> H_SPREAD
    C_COEFF --> SKEW
    H_SPREAD --> QUOTE
    SKEW --> QUOTE
    
    style C_COEFF fill:#f9f9f9
    style QUOTE fill:#f0f0f0
```

**Diagram: GLFT Model Implementation Flow**

This pattern calibrates trading intensity from market trades and adjusts the spread and skew dynamically based on current volatility and inventory.

Sources: [examples/GLFT Market Making Model and Grid Trading.ipynb:106-218](), [examples/Impact of Order Latency.ipynb:44-84]()

---

## Order Management Loop Structure

```mermaid
graph TB
    START["Loop Start<br/>hbt.elapse(interval)"]
    CLEAR["clear_inactive_orders(asset_no)<br/>Remove filled/cancelled"]
    
    CALC["Calculate Prices<br/>bid_price_tick<br/>ask_price_tick"]
    
    ITERATE["Iterate Existing Orders<br/>orders = hbt.orders(asset_no)<br/>order_values = orders.values()"]
    
    CHECK_SIDE{"order.side"}
    
    BUY_LOGIC["Buy Order Logic<br/>Check if order_id in new_grid<br/>Mark update_bid = False if exists"]
    
    SELL_LOGIC["Sell Order Logic<br/>Check if order_id in new_grid<br/>Mark update_ask = False if exists"]
    
    CANCEL{"Needs cancel?<br/>order.cancellable AND<br/>order_id NOT in new_grid"}
    
    CANCEL_CALL["hbt.cancel(asset_no, order.order_id, False)"]
    
    SUBMIT_BID{"new_bid NOT in orders"}
    SUBMIT_ASK{"new_ask NOT in orders"}
    
    SUBMIT_BID_CALL["hbt.submit_buy_order(asset_no, id, px, qty, GTX, LIMIT, False)"]
    
    SUBMIT_ASK_CALL["hbt.submit_sell_order(asset_no, id, px, qty, GTX, LIMIT, False)"]
    
    NEXT["Next Iteration<br/>Continue loop"]
    
    START --> CLEAR
    CLEAR --> CALC
    CALC --> ITERATE
    ITERATE --> CHECK_SIDE
    
    CHECK_SIDE -->|"BUY"| BUY_LOGIC
    CHECK_SIDE -->|"SELL"| SELL_LOGIC
    
    BUY_LOGIC --> CANCEL
    SELL_LOGIC --> CANCEL
    
    CANCEL -->|"Yes"| CANCEL_CALL
    CANCEL -->|"No"| ITERATE
    CANCEL_CALL --> ITERATE
    
    ITERATE -->|"All processed"| SUBMIT_BID
    
    SUBMIT_BID -->|"Yes"| SUBMIT_BID_CALL
    SUBMIT_BID -->|"No"| SUBMIT_ASK
    SUBMIT_BID_CALL --> SUBMIT_ASK
    
    SUBMIT_ASK -->|"Yes"| SUBMIT_ASK_CALL
    SUBMIT_ASK -->|"No"| NEXT
    SUBMIT_ASK_CALL --> NEXT
    NEXT --> START
    
    style ITERATE fill:#f9f9f9
```

**Diagram: Grid Trading Order Management Flow**

The grid trading loop focuses on aligning working orders with a target price grid, canceling orders that fall outside the grid and submitting new ones to fill gaps.

Sources: [examples/High-Frequency Grid Trading.ipynb:51-118]()

---

## Strategy Examples Available

The framework provides extensive tutorial examples demonstrating these patterns:

| Tutorial | Strategy Type | Key Techniques |
|----------|---------------|----------------|
| [Basic Market Making](#5.1) | Basic market making | Simple BBO printing and order submission |
| [Grid Trading](#5.2) | Grid-based | Multiple price levels, fixed intervals |
| [GLFT Market Making](#5.3) | GLFT theoretical model | Trading intensity calibration, dynamic skew |
| [Multi-Asset Trading](#5.4) | Multi-asset | Order quantity normalization across assets |
| [Order Book Imbalance Alpha](#5.5) | Alpha integration | Standardized imbalance from market depth |
| [APT-Based Market Making](#5.6) | Factor-based pricing | Arbitrage pricing theory using spot-futures basis |
| [Data Fusion Techniques](#5.7) | Data fusion | Combining L1 BBO and L2 depth streams |
| [Accelerated Backtesting](#7.2) | Performance optimization | Precomputed fill conditions, no queue modeling |
| [Latency Impact Analysis](#7.3) | Risk analysis | Measuring strategy sensitivity to order latency |

Sources: [examples/Getting Started.ipynb](), [examples/High-Frequency Grid Trading.ipynb](), [examples/GLFT Market Making Model and Grid Trading.ipynb](), [examples/Making Multiple Markets.ipynb](), [examples/Market Making with Alpha - Order Book Imbalance.ipynb](), [examples/Market Making with Alpha - APT.ipynb](), [examples/Fusing Depth Data.ipynb](), [examples/Accelerated Backtesting.ipynb](), [examples/Impact of Order Latency.ipynb]()

---

## Key Implementation Considerations

### Order ID Management
- Use unique order IDs per order.
- A common pattern is using the price in ticks as the `order_id` for grid strategies [examples/High-Frequency Grid Trading.ipynb:79-80]().

### Position Limits
- Define `max_position` to prevent inventory blowup.
- Check current position before submitting new orders [examples/High-Frequency Grid Trading.ipynb:75-86]().

### Market Depth Implementation
- Select the appropriate market depth model (e.g., `ROIVectorMarketDepthBacktest` for strategies accessing a range of ticks) to optimize performance [examples/Fusing Depth Data.ipynb:189-189]().

### Floating Point Errors
- Prices are often 32-bit or 64-bit floats; be careful with equality checks. Rounding based on `tick_size` is recommended [examples/Getting Started.ipynb:128-128]().

Sources: [examples/High-Frequency Grid Trading.ipynb:42-118](), [examples/Getting Started.ipynb:31-48](), [examples/Fusing Depth Data.ipynb:110-151]()

---

# Page: Basic Market Making

# Basic Market Making

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/GLFT Market Making Model and Grid Trading.ipynb](examples/GLFT Market Making Model and Grid Trading.ipynb)
- [examples/Getting Started.ipynb](examples/Getting Started.ipynb)
- [examples/High-Frequency Grid Trading.ipynb](examples/High-Frequency Grid Trading.ipynb)
- [examples/Impact of Order Latency.ipynb](examples/Impact of Order Latency.ipynb)
- [examples/Making Multiple Markets - Introduction.ipynb](examples/Making Multiple Markets - Introduction.ipynb)
- [examples/Making Multiple Markets.ipynb](examples/Making Multiple Markets.ipynb)

</details>



## Purpose and Scope

This page demonstrates a simple two-sided market making strategy implemented using HftBacktest. The example shows fundamental concepts including order placement around a reservation price, position-based risk skewing, order management, and basic position limits. This serves as a foundation for understanding more advanced strategies covered in [Grid Trading](#5.2), [GLFT Market Making](#5.3), and market making with alpha signals in [Order Book Imbalance Alpha](#5.5) and [APT-Based Market Making](#5.6).

For information on configuring backtest parameters, latency models, and queue models, see the [Backtesting](#2) section.

Sources: [examples/Getting Started.ipynb:31-47](), [examples/High-Frequency Grid Trading.ipynb:41-118]()

---

## Strategy Overview

Market making is a liquidity provision strategy that involves simultaneously posting buy (bid) and sell (ask) limit orders on both sides of the order book. The strategy profits from the bid-ask spread while managing inventory risk. The basic approach consists of:

1.  **Quote Placement**: Submit limit orders at calculated bid and ask prices around a reservation price.
2.  **Reservation Price**: A fair value estimate adjusted for inventory risk and alpha signals.
3.  **Risk Management**: Skew quotes based on current position to reduce unwanted inventory accumulation.
4.  **Order Updates**: Manage existing orders by canceling and replacing when prices need adjustment.
5.  **Position Limits**: Enforce maximum position sizes to cap exposure.

Sources: [examples/GLFT Market Making Model and Grid Trading.ipynb:34-73](), [examples/High-Frequency Grid Trading.ipynb:41-51]()

---

## Strategy Components

### Reservation Price and Skewing

In basic market making, the reservation price (fair price) is often the mid-price, but it is adjusted based on the current position to manage inventory. As the position increases, the strategy skews its quotes lower to discourage further buying and encourage selling.

```python
mid_price = (depth.best_bid + depth.best_ask) / 2.0
# Skew calculation (simplified)
reservation_price = mid_price - (position * skew_factor)
```

In more advanced implementations like GLFT, the bid and ask depths are derived from the fair price using volatility ($\sigma$) and intensity parameters ($A, k$):
- $\text{bid price} = \text{fair price} - (\text{half spread} + \text{skew} \times q)$
- $\text{ask price} = \text{fair price} + (\text{half spread} - \text{skew} \times q)$

Sources: [examples/GLFT Market Making Model and Grid Trading.ipynb:57-73](), [examples/Impact of Order Latency.ipynb:170-171]()

### Quote Placement and Tick Alignment

Orders must be aligned to the asset's `tick_size`. The strategy calculates the target price and converts it to a tick integer for the `order_id` or price verification.

```python
bid_price_tick = round(bid_price / tick_size)
ask_price_tick = round(ask_price / tick_size)
```

To avoid immediate execution as a taker, the bid price is typically capped at the best bid, and the ask price is floored at the best ask.

Sources: [examples/High-Frequency Grid Trading.ipynb:77-88](), [examples/Making Multiple Markets.ipynb:155-156]()

### Order Quantity Calculation

The order quantity is calculated based on a target notional value or a fixed amount, ensuring it is a multiple of the `lot_size`.

```python
order_qty = round(notional_qty / mid_price / lot_size) * lot_size
```

Sources: [examples/High-Frequency Grid Trading.ipynb:64-64](), [examples/Making Multiple Markets.ipynb:130-131]()

---

## Bot API Methods

The strategy functions are decorated with `@njit` and interact with the backtest engine via the `hbt` object:

| Method | Purpose | File Reference |
| :--- | :--- | :--- |
| `hbt.elapse(nanos)` | Advances time and processes market events. | [examples/Getting Started.ipynb:37-37]() |
| `hbt.depth(asset_no)` | Returns the current `MarketDepth` snapshot. | [examples/Getting Started.ipynb:39-39]() |
| `hbt.position(asset_no)` | Returns the current net position for the asset. | [examples/High-Frequency Grid Trading.ipynb:56-56]() |
| `hbt.orders(asset_no)` | Returns a map of active orders. | [examples/High-Frequency Grid Trading.ipynb:57-57]() |
| `hbt.submit_buy_order(...)` | Submits a buy limit order. | [examples/High-Frequency Grid Trading.ipynb:109-109]() |
| `hbt.submit_sell_order(...)` | Submits a sell limit order. | [examples/High-Frequency Grid Trading.ipynb:114-114]() |
| `hbt.cancel(asset_no, id)` | Cancels an existing order by ID. | [examples/High-Frequency Grid Trading.ipynb:104-104]() |
| `hbt.clear_inactive_orders()`| Cleans up filled or canceled orders from the local state. | [examples/High-Frequency Grid Trading.ipynb:53-53]() |

Sources: [examples/Getting Started.ipynb:31-47](), [examples/High-Frequency Grid Trading.ipynb:53-114]()

---

## Strategy Execution Flow

```mermaid
graph TB
    START["[Strategy Loop]<br/>@njit gridtrading(hbt, recorder)"]
    ELAPSE["hbt.elapse(100_000_000)<br/>(Wait 100ms)"]
    CLEAR["hbt.clear_inactive_orders(asset_no)"]
    GET_STATE["Query Bot State:<br/>hbt.depth(asset_no)<br/>hbt.position(asset_no)<br/>hbt.orders(asset_no)"]
    
    CALC_BBO["Calculate Mid-Price:<br/>(best_bid + best_ask) / 2.0"]
    CALC_GRID["Calculate Target Prices:<br/>bid_price = floor((mid - spread) / grid) * grid<br/>ask_price = ceil((mid + spread) / grid) * grid"]
    
    subgraph "Order Management"
        ITER_ORDERS["Iterate orders.values()"]
        CANCEL_CHECK{"Order in new grid?"}
        CANCEL_OP["hbt.cancel(asset_no, order_id, False)"]
        
        SUBMIT_BID["Submit new Bids if price level empty"]
        SUBMIT_ASK["Submit new Asks if price level empty"]
    end
    
    RECORD["recorder.record(hbt)"]

    START --> ELAPSE
    ELAPSE --> CLEAR
    CLEAR --> GET_STATE
    GET_STATE --> CALC_BBO
    CALC_BBO --> CALC_GRID
    CALC_GRID --> ITER_ORDERS
    ITER_ORDERS --> CANCEL_CHECK
    CANCEL_CHECK -- "No" --> CANCEL_OP
    CANCEL_CHECK -- "Yes" --> ITER_ORDERS
    CANCEL_OP --> ITER_ORDERS
    ITER_ORDERS -- "Finished" --> SUBMIT_BID
    SUBMIT_BID --> SUBMIT_ASK
    SUBMIT_ASK --> RECORD
    RECORD --> ELAPSE
```
**Strategy Execution Flow Diagram**

The strategy operates in a discrete-time loop (e.g., 100ms). It first cleans up stale order states, then calculates new target price levels based on current market conditions. It cancels existing orders that no longer align with the new targets and submits new limit orders to fill gaps.

Sources: [examples/High-Frequency Grid Trading.ipynb:41-118](), [examples/Making Multiple Markets.ipynb:107-150]()

---

## Code Entity Association

```mermaid
graph LR
    subgraph "Python Strategy Space"
        STRAT["gridtrading function"]
        RECP["Recorder"]
    end

    subgraph "HftBacktest Bot API (Rust/Python FFI)"
        HBT["hbt (Bot Interface)"]
        HBT_D["depth() -> MarketDepth"]
        HBT_P["position() -> float"]
        HBT_O["orders() -> Dict"]
        HBT_SUB["submit_buy_order()"]
        HBT_CAN["cancel()"]
    end

    subgraph "Market Depth Entities"
        MD["MarketDepth Object"]
        MD_BB["best_bid"]
        MD_BA["best_ask"]
        MD_TS["tick_size"]
    end

    STRAT --> HBT
    HBT --> HBT_D
    HBT --> HBT_P
    HBT --> HBT_O
    HBT_D --> MD
    MD --> MD_BB
    MD --> MD_BA
    MD --> MD_TS
    STRAT --> RECP
```
**Code Entity Space Association**

This diagram bridges the high-level strategy logic to the specific classes and methods provided by the `hftbacktest` package. The `hbt` object acts as the primary gateway for both data retrieval (`depth`, `position`) and exchange interaction (`submit_buy_order`, `cancel`).

Sources: [examples/Getting Started.ipynb:31-47](), [examples/High-Frequency Grid Trading.ipynb:53-118]()

---

## Implementation Details

### Handling Order Latency
In market making, the time between making a decision and the order reaching the exchange is critical. HftBacktest allows users to provide latency data that the `elapse()` function uses to delay order execution and response.

Sources: [examples/High-Frequency Grid Trading.ipynb:126-163](), [examples/Impact of Order Latency.ipynb:10-16]()

### Inventory Risk and Skew
A common risk in market making is "pinning," where the strategy is filled on one side repeatedly. To mitigate this, the strategy calculates a `skew` based on the current position relative to a `max_position`.

```python
# From Making Multiple Markets example
grid_num = 20
max_position = grid_num * order_qty
adj2 = 1 / max_position
# ...
skew = c2 * volatility * adj2 * position
```

Sources: [examples/Making Multiple Markets.ipynb:129-131](), [examples/Impact of Order Latency.ipynb:171-171]()

### Time-In-Force: GTX
Market making strategies typically use `GTX` (Good-Till-Crossing), also known as "Post-Only". This ensures the order is only placed if it will be a maker order. If the price has moved and the order would cross the spread (becoming a taker), the exchange rejects it.

Sources: [examples/High-Frequency Grid Trading.ipynb:39-39](), [examples/High-Frequency Grid Trading.ipynb:109-114]()

---

# Page: Grid Trading

# Grid Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/High-Frequency Grid Trading - Comparison Across Other Exchanges.ipynb](examples/High-Frequency Grid Trading - Comparison Across Other Exchanges.ipynb)
- [examples/High-Frequency Grid Trading - Simplified from GLFT.ipynb](examples/High-Frequency Grid Trading - Simplified from GLFT.ipynb)
- [hftbacktest/examples/algo.rs](hftbacktest/examples/algo.rs)
- [hftbacktest/examples/gridtrading_backtest.rs](hftbacktest/examples/gridtrading_backtest.rs)
- [hftbacktest/examples/gridtrading_backtest_args.rs](hftbacktest/examples/gridtrading_backtest_args.rs)
- [hftbacktest/examples/gridtrading_live.rs](hftbacktest/examples/gridtrading_live.rs)
- [hftbacktest/examples/gridtrading_live_bybit.rs](hftbacktest/examples/gridtrading_live_bybit.rs)
- [hftbacktest/examples/live_order_error_handling.rs](hftbacktest/examples/live_order_error_handling.rs)
- [hftbacktest/examples/logging_order_latency.rs](hftbacktest/examples/logging_order_latency.rs)
- [hftbacktest/src/backtest/models/mod.rs](hftbacktest/src/backtest/models/mod.rs)
- [hftbacktest/src/backtest/state.rs](hftbacktest/src/backtest/state.rs)

</details>



This page covers the grid trading strategy implementation within HftBacktest, including basic grid trading concepts, backtesting configurations, and live trading integration. Grid trading is a systematic market-making strategy that places buy and sell orders at regular price intervals around a central reference price.

## Overview

Grid trading in HftBacktest operates by maintaining a systematic arrangement of limit orders at predetermined price levels, creating a "grid" of buy and sell orders around the current market price. The implementation is designed to be unified, allowing the same strategy logic to run in both high-fidelity backtesting and live trading environments.

## Strategy Implementation

The core logic is implemented in the `gridtrading` function, which is generic over the market depth type `MD`, the bot interface `I`, and the recorder `R`.

### Core Logic Flow

```mermaid
graph TD
    subgraph "Main Loop: elapse(100ms)"
        E["hbt.elapse(100_000_000)"] --> REC["recorder.record(hbt)"]
        REC --> DEPTH["Get hbt.depth(0)"]
        DEPTH --> POS["Get hbt.position(0)"]
        POS --> MID["Calculate mid_price"]
    end

    subgraph "Grid Calculation"
        MID --> SKEW["Apply Skew: relative_bid/ask_depth"]
        SKEW --> PRICES["Calculate bid_price / ask_price"]
        PRICES --> STEP["Align to min_grid_step & grid_interval"]
    end

    subgraph "Order Management"
        STEP --> CLEAR["hbt.clear_inactive_orders(0)"]
        CLEAR --> SYNC["Synchronize Active Orders with Grid"]
        SYNC --> CANCEL["hbt.cancel() outdated orders"]
        SYNC --> SUBMIT["hbt.submit_buy/sell_order() new levels"]
    end
```

**Grid Calculation and Alignment**
The strategy calculates the grid interval based on a relative percentage of the forecast mid-price, rounded to the nearest `min_grid_step` (which must be a multiple of the asset's tick size).

Sources: [hftbacktest/examples/algo.rs:5-65](), [hftbacktest/examples/algo.rs:23-25]()

### Order Grid Synchronization
Instead of clearing and replacing all orders, the strategy performs a differential update. It maps order prices to order IDs using ticks to identify existing orders on the grid.

```mermaid
graph LR
    subgraph "Order ID Mapping"
        P["Price"] --> TS["tick_size"]
        TS --> OID["order_id = round(Price / tick_size)"]
    end

    subgraph "Sync Logic"
        OID --> NG["new_grid_orders (HashMap)"]
        AO["Active Orders (hbt.orders)"] --> FILT{"In new_grid_orders?"}
        FILT -- "No" --> CANCEL["hbt.cancel(order_id)"]
        NG --> EX{"In active_orders?"}
        EX -- "No" --> SUB["hbt.submit_order(order_id)"]
    end
```

Sources: [hftbacktest/examples/algo.rs:72-114](), [hftbacktest/examples/algo.rs:118-160]()

## Backtesting Configuration

Backtesting a grid strategy requires precise modeling of latency, queue position, and fees to ensure realistic results.

### Asset and Model Setup
The `prepare_backtest` function demonstrates how to configure a `Backtest` instance with specific models.

| Component | Implementation | Description |
| :--- | :--- | :--- |
| **Market Depth** | `HashMapMarketDepth` | Tracks order book state with a given tick and lot size. |
| **Latency** | `IntpOrderLatency` | Interpolated latency based on historical order latency data. |
| **Queue Model** | `ProbQueueModel` | Uses `PowerProbQueueFunc3` to simulate queue position. |
| **Exchange** | `NoPartialFillExchange` | Simulates an exchange that does not support partial fills. |
| **Fee Model** | `TradingValueFeeModel` | Calculates fees based on the total trading value. |

Sources: [hftbacktest/examples/gridtrading_backtest.rs:23-58](), [hftbacktest/src/backtest/models/mod.rs:10-32]()

### State Tracking
During the backtest, the `State` struct tracks the financial performance and inventory.

```rust
// Internal state update on order fill
pub fn apply_fill(&mut self, order: &Order) {
    let amount = self.asset_type.amount(order.exec_price(), order.exec_qty);
    self.state_values.position += order.exec_qty * AsRef::<f64>::as_ref(&order.side);
    self.state_values.balance -= amount * AsRef::<f64>::as_ref(&order.side);
    self.state_values.fee += self.fee_model.amount(order, amount);
    // ... update volume and value
}
```

Sources: [hftbacktest/src/backtest/state.rs:38-46]()

## Live Trading Integration

The grid trading strategy can be deployed to live exchanges using the `LiveBot` interface.

### Live Bot Configuration
The `LiveBotBuilder` is used to register instruments and define error handlers for live execution.

```mermaid
graph TD
    LBB["LiveBotBuilder::new()"] --> REG["register(Instrument)"]
    REG --> ERR["error_handler(|error| ...)"]
    ERR --> BUILD["build() -> LiveBot"]
    BUILD --> RUN["hbt.run()"]
```

Sources: [hftbacktest/examples/gridtrading_live_bybit.rs:18-51](), [hftbacktest/examples/gridtrading_live.rs:17-31]()

### Error Handling in Live Grids
In a live environment, the strategy must handle various `ErrorKind` values, such as connection interruptions or order-specific errors returned by the exchange connector.

Sources: [hftbacktest/examples/live_order_error_handling.rs:29-57]()

## Parameter Configuration

The strategy behavior is controlled by several key parameters:

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `relative_half_spread` | `f64` | The base distance from the mid-price for the first grid level. |
| `relative_grid_interval`| `f64` | The distance between subsequent grid levels. |
| `grid_num` | `usize` | The number of grid levels to maintain on each side (buy/sell). |
| `skew` | `f64` | Adjusts the spread based on the current position to manage inventory. |
| `max_position` | `f64` | The maximum absolute position the strategy is allowed to accumulate. |
| `order_qty` | `f64` | The quantity for each individual limit order in the grid. |

Sources: [hftbacktest/examples/gridtrading_backtest.rs:63-70](), [hftbacktest/examples/algo.rs:45-48]()

## Performance Recording

For analysis, the `Recorder` trait is used to capture the state of the backtest or live session.

- **Backtest**: `BacktestRecorder` saves state to CSV or other formats for post-run analysis.
- **Live**: `LoggingRecorder` logs events and performance metrics in real-time.

Sources: [hftbacktest/examples/gridtrading_backtest.rs:72-86](), [hftbacktest/examples/gridtrading_live.rs:46-58]()

---

# Page: GLFT Market Making

# GLFT Market Making

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/GLFT Market Making Model and Grid Trading.ipynb](examples/GLFT Market Making Model and Grid Trading.ipynb)
- [examples/Getting Started.ipynb](examples/Getting Started.ipynb)
- [examples/High-Frequency Grid Trading.ipynb](examples/High-Frequency Grid Trading.ipynb)
- [examples/Impact of Order Latency.ipynb](examples/Impact of Order Latency.ipynb)
- [examples/Making Multiple Markets.ipynb](examples/Making Multiple Markets.ipynb)
- [examples/Pricing Framework.ipynb](examples/Pricing Framework.ipynb)

</details>



## Purpose and Scope

This page documents the implementation of the Guéant-Lehalle-Fernandez-Tapia (GLFT) market-making model within HftBacktest. The GLFT model is an advanced, continuous-time stochastic control approach to market making that dynamically adjusts quote depths and inventory skew based on calibrated trading intensity and market volatility.

This page covers:
- The mathematical foundation of the GLFT model and its parameters.
- Implementation of trading intensity calibration from market data.
- Integration with grid trading for practical order placement.
- Key algorithm components and their roles in the codebase.

## Overview

The GLFT model extends the Avellaneda-Stoikov framework by providing closed-form approximations for optimal bid/ask quote depths without requiring a finite terminal time. This makes it suitable for perpetual contracts, spot assets, and continuous trading environments.

The core innovation is dynamically computing two quantities based on real-time market conditions:
- **Half-spread**: The distance from fair price to each quote.
- **Skew**: An inventory-dependent adjustment that biases quotes to reduce position risk.

These are derived from calibrated market parameters:
- **A, k**: Trading intensity parameters describing how order arrival rates decay with distance from mid-price.
- **σ (sigma)**: Market volatility measured from mid-price changes.
- **γ (gamma)**: Risk aversion parameter (user-defined).

Sources: [examples/GLFT Market Making Model and Grid Trading.ipynb:8-32](), [examples/GLFT Market Making Model and Grid Trading.ipynb:81-92]()

## Mathematical Foundation

### Optimal Quote Depths

The GLFT model defines optimal bid and ask quote depths ($\delta$) from the fair price using equations (4.6) and (4.7) from [Optimal market making](https://arxiv.org/abs/1605.01862).

**Bid depth:**
$\delta^{b*}_{approx}(q) = \frac{1}{\xi \Delta} \log(1 + \frac{\xi \Delta}{k}) + \frac{2q + \Delta}{2} \sqrt{\frac{\gamma \sigma^2}{2A \Delta k} (1 + \frac{\xi \Delta}{k})^{\frac{k}{\xi \Delta} + 1}}$

**Ask depth:**
$\delta^{a*}_{approx}(q) = \frac{1}{\xi \Delta} \log(1 + \frac{\xi \Delta}{k}) - \frac{2q - \Delta}{2} \sqrt{\frac{\gamma \sigma^2}{2A \Delta k} (1 + \frac{\xi \Delta}{k})^{\frac{k}{\xi \Delta} + 1}}$

Where:
- `q`: Current inventory (position).
- `ξ, Δ`: Model parameters (typically $\gamma$ and 1).
- `A, k`: Trading intensity calibration parameters.
- `σ`: Market volatility.
- `γ`: Risk aversion parameter.

Sources: [examples/GLFT Market Making Model and Grid Trading.ipynb:34-40]()

### Simplified Form

By defining coefficients $c_1$ and $c_2$ as implemented in `compute_coeff` [examples/Making Multiple Markets.ipynb:87-91]():

$c_1 = \frac{1}{\xi \Delta} \log(1 + \frac{\xi \Delta}{k})$
$c_2 = \sqrt{\frac{\gamma}{2A \Delta k} (1 + \frac{\xi \Delta}{k})^{\frac{k}{\xi \Delta} + 1}}$

The optimal quotes become:
$\text{half spread} = c_1 + \frac{\Delta}{2} \sigma c_2$
$\text{skew} = \sigma c_2$

$\text{bid price} = \text{fair price} - (\text{half spread} + \text{skew} \times q)$
$\text{ask price} = \text{fair price} + (\text{half spread} - \text{skew} \times q)$

Sources: [examples/GLFT Market Making Model and Grid Trading.ipynb:41-73](), [examples/Making Multiple Markets.ipynb:87-91]()

```mermaid
graph TB
    subgraph "Model Parameters"
        A["A (amplitude)"]
        K["k (decay)"]
        SIGMA["σ (volatility)"]
        GAMMA["γ (risk aversion)"]
        Q["q (inventory)"]
    end
    
    subgraph "Coefficient Computation"
        C1["c1 = f(γ, Δ, A, k)"]
        C2["c2 = f(γ, Δ, A, k)"]
    end
    
    subgraph "Quote Components"
        HALF["half_spread = c1 + (Δ/2)*σ*c2"]
        SKEW["skew = σ * c2"]
    end
    
    subgraph "Final Quotes"
        BID["bid = mid - (half_spread + skew*q)"]
        ASK["ask = mid + (half_spread - skew*q)"]
    end
    
    A --> C1
    K --> C1
    GAMMA --> C1
    
    A --> C2
    K --> C2
    GAMMA --> C2
    
    C1 --> HALF
    C2 --> HALF
    SIGMA --> HALF
    
    C2 --> SKEW
    SIGMA --> SKEW
    
    HALF --> BID
    SKEW --> BID
    Q --> BID
    
    HALF --> ASK
    SKEW --> ASK
    Q --> ASK
```

**Diagram: GLFT Parameter Flow from Calibration to Quote Placement**

Sources: [examples/GLFT Market Making Model and Grid Trading.ipynb:41-73]()

## Trading Intensity Calibration

### Intensity Model

The GLFT model assumes trading intensity follows an exponential decay:
$\lambda = A \exp(-k \delta)$

Taking logarithms yields a linear relationship:
$\log(\lambda) = -k\delta + \log(A)$

This allows calibration via linear regression on observed market order arrival data.

Sources: [examples/GLFT Market Making Model and Grid Trading.ipynb:85-92]()

### Implementation: `measure_trading_intensity()`

The `measure_trading_intensity()` function converts recorded order arrival depths into intensity counts per depth level:

```python
@njit(cache=True)
def measure_trading_intensity(order_arrival_depth, out):
    max_tick = 0
    for depth in order_arrival_depth:
        if not np.isfinite(depth):
            continue
        
        # Sets the tick index to 0 for the nearest possible best price 
        tick = round(depth / .5) - 1
        
        if tick < 0 or tick >= len(out):
            continue
        
        # All quotes within arrival depth (excluding same price) count as executed
        out[:tick] += 1
        
        max_tick = max(max_tick, tick)
    return out[:max_tick]
```

Sources: [examples/Making Multiple Markets.ipynb:61-83]()

### Calibration via Linear Regression

The `linear_regression()` function fits the log-linear relationship:

```python
@njit(cache=True)
def linear_regression(x, y):
    sx = np.sum(x)
    sy = np.sum(y)
    sx2 = np.sum(x ** 2)
    sxy = np.sum(x * y)
    w = len(x)
    slope = np.divide(w * sxy - sx * sy, w * sx2 - sx**2)
    intercept = np.divide(sy - slope * sx, w)
    return slope, intercept
```

The slope of `log(λ)` vs `δ` gives `-k`, and the intercept gives `log(A)`.

Sources: [examples/Making Multiple Markets.ipynb:94-103](), [examples/Impact of Order Latency.ipynb:157-160]()

## Volatility Estimation

Market volatility ($\sigma$) is computed from mid-price changes over a rolling window. In the example, it is updated every 5 seconds (50 iterations of 100ms) using a 10-minute window (6,000 samples).

```python
# Record mid-price changes each timestep
mid_price_chg[t] = mid_price_tick - prev_mid_price_tick

# Update volatility periodically
if t % 50 == 0:
    if t >= 6_000 - 1:
        volatility = np.nanstd(mid_price_chg[t + 1 - 6_000:t + 1]) * np.sqrt(10)
```

Sources: [examples/Impact of Order Latency.ipynb:141-163]()

## Strategy Implementation: `gridtrading_glft_mm()`

The main strategy loop integrates GLFT quoting with grid trading for practical order management.

### Initialization

The strategy initializes storage for `arrival_depth` and `mid_price_chg`, and sets model parameters like $\gamma$ and $\delta$.

```python
@njit
def gridtrading_glft_mm(hbt, order_qty, recorder):
    asset_no = 0
    tick_size = hbt.depth(asset_no).tick_size
    
    arrival_depth = np.full(10_000_000, np.nan, np.float64)
    mid_price_chg = np.full(10_000_000, np.nan, np.float64)
    
    # Grid trading parameters
    grid_num = 20
    max_position = grid_num * order_qty
    adj2 = 1 / max_position # Skew adjustment for position normalization
```

Sources: [examples/Impact of Order Latency.ipynb:87-112]()

### Main Loop Structure

```mermaid
graph TB
    START["while hbt.elapse(100_000_000) == 0"]
    
    RECORD["Record market trade depths<br/>and mid-price changes"]
    CLEAR["hbt.clear_last_trades(asset_no)<br/>hbt.clear_inactive_orders(asset_no)"]
    
    CALIBRATE{"t % 50 == 0 and<br/>t >= 6000?"}
    MEASURE["measure_trading_intensity()"]
    REGRESS["linear_regression() to get A, k"]
    VOL["Update volatility"]
    
    COMPUTE["compute_coeff(gamma, delta, A, k)"]
    SPREAD["Calculate half_spread_tick and skew"]
    RESERVE["Calculate reservation_price_tick<br/>(mid_price_tick - skew * position)"]
    
    GRID["Compute bid/ask grid prices"]
    
    CANCEL["hbt.cancel() orders not in new grids"]
    SUBMIT["hbt.submit_buy_order() / submit_sell_order()"]
    
    REC["recorder.record(hbt)"]
    INC["t += 1"]
    
    START --> RECORD
    RECORD --> CLEAR
    CLEAR --> CALIBRATE
    
    CALIBRATE -->|Yes| MEASURE
    MEASURE --> REGRESS
    REGRESS --> VOL
    VOL --> COMPUTE
    
    CALIBRATE -->|No| COMPUTE
    
    COMPUTE --> SPREAD
    SPREAD --> RESERVE
    RESERVE --> GRID
    GRID --> CANCEL
    CANCEL --> SUBMIT
    SUBMIT --> REC
    REC --> INC
    INC --> START
```

**Diagram: Main Loop Flow in gridtrading_glft_mm()**

Sources: [examples/Impact of Order Latency.ipynb:113-241]()

### Recording Market Activity

Market trade depths are recorded relative to the mid-price using `hbt.last_trades()`.

```python
if not np.isnan(mid_price_tick):
    depth = -np.inf
    for last_trade in hbt.last_trades(asset_no):
        trade_price_tick = last_trade.px / tick_size
        if last_trade.ev & BUY_EVENT == BUY_EVENT:
            depth = max(trade_price_tick - mid_price_tick, depth)
        else:
            depth = max(mid_price_tick - trade_price_tick, depth)
    arrival_depth[t] = depth
```

Sources: [examples/Impact of Order Latency.ipynb:116-126]()

### Quote Price and Grid Computation

The strategy computes a `reservation_price_tick` shifted by inventory skew, then builds a grid of orders around it.

```python
# Apply inventory skew to mid-price
reservation_price_tick = mid_price_tick - skew * position

# Compute raw bid/ask
bid_price_tick = min(np.round(reservation_price_tick - half_spread_tick), best_bid_tick)
ask_price_tick = max(np.round(reservation_price_tick + half_spread_tick), best_ask_tick)

# Determine grid interval and snap to grid
grid_interval = max(np.round(half_spread_tick) * tick_size, tick_size)
bid_price = np.floor(bid_price / grid_interval) * grid_interval
ask_price = np.ceil(ask_price / grid_interval) * grid_interval
```

Sources: [examples/Impact of Order Latency.ipynb:174-204]()

## Integration with HftBacktest

### Asset Configuration

```python
asset = (
    BacktestAsset()
        .data(['data/ethusdt_20221003.npz'])
        .linear_asset(1.0) 
        .intp_order_latency(['latency/feed_latency_20221003.npz'])
        .power_prob_queue_model(2.0) 
        .no_partial_fill_exchange()
        .trading_value_fee_model(-0.00005, 0.0007)
        .tick_size(0.01)
        .lot_size(0.001)
        .last_trades_capacity(10000) # Required for intensity measurement
)
hbt = ROIVectorMarketDepthBacktest([asset])
```

Sources: [examples/High-Frequency Grid Trading.ipynb:138-164](), [examples/Getting Started.ipynb:111-113]()

## Summary

The GLFT implementation in HftBacktest demonstrates a high-frequency market-making scheme that:
1.  **Dynamically Calibrates**: Uses log-linear regression to estimate trading intensity parameters ($A, k$) from rolling market trade data.
2.  **Adjusts to Volatility**: Scales the half-spread and skew based on realized market volatility.
3.  **Manages Inventory**: Shifts the reservation price using the calculated skew to bias order fills toward reducing position.
4.  **Uses Grid Trading**: Places multiple levels of orders to improve fill probability and liquidity provision.

Sources: [examples/GLFT Market Making Model and Grid Trading.ipynb:16-92](), [examples/Making Multiple Markets.ipynb:10-32]()

---

# Page: Multi-Asset Trading

# Multi-Asset Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/GLFT Market Making Model and Grid Trading.ipynb](examples/GLFT Market Making Model and Grid Trading.ipynb)
- [examples/Getting Started.ipynb](examples/Getting Started.ipynb)
- [examples/High-Frequency Grid Trading.ipynb](examples/High-Frequency Grid Trading.ipynb)
- [examples/Impact of Order Latency.ipynb](examples/Impact of Order Latency.ipynb)
- [examples/Making Multiple Markets.ipynb](examples/Making Multiple Markets.ipynb)
- [hftbacktest/README.md](hftbacktest/README.md)
- [hftbacktest/examples/gridtrading_256assets.ipynb](hftbacktest/examples/gridtrading_256assets.ipynb)

</details>



## Purpose and Scope

This page describes how to backtest trading strategies across multiple assets simultaneously using HftBacktest. It covers:

- Configuring and running independent backtests for multiple assets.
- Normalizing order quantities across assets with different prices and liquidity.
- Parallel execution of backtests using multiprocessing.
- Portfolio-level analysis and risk-adjusted returns through diversification.

For single-asset backtesting basics, see [Basic Market Making](5.1). For the GLFT market-making model used in the examples, see [GLFT Market Making](5.3).

**Sources:** [examples/Making Multiple Markets.ipynb:1-33]()

## Why Trade Multiple Assets

Trading multiple assets simultaneously provides several benefits:

1. **Diversification** - Reduces portfolio variance as uncorrelated asset returns offset each other [examples/Making Multiple Markets.ipynb:8-12]().
2. **Improved risk-adjusted returns** - Smoother equity curves lead to better Sharpe ratios [examples/Making Multiple Markets.ipynb:8-12]().
3. **Capital efficiency** - Spreads risk across multiple positions rather than concentrating in one asset.
4. **Market opportunity** - Access to multiple liquidity sources and trading opportunities.

The challenge is adapting a single strategy to work universally across assets with different characteristics (price levels, tick sizes, volatility, liquidity) [examples/Making Multiple Markets.ipynb:14-20]().

**Sources:** [examples/Making Multiple Markets.ipynb:8-32]()

## Strategy Design for Multiple Assets

### Universal Parameter Normalization

To apply the same market-making strategy across multiple assets, two key normalizations are required:

1. **Order Quantity Normalization** - Order quantities vary between assets due to differences in price and liquidity [examples/Making Multiple Markets.ipynb:14-16](). Solution: normalize order quantities to equivalent notional values.
2. **Position Adjustment** - The `adj2` coefficient in the GLFT model must be scaled by maximum position size, which is a function of the normalized order quantity [examples/Making Multiple Markets.ipynb:128-131]().

**Diagram: Strategy Parameter Flow**

```mermaid
graph TB
    subgraph "AssetProperties"
        PRICE["Mid Price<br/>(from snapshot)"]
        TICK["Tick Size"]
        LOT["Lot Size"]
    end
    
    subgraph "Normalization"
        NOTIONAL["Target Notional<br/>e.g. $100"]
        CALC["Calculate Order Qty:<br/>round(100/price / lot_size) * lot_size"]
    end
    
    subgraph "StrategyParameters"
        GRID["Grid Number<br/>(e.g. 20 levels)"]
        MAX["Max Position:<br/>grid_num * order_qty"]
        ADJ2["adj2 = 1 / max_position"]
    end
    
    subgraph "GLFTModel"
        SKEW["Skew = σ * c2 * adj2 * position"]
    end
    
    PRICE --> CALC
    NOTIONAL --> CALC
    LOT --> CALC
    CALC --> MAX
    GRID --> MAX
    MAX --> ADJ2
    ADJ2 --> SKEW
```

**Sources:** [examples/Making Multiple Markets.ipynb:14-20](), [examples/Making Multiple Markets.ipynb:128-131]()

### Strategy Function Signature

The core strategy function typically operates on a single asset at index 0 within its own backtest instance:

```python
@njit
def gridtrading_glft_mm(hbt, recorder, order_qty):
    asset_no = 0  # Always operates on first asset in its instance
    tick_size = hbt.depth(asset_no).tick_size
    # ... strategy logic
```

This function is reused for each asset by passing a `BacktestAsset` configured for that specific asset [examples/Making Multiple Markets.ipynb:106-110]().

**Sources:** [examples/Making Multiple Markets.ipynb:106-110]()

## Multi-Asset Backtest Configuration

### Asset-Specific Configuration

Each asset requires its own `BacktestAsset` configuration. The backtest function template:

```mermaid
graph LR
    subgraph "PerAssetBacktestFunction"
        ARGS["Input:<br/>(asset_name, asset_info)"]
        SNAPSHOT["Load EOD snapshot<br/>Calculate mid_price"]
        QTY["Calculate order_qty:<br/>$100 notional equivalent"]
        CONFIG["BacktestAsset()<br/>.data()<br/>.initial_snapshot()<br/>.linear_asset()<br/>.intp_order_latency()<br/>.power_prob_queue_model()<br/>.no_partial_fill_exchange()<br/>.trading_value_fee_model()<br/>.tick_size()<br/>.lot_size()<br/>.roi_lb/roi_ub()"]
        HBT["ROIVectorMarketDepthBacktest([asset])"]
        RUN["gridtrading_glft_mm(hbt, recorder, order_qty)"]
        SAVE["Save results to NPZ"]
    end
    
    ARGS --> SNAPSHOT
    SNAPSHOT --> QTY
    QTY --> CONFIG
    CONFIG --> HBT
    HBT --> RUN
    RUN --> SAVE
```

Key configuration points:
- **Data paths**: Each asset has separate data files [examples/High-Frequency Grid Trading.ipynb:140-146]().
- **Initial snapshot**: Used to determine the starting state and mid-price [examples/High-Frequency Grid Trading.ipynb:147]().
- **Tick and lot sizes**: Specific to each asset's exchange specification [examples/High-Frequency Grid Trading.ipynb:159-160]().
- **ROI bounds**: Used to optimize memory by limiting the tracked price range [examples/High-Frequency Grid Trading.ipynb:161-162]().

**Sources:** [examples/High-Frequency Grid Trading.ipynb:138-163](), [examples/Getting Started.ipynb:59-114]()

## Parallel Execution

### Multiprocessing Pattern

HftBacktest supports parallel execution of independent backtests using Python's `multiprocessing` module. Each asset backtest runs in a separate process to utilize multiple CPU cores efficiently.

**Architecture diagram: Multi-Asset Parallel Backtest**

```mermaid
graph TB
    subgraph "MainProcess"
        ASSETS["tickers_256.json<br/>{symbol: {info}}"]
        POOL["multiprocessing.Pool"]
        COLLECT["Collect .csv/.npz results"]
    end
    
    subgraph "WorkerProcesses"
        W1["Process 1<br/>hbt.elapse() Asset: A"]
        W2["Process 2<br/>hbt.elapse() Asset: B"]
        W3["Process 3<br/>hbt.elapse() Asset: C"]
    end
    
    subgraph "FileSystem"
        OUT1["out/A0.csv"]
        OUT2["out/B0.csv"]
        OUT3["out/C0.csv"]
    end
    
    ASSETS --> POOL
    POOL --> W1
    POOL --> W2
    POOL --> W3
    
    W1 --> OUT1
    W2 --> OUT2
    W3 --> OUT3
    
    OUT1 --> COLLECT
    OUT2 --> COLLECT
    OUT3 --> COLLECT
```

**Key points:**
- Each worker process is independent with its own `hftbacktest` instance.
- Number of workers should match available CPU cores for maximum throughput.
- Results are typically written to disk (`.csv` or `.npz`) and aggregated post-backtest [hftbacktest/examples/gridtrading_256assets.ipynb:43-46]().

**Sources:** [hftbacktest/examples/gridtrading_256assets.ipynb:30-54]()

## Portfolio Analysis

### Aggregating Results

After parallel execution completes, individual asset results are loaded and combined to calculate portfolio-level equity.

```python
for symbol in tickers.keys():
    df = pd.read_csv(os.path.join(out_path, f'{symbol}0.csv'))
    equity = df['balance'] + df['position'] * df['mid_price'] - df['fee']
    # ... aggregate into total portfolio equity
```

**Diagram: Portfolio Aggregation Flow**

```mermaid
graph LR
    subgraph "IndividualAssets"
        E1["Asset 1 Equity<br/>(balance + pos * px - fee)"]
        E2["Asset 2 Equity"]
        EN["Asset N Equity"]
    end
    
    subgraph "Aggregation"
        ALIGN["Align timestamps<br/>(e.g. resample '5min')"]
        SUM["Sum equities:<br/>portfolio_equity = Σ asset_equity"]
    end
    
    subgraph "Analysis"
        SHARPE["Sharpe Ratio"]
        DD["Maximum Drawdown"]
        PLOT["Equity Curve Plot"]
    end
    
    E1 --> ALIGN
    E2 --> ALIGN
    EN --> ALIGN
    
    ALIGN --> SUM
    SUM --> SHARPE
    SUM --> DD
    SUM --> PLOT
```

**Sources:** [hftbacktest/examples/gridtrading_256assets.ipynb:43-73]()

## Key Considerations

### Trading Intensity in Multi-Asset Context
In certain assets, trades primarily occur at the best bid/offer. If trading intensity is calculated only when market trades match quotes, the intensity function may not have enough data [examples/Making Multiple Markets.ipynb:18]().
- **Solution**: Increase the reaction interval to capture deeper order arrival depth, or explore alternative methods to determine half-spread and skew [examples/Making Multiple Markets.ipynb:18-19]().

### Memory and Performance
Running 256+ assets simultaneously requires significant resources.
- **ROI Vector**: Use `ROIVectorMarketDepthBacktest` to reduce the memory footprint of the order book by only storing price levels within a specific range of interest [examples/High-Frequency Grid Trading.ipynb:163-164]().
- **Lazy Loading**: HftBacktest supports lazy loading of data files to avoid loading entire datasets into memory [examples/Getting Started.ipynb:61-70]().

**Sources:** [examples/Making Multiple Markets.ipynb:18-20](), [examples/Getting Started.ipynb:61-70](), [hftbacktest/examples/gridtrading_256assets.ipynb:8-12]()

---

# Page: Order Book Imbalance Alpha

# Order Book Imbalance Alpha

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Accelerated Backtesting.ipynb](examples/Accelerated Backtesting.ipynb)
- [examples/Fusing Depth Data.ipynb](examples/Fusing Depth Data.ipynb)
- [examples/Market Making with Alpha - APT.ipynb](examples/Market Making with Alpha - APT.ipynb)
- [examples/Market Making with Alpha - Basis.ipynb](examples/Market Making with Alpha - Basis.ipynb)
- [examples/Market Making with Alpha - Order Book Imbalance.ipynb](examples/Market Making with Alpha - Order Book Imbalance.ipynb)

</details>



## Purpose and Scope

This page documents a market-making strategy that uses **order book imbalance** (also known as order flow imbalance) as an alpha signal to dynamically adjust quotes. The strategy computes the imbalance between bid and ask quantities at different depth levels, standardizes this signal, and uses it to shift the fair price before placing limit orders.

For basic market-making without alpha signals, see [Basic Market Making](#5.1). For other alpha-based strategies, see [APT-Based Market Making](#5.6). For multi-asset portfolio approaches, see [Multi-Asset Trading](#5.4).

**Sources:** [examples/Market Making with Alpha - Order Book Imbalance.ipynb:1-74]()

---

## Overview

Order book imbalance is a microstructure indicator that measures the relative size of bid-side versus ask-side liquidity in the order book. When bid-side depth significantly exceeds ask-side depth, it suggests buying pressure that may push prices higher. Conversely, when ask-side depth dominates, it suggests selling pressure.

This strategy continuously monitors order book depth within a specified price range, computes a standardized imbalance metric, and uses it to adjust the fair price for market-making. The approach combines:

- **Depth aggregation** over a configurable percentage from mid-price.
- **Time-series standardization** using rolling windows.
- **Position skew** for inventory management.
- **Grid-based order placement** with `GTX` (Good-Til-Crossing) orders.

The strategy trades off passive fill rebates against informed positioning based on order flow signals.

**Sources:** [examples/Market Making with Alpha - Order Book Imbalance.ipynb:1-74]()

---

## Mathematical Formulations

### Static Order Book Imbalance

The basic formulation computes the normalized difference between total bid and ask quantities up to depth level N:

$$
\text{Static Order Book Imbalance} = \frac{\sum_{i}^N Q_{\text{bid}}^i - \sum_{i}^N Q_{\text{ask}}^i}{\sum_{i}^N Q_{\text{bid}}^i + \sum_{i}^N Q_{\text{ask}}^i}
$$

This produces a value in the range [-1, 1], where positive values indicate bid-side dominance.

### Standardized Order Book Imbalance

To avoid numerical issues with the denominator and improve signal quality, the strategy uses standardization instead:

$$
\text{Standardized Order Book Imbalance} = \text{standardize}\left(\sum_{i}^N Q_{\text{bid}}^i - \sum_{i}^N Q_{\text{ask}}^i\right)
$$

where standardization is performed over a rolling time window (e.g., 1 hour) by computing:

$$
\alpha = \frac{\text{imbalance}_t - \mu}{\sigma}
$$

with μ as the rolling mean and σ as the rolling standard deviation.

### Depth Range Definition

The depth range N is typically defined as a percentage of the mid-price. For example, 2.5% depth means:

- Bid side: from best bid down to `mid_price × 0.975`
- Ask side: from best ask up to `mid_price × 1.025`

This dynamic range adjusts with price levels and ensures comparable measurements across different price regimes.

**Sources:** [examples/Market Making with Alpha - Order Book Imbalance.ipynb:14-62]()

---

## Strategy Architecture

```mermaid
graph TB
    subgraph "Data Layer"
        MD["Market Depth Feed<br/>(ROIVectorMarketDepth)"]
        LAT["Order Latency Data<br/>(intp_order_latency)"]
    end
    
    subgraph "Signal Computation"
        DEPTH["Depth Aggregation<br/>sum bid/ask qty in range"]
        IMB["Imbalance Calculation<br/>bid_qty - ask_qty"]
        STD["Standardization<br/>rolling mean/std"]
        ALPHA["Alpha Signal α"]
    end
    
    subgraph "Pricing Logic"
        MID["Mid Price<br/>(best_bid + best_ask) / 2"]
        FAIR["Fair Price Adjustment<br/>fair_price = mid + c1 × α"]
        RESERV["Reservation Price<br/>fair - skew × position"]
        SPREAD["Bid/Ask Quotes<br/>reservation ± half_spread"]
    end
    
    subgraph "Order Management"
        GRID["Grid Generation<br/>new_bid_orders/new_ask_orders"]
        CANCEL["Cancel Stale Orders<br/>not in new grid"]
        SUBMIT["Submit New Orders<br/>submit_buy/sell_order GTX"]
    end
    
    subgraph "Position & Risk"
        POS["Position Tracking<br/>hbt.position"]
        LIMIT["Position Limits<br/>max_position_dollar"]
    end
    
    MD --> DEPTH
    DEPTH --> IMB
    IMB --> STD
    STD --> ALPHA
    
    MD --> MID
    MID --> FAIR
    ALPHA --> FAIR
    FAIR --> RESERV
    POS --> RESERV
    RESERV --> SPREAD
    
    SPREAD --> GRID
    POS --> GRID
    LIMIT --> GRID
    
    GRID --> CANCEL
    GRID --> SUBMIT
    
    LAT --> SUBMIT
```

**Sources:** [examples/Market Making with Alpha - Order Book Imbalance.ipynb:82-228]()

---

## Implementation Details

### Core Function: `obi_mm`

The strategy is implemented in the `obi_mm` function decorated with `@njit` for Numba compilation. The function signature is:

```python
@njit
def obi_mm(
    hbt,
    stat,
    half_spread,
    skew,
    c1,
    looking_depth,
    interval,
    window,
    order_qty_dollar,
    max_position_dollar,
    grid_num,
    grid_interval,
    roi_lb,
    roi_ub
)
```

**Sources:** [examples/Market Making with Alpha - Order Book Imbalance.ipynb:101-117]()

### Depth Aggregation

The strategy aggregates bid and ask quantities within a price range defined by `looking_depth`:

```python
# Ask side aggregation
sum_ask_qty = 0.0
from_tick = max(depth.best_ask_tick, roi_lb_tick)
upto_tick = min(int(np.floor(mid_price * (1 + looking_depth) / tick_size)), roi_ub_tick)
for price_tick in range(from_tick, upto_tick):
    sum_ask_qty += depth.ask_depth[price_tick - roi_lb_tick]

# Bid side aggregation
sum_bid_qty = 0.0
from_tick = min(depth.best_bid_tick, roi_ub_tick)
upto_tick = max(int(np.ceil(mid_price * (1 - looking_depth) / tick_size)), roi_lb_tick)
for price_tick in range(from_tick, upto_tick, -1):
    sum_bid_qty += depth.bid_depth[price_tick - roi_lb_tick]
```

This uses the `ROIVectorMarketDepth` structure where depth is stored as vectors indexed by price ticks relative to `roi_lb_tick`.

**Sources:** [examples/Market Making with Alpha - Order Book Imbalance.ipynb:140-151]()

### Standardization

The raw imbalance is stored in a time series array and standardized using a rolling window:

```python
imbalance_timeseries[t] = sum_bid_qty - sum_ask_qty

# Standardizes the order book imbalance timeseries for a given window
m = np.nanmean(imbalance_timeseries[max(0, t + 1 - window):t + 1])
s = np.nanstd(imbalance_timeseries[max(0, t + 1 - window):t + 1]) 
alpha = np.divide(imbalance_timeseries[t] - m, s)
```

The window parameter is expressed as a number of intervals (e.g., 3600 for 1-hour window with 1-second intervals).

**Sources:** [examples/Market Making with Alpha - Order Book Imbalance.ipynb:152-157]()

### Pricing

The fair price is adjusted by the alpha signal scaled by coefficient `c1`:

```python
fair_price = mid_price + c1 * alpha
```

The reservation price incorporates position skew to manage inventory:

```python
normalized_position = position / order_qty
reservation_price = fair_price - skew * normalized_position
```

Bid and ask quotes are placed relative to the reservation price:

```python
bid_price = min(np.round(reservation_price - half_spread), best_bid)
ask_price = max(np.round(reservation_price + half_spread), best_ask)
```

The `min`/`max` operations ensure quotes remain passive (not crossing the spread).

**Sources:** [examples/Market Making with Alpha - Order Book Imbalance.ipynb:160-173]()

### Order Grid Management

The strategy maintains a grid of limit orders using a dictionary-based approach:

```python
new_bid_orders = Dict.empty(np.uint64, np.float64)
if position * mid_price < max_position_dollar and np.isfinite(bid_price):
    for i in range(grid_num):
        bid_price_tick = round(bid_price / tick_size)
        new_bid_orders[uint64(bid_price_tick)] = bid_price
        bid_price -= grid_interval
```

The order ID is set to the price tick, simplifying grid management. Stale orders not in the new grid are cancelled using `hbt.cancel`:

```python
if order.cancellable:
    if ((order.side == BUY and order.order_id not in new_bid_orders)
        or (order.side == SELL and order.order_id not in new_ask_orders)):
        hbt.cancel(asset_no, order.order_id, False)
```

New orders are submitted with `GTX` (Good-Til-Crossing) time-in-force to ensure passive execution:

```python
for order_id, order_price in new_bid_orders.items():
    if order_id not in orders:
        hbt.submit_buy_order(asset_no, order_id, order_price, order_qty, GTX, LIMIT, False)
```

**Sources:** [examples/Market Making with Alpha - Order Book Imbalance.ipynb:178-219]()

---

## Strategy Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `half_spread` | `float` | Half the bid-ask spread in price units (e.g., 80 for $80 spread) |
| `skew` | `float` | Position skew coefficient for inventory management |
| `c1` | `float` | Alpha scaling factor for fair price adjustment |
| `looking_depth` | `float` | Depth range as fraction of mid-price (e.g., 0.025 for 2.5%) |
| `interval` | `int64` | Time interval in nanoseconds between strategy iterations (e.g., 1e9 for 1s) |
| `window` | `float` | Number of intervals for rolling standardization window |
| `order_qty_dollar` | `float` | Order size in dollar notional (converted to lot-rounded quantity) |
| `max_position_dollar` | `float` | Maximum absolute position in dollar notional |
| `grid_num` | `int` | Number of orders per side in the grid |
| `grid_interval` | `float` | Price spacing between grid levels |
| `roi_lb` | `float` | Lower bound of Region of Interest for market depth |
| `roi_ub` | `float` | Upper bound of Region of Interest for market depth |

### Example Configuration

From the provided example (BTCUSDT May 2023):

```python
half_spread = 80          # $80 spread
skew = 3.5                # Position skew
c1 = 160                  # Alpha coefficient
depth = 0.025             # 2.5% depth
interval = 1_000_000_000  # 1 second
window = 3_600_000_000_000 / interval  # 1 hour window
order_qty_dollar = 50_000
max_position_dollar = order_qty_dollar * 50
grid_num = 1
grid_interval = hbt.depth(0).tick_size
roi_lb = 10000
roi_ub = 50000
```

**Sources:** [examples/Market Making with Alpha - Order Book Imbalance.ipynb:274-283]()

---

## Asset Configuration

The strategy requires specific backtesting asset configuration using `BacktestAsset`:

```python
asset = (
    BacktestAsset()
        .data(['data2/btcusdt_{}.npz'.format(date) for date in range(20230501, 20230532)])
        .initial_snapshot('data2/btcusdt_20230430_eod.npz')
        .linear_asset(1.0) 
        .intp_order_latency(latency_data)
        .power_prob_queue_model(2)
        .no_partial_fill_exchange()
        .trading_value_fee_model(-0.00005, 0.0007)
        .tick_size(0.1)
        .lot_size(0.001)
        .roi_lb(roi_lb)    
        .roi_ub(roi_ub)
)

hbt = ROIVectorMarketDepthBacktest([asset])
```

Key configuration aspects:

- **Linear Asset**: Uses `linear_asset(1.0)` for USD-margined futures.
- **Latency Model**: `intp_order_latency` with interpolated order latency data from live measurements.
- **Queue Model**: `power_prob_queue_model(2)` for fill simulation.
- **Exchange Model**: `no_partial_fill_exchange()` for all-or-nothing fills.
- **Fee Model**: `trading_value_fee_model(-0.00005, 0.0007)` representing -0.005% maker rebate and 0.07% taker fee.
- **Market Depth**: `ROIVectorMarketDepthBacktest` for efficient depth access within ROI bounds.

**Sources:** [examples/Market Making with Alpha - Order Book Imbalance.ipynb:255-268]()

---

## Data Requirements

### Market Depth Data

The strategy requires full market depth data (L2) within the configured ROI range. The data should be preprocessed into the standard event format using utilities like `tardis.convert` [examples/Fusing Depth Data.ipynb:77-85]().

### Data Fusion

For optimal performance, fuse multiple depth streams (L1 BBO + L2 depth) to achieve higher update frequency. Exchanges like Binance often provide aggregated L2 feeds (`depth@0ms`), but the `bookTicker` stream captures every BBO change [examples/Fusing Depth Data.ipynb:12-16]().

### Order Latency Data

The strategy requires order latency measurements for realistic simulation. This is typically loaded as an array of `req_ts`, `exch_ts`, and `resp_ts` [examples/Market Making with Alpha - Order Book Imbalance.ipynb:251-253]().

---

## Execution Flow

```mermaid
graph TB
    INIT["Initialize<br/>hbt, recorder, params"]
    LOOP["Main Loop<br/>hbt.elapse(interval)"]
    CLEAR["Clear Inactive Orders<br/>hbt.clear_inactive_orders"]
    
    GETDATA["Fetch Current State<br/>depth, position, orders"]
    COMPUTE["Compute Imbalance<br/>aggregate bid/ask qty"]
    STD["Standardization<br/>rolling mean/std"]
    
    PRICE["Calculate Prices<br/>fair, reservation, bid/ask"]
    BUILDGRID["Build New Grid<br/>new_bid_orders, new_ask_orders"]
    
    CANCEL["Cancel Old Orders<br/>not in new grid"]
    SUBMIT["Submit New Orders<br/>GTX limit orders"]
    
    RECORD["Record State<br/>stat.record(hbt)"]
    CHECK["Check Timestamp<br/>current < end?"]
    
    INIT --> LOOP
    LOOP --> CLEAR
    CLEAR --> GETDATA
    GETDATA --> COMPUTE
    COMPUTE --> STD
    STD --> PRICE
    PRICE --> BUILDGRID
    BUILDGRID --> CANCEL
    CANCEL --> SUBMIT
    SUBMIT --> RECORD
    RECORD --> CHECK
    CHECK -->|Yes| LOOP
    CHECK -->|No| END["Close & Save<br/>hbt.close()"]
```

**Sources:** [examples/Market Making with Alpha - Order Book Imbalance.ipynb:119-227]()

---

## Performance Characteristics

Based on backtesting results for BTCUSDT in May 2023 with the provided parameters:

| Metric | Value |
|--------|-------|
| Sharpe Ratio | 10.83 |
| Sortino Ratio | 13.60 |
| Return | 34.24% |
| Max Drawdown | 3.72% |
| Return/MDD | 9.19 |
| Daily Trades | 4,120 |
| Daily Turnover | $82.4M |

The strategy's profitability depends critically on the **maker rebate tier** and the accuracy of the **latency model**.

**Sources:** [examples/Market Making with Alpha - Order Book Imbalance.ipynb:345-351]()

---

## Variations and Extensions

### Volume Adjusted Mid Price (VAMP)

An alternative formulation uses volume-weighted prices rather than simple quantity sums:

$$
\text{VAMP}_{\text{bbo}} = \frac{P_{\text{best bid}} \times Q_{\text{best ask}} + P_{\text{best ask}} \times Q_{\text{best bid}}}{Q_{\text{best bid}} + Q_{\text{best ask}}}
$$

### Weighted-Depth Order Book Price

This variation weights prices by quantities within the same side:

$$
\text{Weighted-Depth OB Price} = \frac{\sum_{i}^N P_{\text{bid}}^i \times Q_{\text{bid}}^i + \sum_{i}^N P_{\text{ask}}^i \times Q_{\text{ask}}^i}{\sum_{i}^N Q_{\text{bid}}^i + \sum_{i}^N Q_{\text{ask}}^i}
$$

**Sources:** [examples/Market Making with Alpha - Order Book Imbalance.ipynb:25-40]()

---

## References

- [The Micro-Price: A High Frequency Estimator of Future Prices](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2970694)
- [Mind the Gaps: Short-Term Crypto Price Prediction](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4351947)
- [Headlands Tech: Market Microstructure Signals](https://blog.headlandstech.com/2017/08/)

**Sources:** [examples/Market Making with Alpha - Order Book Imbalance.ipynb:64-67]()

---

# Page: APT-Based Market Making

# APT-Based Market Making

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Accelerated Backtesting.ipynb](examples/Accelerated Backtesting.ipynb)
- [examples/Fusing Depth Data.ipynb](examples/Fusing Depth Data.ipynb)
- [examples/Market Making with Alpha - APT.ipynb](examples/Market Making with Alpha - APT.ipynb)
- [examples/Market Making with Alpha - Basis.ipynb](examples/Market Making with Alpha - Basis.ipynb)
- [examples/Market Making with Alpha - Order Book Imbalance.ipynb](examples/Market Making with Alpha - Order Book Imbalance.ipynb)

</details>



## Purpose and Scope

This page documents the APT-Based Market Making strategy, which utilizes Arbitrage Pricing Theory to calculate a fair price for futures contracts based on the spot-futures basis relationship. The strategy employs regression analysis on historical spot and futures returns to derive an alpha signal that adjusts market making quotes around a theoretically fair price.

This strategy is particularly relevant for venues where both spot and futures markets exist for the same underlying asset (e.g., BTCUSDT spot vs. BTCUSDT perpetual futures on Binance). 

**Sources:** [examples/Market Making with Alpha - APT.ipynb:1-21]()

## Overview

Arbitrage Pricing Theory (APT) is a multi-factor asset pricing model describing the relationship between an asset's expected return and various macroeconomic factors. In the context of cryptocurrency market making, APT is applied to model the relationship between spot and futures prices.

The core hypothesis is that futures price movements can be partially explained by spot price movements, with the relationship captured through regression analysis. By calculating the beta coefficient between spot and futures returns, the strategy estimates a fair futures price based on current spot market conditions.

### Key Components

```mermaid
graph TB
    subgraph "Data Sources"
        SpotBook["Spot Book Ticker<br/>(bid/ask prices)"]
        FuturesBook["Futures Book Ticker<br/>(bid/ask prices)"]
    end
    
    subgraph "Data Preparation"
        Resample["Resample to Fixed Interval<br/>(e.g., 100ms)"]
        Returns["Calculate Returns<br/>using Rolling Windows"]
        SpotBook --> Resample
        FuturesBook --> Resample
        Resample --> Returns
    end
    
    subgraph "Model Estimation"
        Regression["Linear Regression<br/>(statsmodels)"]
        Returns --> Regression
        Regression --> Beta["Beta Coefficient"]
    end
    
    subgraph "Fair Price Calculation"
        SpotPrice["Current Spot Price"]
        PredReturn["Predicted Futures Return<br/>= Beta × Spot Return"]
        FairPrice["Fair Futures Price"]
        SpotPrice --> PredReturn
        Beta --> PredReturn
        PredReturn --> FairPrice
    end
    
    subgraph "Market Making"
        QuoteAdjust["Adjust Bid/Ask Quotes<br/>around Fair Price"]
        FairPrice --> QuoteAdjust
    end
```

**Sources:** [examples/Market Making with Alpha - APT.ipynb:7-21](), [examples/Market Making with Alpha - APT.ipynb:75-119]()

## Data Preparation Pipeline

The APT strategy requires preprocessing spot and futures market data to calculate returns over specific time intervals. This preprocessing is computationally expensive and is typically performed offline before backtesting.

### Price Data Loading and Resampling

The `load_bookticker` function loads book ticker data (best bid/ask prices) and calculates mid prices using `polars`.

```mermaid
graph LR
    subgraph "load_bookticker Function"
        CSV["CSV.GZ File<br/>(book_ticker data)"]
        Schema["Parse with Schema<br/>timestamp, prices, amounts"]
        MidPrice["Calculate Mid Price<br/>(bid_price + ask_price) / 2"]
        Output["DataFrame<br/>[local_timestamp, mid_price]"]
        
        CSV --> Schema
        Schema --> MidPrice
        MidPrice --> Output
    end
```

**Sources:** [examples/Market Making with Alpha - APT.ipynb:55-69]()

### Return Calculation

The `prepare_px_return` function performs the core data preparation, utilizing `group_by_dynamic` and `upsample` to align data streams.

```mermaid
graph TB
    subgraph "Input Data"
        SpotCSV["Spot Book Ticker CSV"]
        FuturesCSV["Futures Book Ticker CSV"]
    end
    
    subgraph "Resampling Stage"
        LoadSpot["load_bookticker(spot_file)"]
        LoadFutures["load_bookticker(futures_file)"]
        GroupSpot["group_by_dynamic<br/>(sampling_interval)"]
        GroupFutures["group_by_dynamic<br/>(sampling_interval)"]
        UpsampleSpot["upsample + forward_fill"]
        UpsampleFutures["upsample + forward_fill"]
        
        SpotCSV --> LoadSpot
        FuturesCSV --> LoadFutures
        LoadSpot --> GroupSpot
        LoadFutures --> GroupFutures
        GroupSpot --> UpsampleSpot
        GroupFutures --> UpsampleFutures
    end
    
    subgraph "Return Calculation"
        Join["Join on Timestamp"]
        RollingMean["Rolling Mean<br/>(rolling_window)"]
        Shift["Shift by offset"]
        CalcReturn["current_price / past_price - 1"]
        
        UpsampleSpot --> Join
        UpsampleFutures --> Join
        Join --> RollingMean
        RollingMean --> Shift
        Shift --> CalcReturn
    end
    
    subgraph "Output"
        ResultDF["DataFrame with:<br/>- local_timestamp<br/>- spot_return<br/>- spot_past_px<br/>- futures_return<br/>- futures_past_px"]
        CalcReturn --> ResultDF
    end
```

The key parameters are:
- **`sampling_interval`**: Resampling frequency (e.g., `'100ms'`) [examples/Market Making with Alpha - APT.ipynb:145]().
- **`rolling_window`**: Number of periods for averaging past prices (e.g., 3000 for 5 minutes at 100ms intervals) [examples/Market Making with Alpha - APT.ipynb:146]().
- **`shift`**: Offset for the rolling window center (e.g., 1500 to center a 5-minute window around 5 minutes ago) [examples/Market Making with Alpha - APT.ipynb:147]().

This approach mitigates noise by selecting the average price over a past period rather than a single noisy point-in-time value [examples/Market Making with Alpha - APT.ipynb:95-100]().

**Sources:** [examples/Market Making with Alpha - APT.ipynb:70-119](), [examples/Market Making with Alpha - APT.ipynb:139-151]()

### Multi-Day Data Aggregation

For backtesting over extended periods, daily files are concatenated into a single precomputed array.

```python
data = []
date = start_date
while date <= end_date:
    data.append(prepare_px_return(
        f'spot/book_ticker/BTCUSDT/BTCUSDT_{date.strftime("%Y%m%d")}.csv.gz',
        f'usdm/book_ticker/BTCUSDT/BTCUSDT_{date.strftime("%Y%m%d")}.csv.gz',
        '100ms',
        3000,  # 5-minute window
        1500   # centered at 5 minutes ago
    ).to_numpy())
    date += datetime.timedelta(days=1)
precompute_data = np.concatenate(data, axis=0)
```

**Sources:** [examples/Market Making with Alpha - APT.ipynb:133-151](), [examples/Market Making with Alpha - APT.ipynb:160-161]()

## Regression Analysis and Beta Estimation

The relationship between spot and futures returns is estimated using linear regression from the `statsmodels` library.

```mermaid
graph LR
    subgraph "Regression Process"
        SpotReturns["Spot Returns<br/>(Independent Variable X)"]
        FuturesReturns["Futures Returns<br/>(Dependent Variable Y)"]
        Filter["Filter NaN values"]
        OLS["statsmodels OLS<br/>Ordinary Least Squares"]
        Results["Regression Results:<br/>- Beta (slope)<br/>- R-squared<br/>- p-value"]
        
        SpotReturns --> Filter
        FuturesReturns --> Filter
        Filter --> OLS
        OLS --> Results
    end
```

The regression model is:
**Futures Return = α + β × Spot Return + ε**

A high R-squared value indicates that spot returns explain a significant portion of the variance in futures returns, justifying the use of spot as a leading indicator [examples/Market Making with Alpha - APT.ipynb:180-186]().

**Sources:** [examples/Market Making with Alpha - APT.ipynb:180-186](), [examples/Market Making with Alpha - APT.ipynb:192-209]()

## Fair Price Calculation

During execution, the fair futures price is calculated in real-time by applying the estimated beta to the current spot return.

```mermaid
graph TB
    subgraph "Real-Time Calculation"
        CurrentSpot["Current Spot Mid Price"]
        PastSpot["Past Spot Mid Price<br/>(from 5min window)"]
        SpotReturn["Spot Return<br/>= current / past - 1"]
        Beta["Beta Coefficient<br/>(from regression)"]
        PredReturn["Predicted Futures Return<br/>= β × spot_return"]
        PastFutures["Past Futures Mid Price<br/>(from 5min window)"]
        FairFutures["Fair Futures Price<br/>= past_futures × (1 + pred_return)"]
        
        CurrentSpot --> SpotReturn
        PastSpot --> SpotReturn
        SpotReturn --> PredReturn
        Beta --> PredReturn
        PredReturn --> FairFutures
        PastFutures --> FairFutures
    end
```

**Sources:** [examples/Market Making with Alpha - APT.ipynb:170-171]()

## Integration with Market Making Strategy

The APT-derived fair price is used as a reference point for quote placement, combined with inventory skewing.

```mermaid
graph TB
    subgraph "Quote Placement Logic"
        FairPrice["Fair Futures Price<br/>(from APT model)"]
        Position["Current Position"]
        Inventory["Inventory Skew<br/>(position-based adjustment)"]
        Spread["Half Spread<br/>(configuration parameter)"]
        
        ReservationPrice["Reservation Price<br/>= fair_price - skew × position"]
        BidPrice["Bid Price<br/>= reservation_price - half_spread"]
        AskPrice["Ask Price<br/>= reservation_price + half_spread"]
        
        FairPrice --> ReservationPrice
        Position --> Inventory
        Inventory --> ReservationPrice
        ReservationPrice --> BidPrice
        ReservationPrice --> AskPrice
        Spread --> BidPrice
        Spread --> AskPrice
    end
    
    subgraph "Order Submission"
        BidPrice --> CheckBid["Ensure bid ≤ best_bid"]
        AskPrice --> CheckAsk["Ensure ask ≥ best_ask"]
        CheckBid --> SubmitBuy["submit_buy_order"]
        CheckAsk --> SubmitSell["submit_sell_order"]
    end
```

The strategy logic typically involves:
1. **Alpha Retrieval**: Fetching precomputed spot/futures returns for the current timestamp.
2. **Fair Price Prediction**: Calculating `fair_futures_price` using the regression beta.
3. **Inventory Skew**: Adjusting the `reservation_price` based on current position to manage risk.
4. **Order Management**: Placing `LIMIT` orders with `GTX` (Post-Only) instructions.

**Sources:** [examples/Market Making with Alpha - APT.ipynb:30-50]()

## Performance Considerations

### Data Fusion and Fusing Depth Data
For high-frequency market making, relying on aggregated feeds (like Binance's `depth@0ms`) can lead to inaccuracies. It is often necessary to fuse multiple depth streams (e.g., Level 2 incremental book and BookTicker) to preserve update frequency [examples/Fusing Depth Data.ipynb:12-16]().

### Accelerated Backtesting
While high-fidelity backtesting is accurate, it can be slow for parameter optimization. `hftbacktest` provides an "Accelerated" mode that sacrifices some accuracy (e.g., ignoring queue position and order-response latency) for significant speed gains [examples/Accelerated Backtesting.ipynb:11-17]().

**Sources:** [examples/Fusing Depth Data.ipynb:12-16](), [examples/Accelerated Backtesting.ipynb:11-17]()

---

# Page: Data Fusion Techniques

# Data Fusion Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Accelerated Backtesting.ipynb](examples/Accelerated Backtesting.ipynb)
- [examples/Fusing Depth Data.ipynb](examples/Fusing Depth Data.ipynb)
- [examples/Market Making with Alpha - APT.ipynb](examples/Market Making with Alpha - APT.ipynb)
- [examples/Market Making with Alpha - Basis.ipynb](examples/Market Making with Alpha - Basis.ipynb)
- [examples/Market Making with Alpha - Order Book Imbalance.ipynb](examples/Market Making with Alpha - Order Book Imbalance.ipynb)
- [hftbacktest/src/depth/btreemarketdepth.rs](hftbacktest/src/depth/btreemarketdepth.rs)
- [hftbacktest/src/depth/fuse.rs](hftbacktest/src/depth/fuse.rs)
- [hftbacktest/src/depth/hashmapmarketdepth.rs](hftbacktest/src/depth/hashmapmarketdepth.rs)
- [hftbacktest/src/depth/mod.rs](hftbacktest/src/depth/mod.rs)
- [hftbacktest/src/depth/roivectormarketdepth.rs](hftbacktest/src/depth/roivectormarketdepth.rs)
- [py-hftbacktest/hftbacktest/binding.py](py-hftbacktest/hftbacktest/binding.py)
- [py-hftbacktest/src/depth.rs](py-hftbacktest/src/depth.rs)
- [py-hftbacktest/src/fuse.rs](py-hftbacktest/src/fuse.rs)

</details>



## Purpose and Scope

This page describes techniques for fusing multiple market depth data streams into a unified, higher-frequency feed for backtesting. The primary use case is combining Level 1 (BBO) data with Level 2 (full depth) data from cryptocurrency exchanges, where different streams update at different frequencies.

For general information about market depth implementations, see [Market Depth Models](#2.3). For data preparation workflows, see [Data Preparation](#2.10).

**Sources:** [hftbacktest/src/depth/fuse.rs:1-712](), [examples/Fusing Depth Data.ipynb:1-16]()

## The Problem: Conflated Exchange Feeds

### Exchange Data Characteristics

Most cryptocurrency exchanges do not provide true tick-by-tick Level 2 market depth data. Instead, they deliver conflated feeds where individual order book updates are aggregated over short time intervals:

| Exchange | Stream Type | Update Frequency | Notes |
|----------|-------------|------------------|-------|
| Binance Futures | `bookTicker` (L1) | Every BBO change | True tick-by-tick BBO |
| Binance Futures | `depth@0ms` (L2) | Aggregated | Still conflated; updates less frequently than `bookTicker` |
| Bybit | Level 1 | Every 10ms | Conflated |
| Bybit | Level 50 | Every 20ms | Conflated |
| Bybit | Level 200 | Every 100ms | Conflated |

This means that using only the Level 2 feed results in missing high-frequency price movements captured by the BBO stream and inaccurate fill simulation due to stale depth data. [examples/Fusing Depth Data.ipynb:10-16]()

**Sources:** [examples/Fusing Depth Data.ipynb:10-16]()

### Data Stream Comparison

```mermaid
graph LR
    subgraph "Reality"
        R1["Order 1"] --> R2["Order 2"]
        R2 --> R3["Order 3"]
        R3 --> R4["Order 4"]
        R3 --> R5["Order 5"]
    end
    
    subgraph "Level 2 Feed (depth@0ms)"
        L2_1["Aggregated Update 1<br/>(Orders 1-3)"]
        L2_2["Aggregated Update 2<br/>(Orders 4-5)"]
    end
    
    subgraph "Level 1 Feed (bookTicker)"
        L1_1["BBO Update 1"] --> L1_2["BBO Update 2"]
        L1_2 --> L1_3["BBO Update 3"]
        L1_3 --> L1_4["BBO Update 4"]
        L1_4 --> L1_5["BBO Update 5"]
    end
    
    R1 -.-> L1_1
    R2 -.-> L1_2
    R3 -.-> L1_3
    R4 -.-> L1_4
    R5 -.-> L1_5
    
    R3 -.-> L2_1
    R5 -.-> L2_2
```

**Diagram: Exchange Feed Aggregation Comparison**

The Level 1 (`bookTicker`) stream captures every BBO change, while the Level 2 (`depth@0ms`) stream aggregates multiple updates. Fusing these streams produces a higher-quality combined feed. [examples/Fusing Depth Data.ipynb:10-16]()

**Sources:** [examples/Fusing Depth Data.ipynb:10-16]()

## The Solution: FusedHashMapMarketDepth

### Overview

The `FusedHashMapMarketDepth` class [hftbacktest/src/depth/fuse.rs:23-35]() addresses conflated feed issues by:

1. **Tracking timestamps per price level** - Each price level stores both quantity and the timestamp of the last update using `QtyTimestamp` [hftbacktest/src/depth/fuse.rs:12-15]().
2. **Handling out-of-order events** - Rejecting stale updates based on timestamp comparison [hftbacktest/src/depth/fuse.rs:81-93]().
3. **Managing crossing conditions** - Detecting and resolving cases where bid crosses ask [hftbacktest/src/depth/fuse.rs:148-179]().
4. **Combining multiple streams** - Supporting both L1 (BBO) and L2 (depth) updates.

**Sources:** [hftbacktest/src/depth/fuse.rs:12-35](), [hftbacktest/src/depth/fuse.rs:81-179]()

### Core Data Structure

```mermaid
classDiagram
    class QtyTimestamp {
        +f64 qty
        +i64 ts
    }
    
    class FusedHashMapMarketDepth {
        +f64 tick_size
        +f64 lot_size
        +i64 timestamp
        +HashMap~i64,QtyTimestamp~ ask_depth
        +HashMap~i64,QtyTimestamp~ bid_depth
        +i64 best_bid_tick
        +i64 best_ask_tick
        +i64 best_bid_timestamp
        +i64 best_ask_timestamp
        +i64 low_bid_tick
        +i64 high_ask_tick
        +update_bid_depth(Event) Vec~Event~
        +update_ask_depth(Event) Vec~Event~
        +update_best_bid(Event) Vec~Event~
        +update_best_ask(Event) Vec~Event~
        +clear_depth(Side, f64, i64)
    }
    
    FusedHashMapMarketDepth --> QtyTimestamp : stores
```

**Diagram: FusedHashMapMarketDepth Class Structure**

**Sources:** [hftbacktest/src/depth/fuse.rs:12-35]()

### Key Differentiators from Standard HashMap

| Feature | `HashMapMarketDepth` | `FusedHashMapMarketDepth` |
|---------|---------------------|---------------------------|
| Timestamp tracking | No | Per-price-level timestamps [hftbacktest/src/depth/fuse.rs:27-28]() |
| Out-of-order handling | No | Rejects stale updates [hftbacktest/src/depth/fuse.rs:81-93]() |
| BBO-specific methods | No | `update_best_bid()`, `update_best_ask()` [hftbacktest/src/depth/fuse.rs:347-453]() |
| Crossing detection | No | Generates deletion events on crossing [hftbacktest/src/depth/fuse.rs:167-178]() |
| Primary use case | Single L2 feed | Multiple feeds (L1 + L2) |

**Sources:** [hftbacktest/src/depth/fuse.rs:23-562](), [hftbacktest/src/depth/hashmapmarketdepth.rs:21-33]()

## Implementation Details

### Timestamp Comparison Logic

The core innovation is per-price-level timestamp tracking. Updates are rejected if the event exchange timestamp `ev.exch_ts` is older than the stored timestamp for that price level or the BBO timestamp. [hftbacktest/src/depth/fuse.rs:81-115]()

```mermaid
flowchart TD
    Start["New depth update arrives<br/>for price P with timestamp T"]
    
    CheckBBO{"Is update near<br/>current BBO?"}
    CheckBBOTimestamp{"Is T >= BBO timestamp?"}
    RejectBBO["Reject: Stale BBO update"]
    
    CheckLevel{"Price level P<br/>exists?"}
    CheckLevelTimestamp{"Is T >= level timestamp?"}
    RejectLevel["Reject: Stale level update"]
    
    UpdateLevel["Update level:<br/>qty = new_qty<br/>timestamp = T"]
    
    UpdateBBO["Update BBO if needed"]
    HandleCrossing["Check for crossing<br/>Generate deletion events"]
    
    Done["Return events"]
    
    Start --> CheckBBO
    CheckBBO -->|Yes| CheckBBOTimestamp
    CheckBBO -->|No| CheckLevel
    CheckBBOTimestamp -->|No| RejectBBO
    CheckBBOTimestamp -->|Yes| CheckLevel
    
    CheckLevel -->|Yes| CheckLevelTimestamp
    CheckLevel -->|No| UpdateLevel
    CheckLevelTimestamp -->|No| RejectLevel
    CheckLevelTimestamp -->|Yes| UpdateLevel
    
    UpdateLevel --> UpdateBBO
    UpdateBBO --> HandleCrossing
    HandleCrossing --> Done
    
    RejectBBO --> Done
    RejectLevel --> Done
```

**Diagram: Timestamp-Based Update Rejection Flow**

**Sources:** [hftbacktest/src/depth/fuse.rs:75-189]()

### Bid Depth Update Logic

The `update_bid_depth()` method [hftbacktest/src/depth/fuse.rs:75-189]() processes L2 bid updates. It validates timestamps, updates the `bid_depth` HashMap, and handles potential BBO changes or crossing events.

**Sources:** [hftbacktest/src/depth/fuse.rs:75-189]()

### Best Bid/Ask Update Logic

Dedicated methods like `update_best_bid` [hftbacktest/src/depth/fuse.rs:347-453]() handle L1 BBO updates. If the new BBO moves "inward" (higher bid or lower ask), it removes stale depth levels that are now crossed by the new BBO price. [hftbacktest/src/depth/fuse.rs:393-424]()

```mermaid
sequenceDiagram
    participant Feed as L1 BBO Feed
    participant Fused as FusedHashMapMarketDepth
    participant Depth as bid_depth/ask_depth
    
    Feed->>Fused: update_best_bid(px, qty, ts)
    
    Fused->>Fused: Check ts >= best_bid_timestamp
    
    alt Timestamp is stale
        Fused-->>Feed: Return empty (rejected)
    else Timestamp is valid
        Fused->>Depth: Update or insert QtyTimestamp
        
        alt Quantity unchanged at same price
            Fused->>Fused: Update timestamp only
            Fused-->>Feed: Return empty (no change)
        else Price or quantity changed
            Fused->>Fused: Update best_bid_tick
            
            opt Crossing detected
                Fused->>Depth: Remove crossed ask levels
                Fused->>Feed: Generate deletion events
            end
            
            opt Best bid moved down
                Fused->>Depth: Remove stale bid levels above
                Fused->>Feed: Generate deletion events
            end
            
            Fused-->>Feed: Return event list
        end
    end
```

**Diagram: Best Bid Update Sequence with Crossing Handling**

**Sources:** [hftbacktest/src/depth/fuse.rs:347-453]()

## Data Preparation Workflow

### Python Integration

The data fusion process involves preparing data using the `tardis.convert` utility [py-hftbacktest/hftbacktest/data/utils/tardis.py]() (referred to in [examples/Fusing Depth Data.ipynb:75-86]()).

```mermaid
flowchart LR
    subgraph "Raw Data"
        L1["L1 BBO Stream<br/>(bookTicker)"]
        L2["L2 Depth Stream<br/>(depth@0ms)"]
    end
    
    subgraph "Conversion"
        Conv["tardis.convert()"]
    end
    
    subgraph "Processed Data"
        NPZ["Combined.npz"]
    end
    
    subgraph "Backtest Configuration"
        BA["BacktestAsset"]
    end
    
    subgraph "Backtesting"
        HBT["ROIVectorMarketDepthBacktest"]
    end
    
    L1 --> Conv
    L2 --> Conv
    Conv --> NPZ
    
    NPZ --> BA
    BA --> HBT
```

**Diagram: Data Fusion Preparation and Backtesting Workflow**

**Sources:** [examples/Fusing Depth Data.ipynb:74-86](), [examples/Fusing Depth Data.ipynb:172-189]()

### Example Usage

The following example demonstrates configuring a backtest that utilizes the fused data prepared via `tardis.convert`. [examples/Fusing Depth Data.ipynb:172-189]()

```python
# Example from Fusing Depth Data.ipynb
asset = (
    BacktestAsset()
        .data(['BTCUSDT_20250501.npz'])
        .linear_asset(1.0) 
        .constant_order_latency(0, 0)
        .power_prob_queue_model(3)
        .no_partial_fill_exchange()
        .trading_value_fee_model(-0.00005, 0.0007)
        .tick_size(0.1)
        .lot_size(0.001)
        .roi_lb(roi_lb)    
        .roi_ub(roi_ub)
)

hbt = ROIVectorMarketDepthBacktest([asset])
```

**Sources:** [examples/Fusing Depth Data.ipynb:172-189]()

## Comparison with Other Depth Implementations

### Feature Matrix

| Implementation | Timestamp Tracking | Out-of-Order Handling | Crossing Detection | Primary Use Case |
|----------------|-------------------|----------------------|-------------------|------------------|
| `HashMapMarketDepth` | No | No | No | Robust L2 feed [hftbacktest/src/depth/hashmapmarketdepth.rs:18-20]() |
| `ROIVectorMarketDepth` | No | No | Yes | Fast mid-price access [hftbacktest/src/depth/roivectormarketdepth.rs:12-14]() |
| `BTreeMarketDepth` | No | No | No | Sorted depth [hftbacktest/src/depth/btreemarketdepth.rs:18-22]() |
| `FusedHashMapMarketDepth` | Yes | Yes | Yes | L1 + L2 Fusion [hftbacktest/src/depth/fuse.rs:23-35]() |

**Sources:** [hftbacktest/src/depth/mod.rs:3-6](), [hftbacktest/src/depth/fuse.rs:1-712](), [hftbacktest/src/depth/hashmapmarketdepth.rs:10-20](), [hftbacktest/src/depth/roivectormarketdepth.rs:10-14]()

### Implementation Selection

```mermaid
flowchart TD
    Start{"Data source<br/>characteristics?"}
    
    SingleFeed{"Single feed<br/>or multiple?"}
    DataQuality{"Data quality<br/>and ordering?"}
    ROINeeded{"Need fast access<br/>near mid-price?"}
    
    UseFused["Use FusedHashMapMarketDepth"]
    UseROI["Use ROIVectorMarketDepth"]
    UseHash["Use HashMapMarketDepth"]
    UseBTree["Use BTreeMarketDepth"]
    
    Start --> SingleFeed
    SingleFeed -->|Multiple streams| UseFused
    SingleFeed -->|Single stream| DataQuality
    
    DataQuality -->|Complete and ordered| ROINeeded
    DataQuality -->|Missing updates| UseHash
    
    ROINeeded -->|Yes| UseROI
    ROINeeded -->|No, need full depth| UseBTree
```

**Diagram: Market Depth Implementation Selection Guide**

**Sources:** [hftbacktest/src/depth/mod.rs:1-186](), [hftbacktest/src/depth/roivectormarketdepth.rs:10-14](), [hftbacktest/src/depth/hashmapmarketdepth.rs:12-20]()

## Performance Considerations

### Memory Usage

`FusedHashMapMarketDepth` stores additional timestamp data per price level. Each entry in the `ask_depth` or `bid_depth` HashMap contains a `QtyTimestamp` struct consisting of a `f64` and an `i64`. [hftbacktest/src/depth/fuse.rs:12-15]()

### Recommendations

Use `FusedHashMapMarketDepth` when combining Level 1 (BBO) and Level 2 (depth) feeds to prevent stale data from corrupting market state. Use `ROIVectorMarketDepth` for strategies requiring the highest performance when trading within a specific price range. [hftbacktest/src/depth/roivectormarketdepth.rs:12-14]()

**Sources:** [hftbacktest/src/depth/fuse.rs:12-15](), [hftbacktest/src/depth/roivectormarketdepth.rs:10-14]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-python.yml](.github/workflows/release-python.yml)
- [.readthedocs.yml](.readthedocs.yml)
- [collector/Cargo.toml](collector/Cargo.toml)
- [connector/Cargo.toml](connector/Cargo.toml)
- [hftbacktest-derive/Cargo.toml](hftbacktest-derive/Cargo.toml)
- [hftbacktest/Cargo.toml](hftbacktest/Cargo.toml)

</details>



This document provides guidance for developers who want to contribute to or extend HftBacktest. It covers the project structure, build system, extension points, and development workflows. For information about using HftBacktest to develop trading strategies, see [Overview](#1). For details on implementing specific extensions like custom queue models or exchange connectors, see sections [Extending the Core](#6.4) and [Adding Exchange Connectors](#6.5) respectively.

## Overview of the Codebase

HftBacktest is implemented as a Rust workspace consisting of multiple crates:

- **hftbacktest**: Core library containing backtesting engine, market depth implementations, queue models, and live trading infrastructure [hftbacktest/Cargo.toml:2-10]().
- **hftbacktest-derive**: Procedural macro crate providing the `build_asset!` macro for generating model combinations [hftbacktest-derive/Cargo.toml:2-7]().
- **connector**: Exchange connector implementations for live trading (Binance, Bybit) [connector/Cargo.toml:2-10]().
- **collector**: WebSocket-based data collection tools for recording market data [collector/Cargo.toml:2-4]().

The Python bindings are generated from the Rust core using Maturin and ctypes FFI, exposing high-level functions while maintaining performance-critical code in Rust. The backtesting engine supports conditional compilation through feature flags, allowing users to build minimal binaries when certain functionality is not required.

## Workspace Structure

The following diagram shows the crate organization and their dependencies:

**Workspace Dependency Graph**

```mermaid
graph TB
    subgraph "Python Layer"
        PY_INIT["py-hftbacktest/__init__.py<br/>Public API"]
        PY_BINDING["py-hftbacktest/binding.py<br/>ctypes FFI"]
        PY_DATA["py-hftbacktest/data/<br/>Conversion Utilities"]
    end
    
    subgraph "Workspace Root"
        WORKSPACE["Cargo.toml<br/>Workspace Definition"]
    end
    
    subgraph "hftbacktest Crate"
        HFT_LIB["hftbacktest/lib.rs"]
        HFT_BACKTEST["hftbacktest/backtest/<br/>Backtesting Engine"]
        HFT_LIVE["hftbacktest/live/<br/>Live Trading"]
        HFT_DEPTH["hftbacktest/depth/<br/>Market Depth"]
        HFT_TYPES["hftbacktest/types/<br/>Data Types"]
        HFT_CARGO["hftbacktest/Cargo.toml<br/>Features: backtest, live, s3"]
    end
    
    subgraph "hftbacktest-derive Crate"
        DERIVE_LIB["hftbacktest-derive/lib.rs"]
        DERIVE_MACRO["build_asset! macro"]
        DERIVE_CARGO["hftbacktest-derive/Cargo.toml<br/>proc-macro = true"]
    end
    
    subgraph "connector Crate"
        CONN_LIB["connector/main.rs"]
        CONN_BINANCE["connector/binance/<br/>Binance Connector"]
        CONN_BYBIT["connector/bybit/<br/>Bybit Connector"]
        CONN_CARGO["connector/Cargo.toml<br/>Features: binancefutures, binancespot, bybit"]
    end
    
    subgraph "collector Crate"
        COLL_LIB["collector/main.rs"]
        COLL_BINANCE["collector/binance/<br/>Binance Collector"]
        COLL_BYBIT["collector/bybit/<br/>Bybit Collector"]
        COLL_CARGO["collector/Cargo.toml"]
    end
    
    WORKSPACE --> HFT_CARGO
    WORKSPACE --> DERIVE_CARGO
    WORKSPACE --> CONN_CARGO
    WORKSPACE --> COLL_CARGO
    
    HFT_LIB --> HFT_BACKTEST
    HFT_LIB --> HFT_LIVE
    HFT_LIB --> HFT_DEPTH
    HFT_LIB --> HFT_TYPES
    
    HFT_BACKTEST -.depends on.-> DERIVE_MACRO
    
    DERIVE_LIB --> DERIVE_MACRO
    
    CONN_LIB --> CONN_BINANCE
    CONN_LIB --> CONN_BYBIT
    CONN_LIB -.depends on.-> HFT_LIVE
    
    COLL_LIB --> COLL_BINANCE
    COLL_LIB --> COLL_BYBIT
    
    PY_INIT --> PY_BINDING
    PY_BINDING -.ctypes FFI.-> HFT_LIB
    PY_DATA -.uses.-> HFT_TYPES
```

Sources: [hftbacktest/Cargo.toml:1-59](), [connector/Cargo.toml:1-43](), [collector/Cargo.toml:1-24](), [hftbacktest-derive/Cargo.toml:1-17]()

## Feature Flags

The `hftbacktest` crate uses Cargo feature flags to support conditional compilation of different subsystems:

| Feature | Default | Dependencies | Purpose |
|---------|---------|--------------|---------|
| `backtest` | ✓ | zip, uuid, nom, hftbacktest-derive | Enables backtesting engine and data loading [hftbacktest/Cargo.toml:25]() |
| `live` | ✓ | chrono, tokio, futures-util, iceoryx2, rand, toml, serde | Enables live trading infrastructure [hftbacktest/Cargo.toml:26]() |
| `s3` | ✗ | aws-config, aws-sdk-s3, tokio | Enables S3 data source support [hftbacktest/Cargo.toml:27]() |

The `connector` crate uses feature flags to control which exchange implementations are compiled:

| Feature | Default | Purpose |
|---------|---------|---------|
| `binancefutures` | ✓ | Binance Futures connector [connector/Cargo.toml:8]() |
| `binancespot` | ✓ | Binance Spot connector [connector/Cargo.toml:9]() |
| `bybit` | ✓ | Bybit connector [connector/Cargo.toml:10]() |

This design allows building minimal binaries when only specific functionality is required. For example, a live trading deployment might disable the `backtest` feature to reduce binary size.

Sources: [hftbacktest/Cargo.toml:23-27](), [connector/Cargo.toml:6-10]()

## Build System

HftBacktest uses two different build systems depending on the target:

### Rust-only Build

Standard Cargo workflow for developing and testing Rust code:

```bash
# Build all crates
cargo build --release

# Run tests
cargo test

# Build specific features
cargo build --release --no-default-features --features backtest

# Build connector
cd connector
cargo build --release
```

### Python Package Build

Maturin is used to build Python wheels with Rust extensions. The CI/CD process is automated via GitHub Actions [.github/workflows/release-python.yml:6-198]().

```bash
# Install maturin
pip install maturin

# Build and install in development mode
maturin develop --release

# Build wheel
maturin build --release

# Build with specific features
maturin build --release --features s3
```

Maturin automatically handles:
- Compiling Rust code to a shared library
- Generating Python metadata
- Creating platform-specific wheels
- Installing into the Python environment

See [Project Structure](#6.1) for detailed information about module organization and [Build System](#6.2) for advanced build configuration.

Sources: [.github/workflows/release-python.yml:45-51](), [.readthedocs.yml:13-23](), [hftbacktest/Cargo.toml:1-59]()

## Core Extension Points

The following diagram maps the primary extension points in the codebase to the traits and types that developers can implement:

**Extension Points and Core Traits**

```mermaid
graph TB
    subgraph "Market Depth Extension"
        MD_TRAIT["MarketDepth trait<br/>hftbacktest/depth/mod.rs"]
        L2_TRAIT["L2MarketDepth trait<br/>hftbacktest/depth/mod.rs"]
        L3_TRAIT["L3MarketDepth trait<br/>hftbacktest/depth/mod.rs"]
        CUSTOM_DEPTH["Custom Implementation<br/>e.g., YourMarketDepth"]
    end
    
    subgraph "Queue Model Extension"
        QUEUE_TRAIT["QueueModel trait<br/>hftbacktest/backtest/models/queue.rs"]
        PROB_QUEUE["ProbQueueModel<br/>probability-based"]
        L3_QUEUE["L3QueueModel<br/>order-level"]
        CUSTOM_QUEUE["Custom Implementation<br/>e.g., YourQueueModel"]
    end
    
    subgraph "Exchange Processor Extension"
        PROC_TRAIT["Processor trait<br/>hftbacktest/backtest/proc/mod.rs"]
        LOCAL_PROC["LocalProcessor<br/>Trader state"]
        EXCH_PROC["Exchange Processor<br/>NoPartialFillExchange, PartialFillExchange"]
        CUSTOM_EXCH["Custom Implementation<br/>e.g., YourExchange"]
    end
    
    subgraph "Connector Extension"
        CONN_TRAIT["Connector trait<br/>hftbacktest/live/ipc.rs"]
        BINANCE_CONN["BinanceFuturesConnector<br/>connector/binance/futures.rs"]
        BYBIT_CONN["BybitConnector<br/>connector/bybit/mod.rs"]
        CUSTOM_CONN["Custom Implementation<br/>e.g., YourExchangeConnector"]
    end
    
    subgraph "Latency Model Extension"
        LATENCY_TRAIT["LatencyModel trait<br/>hftbacktest/backtest/models/latency.rs"]
        CONST_LAT["ConstantLatency"]
        INTERP_LAT["InterpOrderLatency"]
        CUSTOM_LAT["Custom Implementation<br/>e.g., YourLatencyModel"]
    end
    
    subgraph "Asset Type Extension"
        ASSET_TRAIT["AssetType trait<br/>hftbacktest/backtest/assettype.rs"]
        LINEAR_ASSET["LinearAsset"]
        INVERSE_ASSET["InverseAsset"]
        CUSTOM_ASSET["Custom Implementation<br/>e.g., YourAssetType"]
    end
    
    MD_TRAIT --> CUSTOM_DEPTH
    L2_TRAIT --> CUSTOM_DEPTH
    L3_TRAIT --> CUSTOM_DEPTH
    
    QUEUE_TRAIT --> CUSTOM_QUEUE
    QUEUE_TRAIT --> PROB_QUEUE
    QUEUE_TRAIT --> L3_QUEUE
    
    PROC_TRAIT --> CUSTOM_EXCH
    PROC_TRAIT --> LOCAL_PROC
    PROC_TRAIT --> EXCH_PROC
    
    CONN_TRAIT --> CUSTOM_CONN
    CONN_TRAIT --> BINANCE_CONN
    CONN_TRAIT --> BYBIT_CONN
    
    LATENCY_TRAIT --> CUSTOM_LAT
    LATENCY_TRAIT --> CONST_LAT
    LATENCY_TRAIT --> INTERP_LAT
    
    ASSET_TRAIT --> CUSTOM_ASSET
    ASSET_TRAIT --> LINEAR_ASSET
    ASSET_TRAIT --> INVERSE_ASSET
```

Sources: Based on trait definitions throughout the hftbacktest crate.

### Key Traits for Extension

The following traits define the primary interfaces for extending HftBacktest:

1. **MarketDepth**: Defines the interface for order book data structures. Implement this to create custom depth representations optimized for specific use cases.

2. **QueueModel**: Models queue position dynamics for fill simulation. Implement this to create custom queue behavior models based on market microstructure research.

3. **Processor**: Represents event processors (local or exchange). Implement this to create custom exchange behaviors or add new event types.

4. **Connector**: Defines the interface for live trading exchange connectors. Implement this to support new cryptocurrency exchanges or traditional markets.

5. **LatencyModel**: Models order transmission latency. Implement this to create sophisticated latency models based on network characteristics or exchange colocation.

6. **AssetType**: Defines position value and fee calculations. Implement this to support new asset types (e.g., options, bonds, forex).

See [Extending the Core](#6.4) for detailed implementation guides for each extension point.

## Development Workflow

The typical development workflow for contributing to or extending HftBacktest follows this pattern:

**Development and Testing Flow**

```mermaid
graph LR
    subgraph "Development"
        EDIT["Edit Rust Code<br/>hftbacktest/src/"]
        TEST["Run Tests<br/>cargo test"]
        BENCH["Run Benchmarks<br/>cargo bench"]
    end
    
    subgraph "Python Integration"
        BUILD["Build Python Package<br/>maturin develop"]
        PY_TEST["Run Python Tests<br/>pytest"]
        EXAMPLE["Test Examples<br/>examples/*.py"]
    end
    
    subgraph "Live Testing"
        CONNECTOR["Build Connector<br/>cargo build --bin connector"]
        COLLECTOR["Build Collector<br/>cargo build --bin collector"]
        PAPER["Paper Trading Test"]
    end
    
    subgraph "Release"
        DOCS["Generate Docs<br/>cargo doc"]
        WHEEL["Build Wheel<br/>maturin build"]
        PUBLISH["Publish to PyPI<br/>maturin publish"]
    end
    
    EDIT --> TEST
    TEST --> BENCH
    BENCH --> BUILD
    BUILD --> PY_TEST
    PY_TEST --> EXAMPLE
    EXAMPLE --> CONNECTOR
    CONNECTOR --> COLLECTOR
    COLLECTOR --> PAPER
    PAPER --> DOCS
    DOCS --> WHEEL
    WHEEL --> PUBLISH
```

Sources: Based on standard Rust and Python development practices and CI configuration [.github/workflows/release-python.yml:6-198]().

### Local Development Steps

1. **Clone and setup**:
   ```bash
   git clone https://github.com/nkaz001/hftbacktest.git
   cd hftbacktest
   ```

2. **Build Rust crates**:
   ```bash
   cargo build --release
   cargo test
   ```

3. **Install Python package in development mode**:
   ```bash
   cd py-hftbacktest
   maturin develop --release
   ```

4. **Run examples**:
   ```bash
   python examples/gridtrading_backtest.py
   ```

5. **Make changes and iterate**:
   - Edit Rust code in `hftbacktest/src/`
   - Run `cargo test` to verify correctness
   - Run `maturin develop` to rebuild Python bindings
   - Test changes using Python examples or custom scripts

## Code Organization Patterns

HftBacktest follows several organizational patterns that developers should understand:

### Trait-Based Polymorphism

The codebase extensively uses Rust traits to define interfaces and enable polymorphism. Key examples:

- `MarketDepth` trait with implementations: `HashMapMarketDepth`, `ROIVectorMarketDepth`, `BTreeMarketDepth`
- `Processor` trait with implementations: `LocalProcessor`, `NoPartialFillExchange`, `PartialFillExchange`
- `Bot` trait consumed by user strategies via the Python API

This pattern allows compile-time polymorphism for performance while maintaining flexibility.

### Procedural Macro Generation

The `build_asset!` macro in `hftbacktest-derive` generates all valid combinations of:
- Asset types (Linear, Inverse)
- Queue models (RiskAverse, Probability-based, L3FIFO)
- Exchange types (NoPartialFill, PartialFill, L3NoPartialFill)
- Latency models (Constant, Interpolated)

This approach provides type safety and performance while avoiding manual implementation of hundreds of combinations. See [Procedural Macros](#6.3) for details.

Sources: [hftbacktest-derive/Cargo.toml:11-16](), [hftbacktest/Cargo.toml:45]()

### Module Structure

The `hftbacktest` crate follows this module hierarchy:

```
hftbacktest/src/
├── backtest/           # Backtesting engine
│   ├── assettype.rs   # LinearAsset, InverseAsset traits
│   ├── data/          # Data readers (NpzReader, S3Reader)
│   ├── models/        # QueueModel, LatencyModel implementations
│   ├── proc/          # Processor implementations
│   ├── state.rs       # State management
│   └── mod.rs         # Asset, Backtest types
├── depth/             # Market depth implementations
│   ├── hashmapmarketdepth.rs
│   ├── btreemarketdepth.rs
│   ├── roivecmarketdepth.rs
│   └── mod.rs         # MarketDepth trait
├── live/              # Live trading infrastructure
│   ├── ipc.rs         # Iceoryx2 IPC, LiveRequest/LiveEvent
│   ├── bot.rs         # LiveBot implementation
│   └── mod.rs
├── types/             # Core data types
│   ├── event.rs       # Event structs
│   ├── order.rs       # Order, OrderRequest, OrderResponse
│   └── mod.rs
└── lib.rs             # Public API
```

This structure separates concerns and makes it clear where different functionality resides. When extending the system, new implementations should be added to the appropriate module.

## Testing Strategy

HftBacktest uses multiple testing approaches:

### Unit Tests

Located alongside implementation code using Rust's `#[cfg(test)]` pattern. These test individual functions and types in isolation.

### Integration Tests

The `examples/` directory contains integration tests that exercise the full system, including:
- Data loading and validation
- Backtesting with different configurations
- Order execution and fills
- Performance analysis

### Property-Based Testing

Critical components use property-based testing to verify invariants across many inputs. Examples include market depth consistency checks and order book integrity validation.

### Live Trading Tests

The connector implementations include tests that verify correct interaction with exchange APIs, though these typically run against testnet environments to avoid real trading.

See [Testing and CI/CD](#6.6) for detailed information about the continuous integration pipeline and release process.

## Contributing Guidelines

When contributing to HftBacktest:

1. **Preserve Performance**: Changes to hot paths should be benchmarked. The backtesting engine is performance-critical.

2. **Maintain Type Safety**: Leverage Rust's type system. Avoid `unsafe` unless absolutely necessary and thoroughly documented.

3. **Follow Conventions**: Use `rustfmt` for formatting and `clippy` for linting. Run `cargo fmt` and `cargo clippy` before committing.

4. **Document Public APIs**: All public functions, traits, and types should have documentation comments following the Rust doc comment conventions.

5. **Test Thoroughly**: Add unit tests for new functionality and ensure existing tests pass. For bug fixes, add regression tests.

6. **Consider Backward Compatibility**: Changes to the Python API should maintain backward compatibility when possible, or clearly document breaking changes.

For more detailed information on specific extension tasks, see:
- [Project Structure](#6.1) for detailed module organization
- [Procedural Macros](#6.3) for understanding the macro system
- [Extending the Core](#6.4) for implementing custom models
- [Adding Exchange Connectors](#6.5) for new exchange support

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [collector/Cargo.toml](collector/Cargo.toml)
- [collector/src/error.rs](collector/src/error.rs)
- [collector/src/file.rs](collector/src/file.rs)
- [connector/Cargo.toml](connector/Cargo.toml)
- [hftbacktest-derive/Cargo.toml](hftbacktest-derive/Cargo.toml)
- [hftbacktest/Cargo.toml](hftbacktest/Cargo.toml)
- [hftbacktest/src/lib.rs](hftbacktest/src/lib.rs)
- [hftbacktest/src/prelude.rs](hftbacktest/src/prelude.rs)

</details>



This page provides an overview of the HftBacktest repository organization, including the workspace structure, crate hierarchy, module layout, and build system. This information is essential for developers who want to understand the codebase organization, contribute to the project, or extend its functionality.

---

## Repository Layout

The HftBacktest repository is organized as a Cargo workspace containing multiple related crates. The project uses a hybrid Rust/Python architecture where Rust provides the high-performance core and Python provides the user-facing API.

```mermaid
graph TB
    ROOT["Repository Root<br/>github.com/nkaz001/hftbacktest"]
    
    subgraph "Core Crates"
        HFTBT["hftbacktest/<br/>Main Backtesting Engine"]
        DERIVE["hftbacktest-derive/<br/>Procedural Macros"]
        PYHFT["py-hftbacktest/<br/>Python Bindings"]
    end
    
    subgraph "Live Trading Crates"
        CONN["connector/<br/>Exchange Connectors"]
        COLL["collector/<br/>Data Collection Tools"]
    end
    
    subgraph "Supporting Directories"
        DOCS["docs/<br/>Sphinx Documentation"]
        EXAMPLES["examples/<br/>Python Examples"]
        RUSTEX["hftbacktest/examples/<br/>Rust Examples"]
    end
    
    ROOT --> HFTBT
    ROOT --> DERIVE
    ROOT --> PYHFT
    ROOT --> CONN
    ROOT --> COLL
    ROOT --> DOCS
    ROOT --> EXAMPLES
    ROOT --> RUSTEX
    
    HFTBT -.depends on.-> DERIVE
    PYHFT -.depends on.-> HFTBT
    CONN -.depends on.-> HFTBT
```

**Directory Structure Overview**

| Directory | Purpose | Language |
|-----------|---------|----------|
| `hftbacktest/` | Core engine with market simulation and live bot traits | Rust |
| `hftbacktest-derive/` | Procedural macros for generating model combinations | Rust |
| `py-hftbacktest/` | Python bindings via ctypes FFI | Rust + Python |
| `connector/` | Live trading exchange connectors (Binance, Bybit) | Rust |
| `collector/` | Market data collection tools for live feeds | Rust |
| `examples/` | Python example notebooks and scripts | Python |
| `hftbacktest/examples/` | Rust example implementations | Rust |

Sources: [Cargo.toml:1-8](), [hftbacktest/Cargo.toml:1-10](), [hftbacktest/src/lib.rs:5-17]()

---

## Crate Hierarchy and Dependencies

The project uses Cargo features to enable optional functionality and minimize compilation time. The core engine version is `0.9.4` and requires Rust `1.91.1`.

```mermaid
graph TB
    DERIVE["hftbacktest-derive<br/>proc-macro crate<br/>v0.2.0"]
    
    HFTBT["hftbacktest<br/>Core engine<br/>v0.9.4"]
    
    PYHFT["py-hftbacktest<br/>Python package"]
    
    CONN["connector<br/>Live trading<br/>v0.1.0"]
    
    COLL["collector<br/>Data collection<br/>v0.1.0"]
    
    DERIVE -->|"optional dependency<br/>feature: backtest"| HFTBT
    HFTBT -->|"path dependency"| PYHFT
    HFTBT -->|"path dependency"| CONN
    
    subgraph "hftbacktest features"
        FEAT_BT["backtest<br/>Historical simulation"]
        FEAT_LIVE["live<br/>Real-time trading"]
        FEAT_S3["s3<br/>AWS S3 data loading"]
    end
    
    HFTBT -.-> FEAT_BT
    HFTBT -.-> FEAT_LIVE
    HFTBT -.-> FEAT_S3
```

**Feature Flags**

| Crate | Feature | Description |
|-------|---------|-------------|
| `hftbacktest` | `backtest` (default) | Enables `hftbacktest-derive`, `zip`, `uuid`, and `nom` [hftbacktest/Cargo.toml:25]() |
| `hftbacktest` | `live` (default) | Enables `iceoryx2`, `tokio`, `chrono`, and `serde` [hftbacktest/Cargo.toml:26]() |
| `hftbacktest` | `s3` | Enables `aws-sdk-s3` and `aws-config` for data loading [hftbacktest/Cargo.toml:27]() |
| `connector` | `binancefutures` (default) | Enables Binance Futures USD-M connector [connector/Cargo.toml:8]() |
| `connector` | `bybit` (default) | Enables Bybit connector [connector/Cargo.toml:10]() |

Sources: [hftbacktest/Cargo.toml:23-27](), [connector/Cargo.toml:6-10](), [hftbacktest/src/lib.rs:20-27]()

---

## hftbacktest Crate (Core Engine)

The `hftbacktest` crate is the heart of the framework. It provides the traits and implementations for both historical replay and live execution.

**Module Organization**

```mermaid
graph TB
    HFTBT["hftbacktest crate"]
    
    subgraph "Backtesting"
        BT["backtest/<br/>Simulation logic"]
    end
    
    subgraph "Market Depth"
        DEPTH["depth/<br/>L2/L3 implementations"]
    end
    
    subgraph "Live Trading"
        LIVE["live/<br/>Live bot & IPC"]
    end
    
    subgraph "Common"
        TYPES["types.rs<br/>Event, Order, Trade"]
        PRELUDE["prelude.rs<br/>Common exports"]
        UTILS["utils.rs<br/>Internal helpers"]
    end
    
    HFTBT --> BT
    HFTBT --> DEPTH
    HFTBT --> LIVE
    HFTBT --> TYPES
    HFTBT --> PRELUDE
    HFTBT --> UTILS
```

**Key Modules**

- `backtest`: Contains the core simulation loop, exchange models (PartialFill/NoPartialFill), and queue position logic. [hftbacktest/src/lib.rs:30-31]()
- `depth`: Provides high-performance market depth structures like `HashMapMarketDepth`, `ROIVectorMarketDepth`, and `FusedHashMapMarketDepth`. [hftbacktest/src/lib.rs:33-34]()
- `live`: Implements the `LiveBot` and the `iceoryx2` based IPC layer for communicating with connectors. [hftbacktest/src/lib.rs:36-38]()
- `types`: Defines the fundamental `Event` and `Order` structs used across the entire workspace. [hftbacktest/src/lib.rs:40-41]()

Sources: [hftbacktest/src/lib.rs:29-48](), [hftbacktest/src/prelude.rs:1]()

---

## Live Trading & Data Collection

The live trading system is split into the `connector` (exchange-specific) and `collector` (data recording) crates.

### Connector Crate
The `connector` crate depends on `hftbacktest` and provides the bridge to external exchanges using `tokio-tungstenite` for WebSockets and `reqwest` for REST APIs. [connector/Cargo.toml:13,22,23]()

| Component | Responsibility |
|-----------|----------------|
| `binancefutures` | WebSocket and REST implementation for Binance USD-M. [connector/Cargo.toml:8]() |
| `bybit` | WebSocket and REST implementation for Bybit. [connector/Cargo.toml:10]() |
| `iceoryx2` | Zero-copy IPC for message passing between connector and bot. [connector/Cargo.toml:27]() |

### Collector Crate
The `collector` is a standalone utility for recording market data into compressed files for later backtesting.

```mermaid
graph TB
    COLL_MAIN["collector/src/main.rs"]
    COLL_FILE["collector/src/file.rs"]
    
    subgraph "File Management"
        ROT["RotatingFile"]
        WRITER["Writer"]
    end
    
    COLL_MAIN --> WRITER
    WRITER --> ROT
    ROT --> GZ["GzEncoder<File>"]
```

- **RotatingFile**: Manages daily file rotation and Gzip compression using `flate2`. [collector/src/file.rs:12-16]()
- **Writer**: Routes data for different symbols to their respective `RotatingFile` instances. [collector/src/file.rs:59-62]()

Sources: [collector/Cargo.toml:1-24](), [collector/src/file.rs:18-51](), [connector/Cargo.toml:12-30]()

---

## hftbacktest-derive Crate

This crate provides the `build_asset!` procedural macro, which is essential for the backtesting engine's performance. It allows the engine to generate specialized, monomorphized versions of the backtest loop for different combinations of asset types and exchange models at compile time.

- **Role**: Internal helper for code generation. [hftbacktest-derive/Cargo.toml:7]()
- **Implementation**: Uses `syn`, `quote`, and `proc-macro2` to parse and generate Rust code. [hftbacktest-derive/Cargo.toml:14-16]()

Sources: [hftbacktest-derive/Cargo.toml:1-17](), [hftbacktest/Cargo.toml:45]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [.github/workflows/release-python.yml](.github/workflows/release-python.yml)
- [.readthedocs.yml](.readthedocs.yml)
- [py-hftbacktest/Cargo.toml](py-hftbacktest/Cargo.toml)

</details>



This page describes the build system architecture for HftBacktest, covering the Rust workspace structure, feature flags, Python package building with Maturin, cross-compilation support, and documentation generation.

## Overview

HftBacktest uses a multi-crate Rust workspace with Python bindings generated through Maturin. The build system supports:

- **Rust workspace**: Multiple crates including `hftbacktest`, `hftbacktest-derive`, and `py-hftbacktest` with shared dependencies.
- **Python packaging**: Maturin-based wheel building for multiple platforms (Linux, Windows, macOS).
- **Conditional compilation**: Feature flags for modular functionality like live trading and S3 support.
- **Cross-compilation**: Automated builds for `x86_64`, `aarch64`, and `armv7` architectures.
- **Documentation**: Sphinx-based documentation with ReadTheDocs integration.

**Sources:** [py-hftbacktest/Cargo.toml:1-17](), [.github/workflows/release-python.yml:1-198]()

## Workspace Structure

The repository is organized as a Cargo workspace. The Python package is defined in a sub-directory that references the core Rust engine.

### System Entity Mapping

The following diagram maps build system components to their corresponding code entities and configuration files.

```mermaid
graph TB
    subgraph "Rust Workspace Entities"
        HFTBT["hftbacktest crate<br/>(Core Engine)"]
        DERIVE["hftbacktest-derive crate<br/>(Procedural Macros)"]
        PYHFTBT["py-hftbacktest<br/>(Python FFI Wrapper)"]
    end
    
    subgraph "Configuration Files"
        PY_CARGO["py-hftbacktest/Cargo.toml"]
        HFT_CARGO["hftbacktest/Cargo.toml"]
        DERIVE_CARGO["hftbacktest-derive/Cargo.toml"]
    end
    
    subgraph "Build Tools"
        MATURIN["Maturin<br/>(maturin-action)"]
        PYO3["PyO3<br/>(FFI Layer)"]
    end
    
    PY_CARGO -- "defines package" --> PYHFTBT
    PYHFTBT -- "depends on" --> HFTBT
    PYHFTBT -- "depends on" --> DERIVE
    
    MATURIN -- "executes" --> PY_CARGO
    PYHFTBT -- "uses" --> PYO3
```

**Sources:** [py-hftbacktest/Cargo.toml:1-17](), [.github/workflows/release-python.yml:45-51]()

### Package Relationships

| Component | Path | Purpose | Build Tool |
|-----------|------|---------|------------|
| `hftbacktest` | `../hftbacktest` | Core engine (Backtest & Live) | Cargo |
| `hftbacktest-derive` | `../hftbacktest-derive` | Macros for asset generation | Cargo |
| `py-hftbacktest` | `py-hftbacktest/` | Python extension module (`hftbacktest`) | Maturin |

**Sources:** [py-hftbacktest/Cargo.toml:7-17]()

## Feature Flags

The `py-hftbacktest` package utilizes feature flags to selectively include functionality from the core Rust library.

| Feature | Description | Core Mapping |
|---------|-------------|--------------|
| `default` | Minimal build | Disables default core features |
| `live` | Enables live trading support | Maps to `hftbacktest/live` |

The Python wrapper always includes `backtest` and `s3` features from the core library by default in its dependency declaration:
`hftbacktest = { path = "../hftbacktest", default-features = false, features = ["backtest", "s3"] }` [py-hftbacktest/Cargo.toml:16-16]().

**Sources:** [py-hftbacktest/Cargo.toml:10-17]()

## Python Package Building with Maturin

HftBacktest uses [Maturin](https://github.com/PyO3/maturin) to build Python wheels. Maturin handles the compilation of Rust code into a Python-importable shared library (`cdylib`).

### Build Configuration

The Python extension is named `hftbacktest` [py-hftbacktest/Cargo.toml:7-7]() and is built as a `cdylib` [py-hftbacktest/Cargo.toml:8-8](). It uses `pyo3` with the `extension-module` feature [py-hftbacktest/Cargo.toml:15-15]().

**Version Requirements:**
- **Python**: 3.11 [ .github/workflows/release-python.yml:20-20]()
- **Rust**: 1.91.1 [ .github/workflows/release-python.yml:21-21]()

## Cross-Platform Compilation

The release workflow builds wheels for multiple platforms using GitHub Actions and `maturin-action`.

### Release Workflow Flow

```mermaid
graph LR
    subgraph "Input"
        SHA["Commit SHA"]
        DRY["Dry Run?"]
    end

    subgraph "Platform Matrix"
        LINUX["Linux (x86_64, aarch64, armv7)"]
        MUSL["MuslLinux (x86_64, aarch64, armv7)"]
        WIN["Windows (x64)"]
        MAC["macOS (aarch64, x86_64)"]
    end

    subgraph "Build Steps"
        CHECKOUT["actions/checkout"]
        BUILD["PyO3/maturin-action"]
        UPLOAD["actions/upload-artifact"]
    end

    SHA --> LINUX & MUSL & WIN & MAC
    LINUX & MUSL & WIN & MAC --> CHECKOUT
    CHECKOUT --> BUILD
    BUILD --> UPLOAD
    UPLOAD --> PUBLISH["Publish to PyPI"]
```

**Sources:** [.github/workflows/release-python.yml:26-198]()

### Build Targets and Environments

| Platform | Target(s) | Runner | Special Config |
|----------|-----------|--------|----------------|
| **Linux** | `x86_64`, `aarch64`, `armv7` | `ubuntu-latest` | `manylinux: 2_28` |
| **MuslLinux** | `x86_64`, `aarch64`, `armv7` | `ubuntu-latest` | `manylinux: musllinux_1_2` |
| **Windows** | `x64` | `windows-latest` | `sccache: 'true'` |
| **macOS** | `aarch64`, `x86_64` | `macos-14`, `macos-15-intel` | `brew install openssl` |

**Sources:** [.github/workflows/release-python.yml:32-37](), [.github/workflows/release-python.yml:89-89](), [.github/workflows/release-python.yml:139-142](), [.github/workflows/release-python.yml:152-152]()

### Target-Specific Setup

For `armv7` targets on Linux, the build system installs `gcc-multilib` to support cross-compilation [ .github/workflows/release-python.yml:53-58]().
For macOS, `openssl` is required and installed via Homebrew [ .github/workflows/release-python.yml:151-152]().
For `aarch64-apple-darwin`, specific linker flags `-undefined dynamic_lookup` are applied via `.cargo/config.toml` to handle Python symbol resolution [ .cargo/config.toml:1-5]().

## Documentation Build

The documentation is built and hosted on ReadTheDocs, requiring a specific environment that includes both Python and Rust.

### Documentation Build Sequence

1. **Environment Setup**: ReadTheDocs uses `ubuntu-22.04` and Python `3.11` [ .readthedocs.yml:10-12]().
2. **Rust Installation**: Rust `1.91.1` is installed via `asdf` [ .readthedocs.yml:14-15]().
3. **Tutorial Preparation**: Jupyter notebooks are copied from `examples/` to `docs/tutorials` [ .readthedocs.yml:16-16]().
4. **Dependency Installation**: Standard Python build tools and Sphinx extensions are installed [ .readthedocs.yml:18-20]().
5. **Extension Compilation**: The `py-hftbacktest` package is compiled and installed into the documentation environment: `python -m pip install ... ./py-hftbacktest` [ .readthedocs.yml:21-21]().
6. **Sphinx Execution**: Sphinx generates HTML from the `./docs` directory [ .readthedocs.yml:23-23]().

**Sources:** [.readthedocs.yml:1-23]()

---

# Page: Procedural Macros

# Procedural Macros

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hftbacktest-derive/src/lib.rs](hftbacktest-derive/src/lib.rs)
- [hftbacktest/src/backtest/data/mod.rs](hftbacktest/src/backtest/data/mod.rs)
- [hftbacktest/src/backtest/data/reader.rs](hftbacktest/src/backtest/data/reader.rs)
- [hftbacktest/src/backtest/models/latency.rs](hftbacktest/src/backtest/models/latency.rs)
- [py-hftbacktest/src/backtest.rs](py-hftbacktest/src/backtest.rs)
- [py-hftbacktest/src/lib.rs](py-hftbacktest/src/lib.rs)
- [py-hftbacktest/src/live.rs](py-hftbacktest/src/live.rs)

</details>



This document explains the procedural macros used in HftBacktest, specifically the `NpyDTyped` derive macro and the `build_asset!` function-like macro. These macros are implemented in the `hftbacktest-derive` crate and enable compile-time code generation for data serialization and backtesting asset configuration.

---

## Overview

The HftBacktest project uses procedural macros to solve two critical problems:

1.  **Data Serialization**: Generating NumPy-compatible data type descriptors for Rust structs that need to be serialized to `.npz` files.
2.  **Model Combinatorics**: Generating optimized code for all valid combinations of backtesting models (asset types, latency models, queue models, exchange models, fee models) at compile time.

The `hftbacktest-derive` crate is a dedicated procedural macro crate that provides:
*   `#[derive(NpyDTyped)]` - A derive macro for NumPy dtype descriptor generation.
*   `build_asset!()` - A function-like macro for generating backtesting asset model combinations.

**Sources:** [hftbacktest-derive/src/lib.rs:18-19](), [hftbacktest-derive/src/lib.rs:181-182](), [py-hftbacktest/src/lib.rs:46-46]()

---

## Procedural Macro Architecture

The following diagram bridges the natural language requirements of the backtesting system to the specific code entities in the macro crate.

**Macro System Entity Mapping**
```mermaid
graph TB
    subgraph "hftbacktest-derive Crate"
        PROC_MACRO["proc-macro crate<br/>(Compiler Plugin)"]
        NPY_DERIVE["NpyDTyped Derive Macro<br/>dtype_derive()"]
        BUILD_ASSET["build_asset! Macro<br/>build_asset()"]
    end
    
    subgraph "Macro Input Parsing"
        NPY_INPUT["syn::DeriveInput<br/>(struct fields)"]
        BUILD_INPUT["BuildAssetInput struct<br/>(5 model dimensions)"]
        ENUM_ARGS["EnumArgs struct<br/>(name + args)"]
    end
    
    subgraph "Code Generation"
        NPY_GEN["Field Descriptor Generation<br/>Vec&lt;Field&gt;"]
        COMBO_GEN["Cartesian Product Generation<br/>Match Arms"]
        QUOTE["quote! macro<br/>Token Stream Assembly"]
    end
    
    subgraph "Consumer Crates"
        EVENT["OrderLatencyRow struct<br/>#[derive(NpyDTyped)]"]
        BACKTEST_BUILDER["build_hashmap_backtest()<br/>in py-hftbacktest/src/lib.rs"]
    end
    
    PROC_MACRO --> NPY_DERIVE
    PROC_MACRO --> BUILD_ASSET
    
    NPY_DERIVE --> NPY_INPUT
    BUILD_ASSET --> BUILD_INPUT
    BUILD_INPUT --> ENUM_ARGS
    
    NPY_INPUT --> NPY_GEN
    BUILD_INPUT --> COMBO_GEN
    
    NPY_GEN --> QUOTE
    COMBO_GEN --> QUOTE
    
    EVENT -.uses.-> NPY_DERIVE
    BACKTEST_BUILDER -.uses.-> BUILD_ASSET
```
**Sources:** [hftbacktest-derive/src/lib.rs:18-20](), [hftbacktest-derive/src/lib.rs:93-112](), [hftbacktest-derive/src/lib.rs:114-122](), [hftbacktest-derive/src/lib.rs:181-183](), [hftbacktest/src/backtest/models/latency.rs:59-60]()

---

## NpyDTyped Derive Macro

### Purpose
The `NpyDTyped` derive macro generates implementations of the `NpyDTyped` trait. This trait provides NumPy-compatible data type descriptors, which are essential for the `Reader` and `npy` modules to correctly interpret binary data from `.npy` or `.npz` files.

### Implementation Details
The macro inspects struct fields and maps Rust primitive types to NumPy dtype strings. It also detects system endianness to prepend the correct character (`<` for little-endian, `>` for big-endian).

**Type Mapping Table**
| Rust Type | NumPy Dtype | Code Reference |
| :--- | :--- | :--- |
| `f64` | `f8` | [hftbacktest-derive/src/lib.rs:37-37]() |
| `i64` | `i8` | [hftbacktest-derive/src/lib.rs:41-41]() |
| `u64` | `u8` | [hftbacktest-derive/src/lib.rs:45-45]() |
| `bool` | `bool` | [hftbacktest-derive/src/lib.rs:49-49]() |

**Sources:** [hftbacktest-derive/src/lib.rs:35-51](), [hftbacktest-derive/src/lib.rs:82-91]()

---

## build_asset! Macro

### Purpose
The `build_asset!` macro manages the combinatorial explosion of backtesting configurations. HftBacktest supports multiple dimensions of models, leading to hundreds of possible valid combinations.

### Dimensions of Configuration
The macro iterates through the Cartesian product of:
1.  **AssetType**: `LinearAsset`, `InverseAsset` [py-hftbacktest/src/lib.rs:66-69]()
2.  **LatencyModel**: `ConstantLatency`, `IntpOrderLatency` [py-hftbacktest/src/lib.rs:72-81]()
3.  **QueueModel**: `RiskAdverse`, `Prob` (various funcs), `L3FIFO` [py-hftbacktest/src/lib.rs:84-92]()
4.  **ExchangeKind**: `NoPartialFill`, `PartialFill` [py-hftbacktest/src/lib.rs:95-98]()
5.  **FeeModel**: `TradingValue`, `TradingQty`, `FlatPerTrade` [py-hftbacktest/src/lib.rs:101-105]()

### Generation Logic
The macro generates a large `match` statement. For each arm, it constructs the necessary components:
*   **Data Reader**: Initialized via `Reader::builder()` [hftbacktest-derive/src/lib.rs:254-255]()
*   **State**: Initialized with `State::new()` [hftbacktest-derive/src/lib.rs:288-288]()
*   **Processors**: Selects between `Local` and `L3Local`, and various `Exchange` types [hftbacktest-derive/src/lib.rs:311-329]()

**Processor Selection Logic**
```mermaid
graph TD
    START["Macro Match Arm Generation"]
    IS_L3{"Is qm_ident ==<br/>'L3FIFOQueueModel'?"}
    
    subgraph "L3 Path"
        L3_LOCAL["Construct L3Local"]
        L3_EXCH["Construct L3NoPartialFillExchange"]
    end
    
    subgraph "L2 Path"
        L2_LOCAL["Construct Local"]
        L2_EXCH["Construct Exchange variant<br/>(PartialFill or NoPartialFill)"]
    end
    
    START --> IS_L3
    IS_L3 -- "Yes" --> L3_LOCAL
    L3_LOCAL --> L3_EXCH
    IS_L3 -- "No" --> L2_LOCAL
    L2_LOCAL --> L2_EXCH
```
**Sources:** [hftbacktest-derive/src/lib.rs:311-329](), [hftbacktest-derive/src/lib.rs:189-193]()

---

## Data Flow in Backtest Construction

The macro is primarily used in `py-hftbacktest` to bridge the dynamic Python configuration to static Rust types.

| Phase | Entity | Action |
| :--- | :--- | :--- |
| **Parsing** | `BuildAssetInput::parse` | Consumes the token stream from the macro call. [hftbacktest-derive/src/lib.rs:124-179]() |
| **Expansion** | `build_asset` function | Generates nested loops to create match arms for every model combination. [hftbacktest-derive/src/lib.rs:187-193]() |
| **Execution** | `build_hashmap_backtest` | Executes the generated `match` at runtime based on the `BacktestAsset` fields. [py-hftbacktest/src/lib.rs:514-568]() |

**Sources:** [hftbacktest-derive/src/lib.rs:124-179](), [hftbacktest-derive/src/lib.rs:187-193](), [py-hftbacktest/src/lib.rs:514-568]()

---

# Page: Extending the Core

# Extending the Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hftbacktest/examples/custom_evhandling.rs](hftbacktest/examples/custom_evhandling.rs)
- [hftbacktest/src/backtest/models/queue.rs](hftbacktest/src/backtest/models/queue.rs)
- [hftbacktest/src/depth/btreemarketdepth.rs](hftbacktest/src/depth/btreemarketdepth.rs)
- [hftbacktest/src/depth/fuse.rs](hftbacktest/src/depth/fuse.rs)
- [hftbacktest/src/depth/hashmapmarketdepth.rs](hftbacktest/src/depth/hashmapmarketdepth.rs)
- [hftbacktest/src/depth/mod.rs](hftbacktest/src/depth/mod.rs)
- [hftbacktest/src/depth/roivectormarketdepth.rs](hftbacktest/src/depth/roivectormarketdepth.rs)

</details>



This document provides a guide for developers who want to extend the HftBacktest core engine by implementing custom components. The framework is designed with modularity in mind, allowing you to customize queue models, market depth implementations, exchange processors, and other simulation components to match your specific trading scenarios or exchange behaviors.

For information about adding new exchange connectors for live trading, see **4.3 Connector Architecture**. For details on the procedural macro system that generates model combinations, see **6.3 Procedural Macros**.

---

## Core Extensibility Architecture

HftBacktest provides primary extension points, each represented by a trait that defines the interface for pluggable components:

| Extension Point | Trait | Purpose | File Reference |
|----------------|-------|---------|----------------|
| Queue Models | `QueueModel<MD>` | Estimate order queue position for L2 data | [hftbacktest/src/backtest/models/queue.rs:25-40]() |
| Market Depth | `MarketDepth` | Basic order book queries | [hftbacktest/src/depth/mod.rs:27-61]() |
| L2 Market Depth | `L2MarketDepth` | Store and update Level 2 order book state | [hftbacktest/src/depth/mod.rs:64-94]() |
| L3 Market Depth | `L3MarketDepth` | Track individual orders for Level 3 data | [hftbacktest/src/depth/mod.rs:117-162]() |
| Exchange/Local | `Processor` | Simulate matching logic or local strategy state | [hftbacktest/examples/custom_evhandling.rs:122-159]() |

The following diagram illustrates how these components interact within the backtesting engine:

**Core Component Interaction**
```mermaid
graph TB
    subgraph "Asset Component"
        LOCAL["Local&lt;AT, LM, MD, FM&gt;"]
        EXCH["Exchange&lt;AT, LM, QM, MD, FM&gt;"]
    end
    
    subgraph "Trait Implementations"
        QM["QueueModel&lt;MD&gt;<br/>RiskAdverseQueueModel<br/>ProbQueueModel"]
        MD_IMPL["MarketDepth / L2MarketDepth<br/>HashMapMarketDepth<br/>ROIVectorMarketDepth<br/>BTreeMarketDepth<br/>FusedHashMapMarketDepth"]
        AT["AssetType<br/>LinearAsset<br/>InverseAsset"]
        LM["LatencyModel<br/>ConstantLatency"]
        FM["FeeModel<br/>TradingValueFeeModel"]
    end
    
    subgraph "Processor Trait"
        PROC["Processor Trait<br/>process(event)<br/>process_recv_order()"]
    end
    
    LOCAL -- implements --> PROC
    EXCH -- implements --> PROC
    
    EXCH -.uses.-> QM
    EXCH -.uses.-> MD_IMPL
    LOCAL -.uses.-> MD_IMPL
    
    style QM fill:none
    style MD_IMPL fill:none
    style PROC fill:none
```
**Sources:** [hftbacktest/src/backtest/models/queue.rs:25-40](), [hftbacktest/src/depth/mod.rs:27-61](), [hftbacktest/examples/custom_evhandling.rs:29-37]()

---

## Implementing Custom Queue Models

Queue models estimate where your order sits in the order book queue at a given price level. They implement the `QueueModel<MD>` trait, which provides callbacks invoked when market events occur.

### The QueueModel Trait

The `QueueModel<MD>` trait requires four methods:

```rust
pub trait QueueModel<MD>
where
    MD: MarketDepth,
{
    fn new_order(&self, order: &mut Order, depth: &MD);
    fn trade(&self, order: &mut Order, qty: f64, depth: &MD);
    fn depth(&self, order: &mut Order, prev_qty: f64, new_qty: f64, depth: &MD);
    fn is_filled(&self, order: &mut Order, depth: &MD) -> f64;
}
```
**Sources:** [hftbacktest/src/backtest/models/queue.rs:25-40]()

Each method serves a specific purpose in the queue position lifecycle:

| Method | When Called | Purpose |
|--------|-------------|---------|
| `new_order` | Order accepted by exchange | Initialize queue position tracking in `order.q` |
| `trade` | Trade occurs at same price | Update position based on traded quantity |
| `depth` | Depth changes at same price | Update position based on book quantity change |
| `is_filled` | After each event | Check if order should be filled; return fillable quantity |

The `order.q` field is a `Box<dyn AnyClone>` that stores model-specific queue position data. Your implementation can store any data structure that implements the `AnyClone` trait.

### Example: RiskAdverseQueueModel
The `RiskAdverseQueueModel` advances your order's queue position only when trades occur at the same price level.

```rust
impl<MD> QueueModel<MD> for RiskAdverseQueueModel<MD>
where
    MD: MarketDepth,
{
    fn new_order(&self, order: &mut Order, depth: &MD) {
        let front_q_qty = if order.side == Side::Buy {
            depth.bid_qty_at_tick(order.price_tick)
        } else {
            depth.ask_qty_at_tick(order.price_tick)
        };
        order.q = Box::new(front_q_qty);
    }

    fn trade(&self, order: &mut Order, qty: f64, _depth: &MD) {
        let front_q_qty = order.q.as_any_mut().downcast_mut::<f64>().unwrap();
        *front_q_qty -= qty;
    }

    fn depth(&self, order: &mut Order, _prev_qty: f64, new_qty: f64, _depth: &MD) {
        let front_q_qty = order.q.as_any_mut().downcast_mut::<f64>().unwrap();
        *front_q_qty = front_q_qty.min(new_qty);
    }

    fn is_filled(&self, order: &mut Order, depth: &MD) -> f64 {
        let front_q_qty = order.q.as_any_mut().downcast_mut::<f64>().unwrap();
        let exec = (-*front_q_qty / depth.lot_size()).round() as i64;
        if exec > 0 {
            *front_q_qty = 0.0;
            (exec as f64) * depth.lot_size()
        } else {
            0.0
        }
    }
}
```
**Sources:** [hftbacktest/src/backtest/models/queue.rs:63-96]()

---

## Implementing Custom Market Depth Types

Market depth implementations store and query the order book state. The framework provides several trait levels to support different data granularities.

### MarketDepth Hierarchy

**Market Depth Entity Map**
```mermaid
graph LR
    subgraph "Traits"
        MD["MarketDepth<br/>(mod.rs:27)"]
        L2MD["L2MarketDepth<br/>(mod.rs:64)"]
        L3MD["L3MarketDepth<br/>(mod.rs:117)"]
    end
    
    subgraph "Implementations"
        HMD["HashMapMarketDepth<br/>(hashmapmarketdepth.rs:21)"]
        BTMD["BTreeMarketDepth<br/>(btreemarketdepth.rs:24)"]
        ROIV["ROIVectorMarketDepth<br/>(roivectormarketdepth.rs:15)"]
        FMD["FusedHashMapMarketDepth<br/>(fuse.rs:23)"]
    end
    
    MD --- L2MD
    MD --- L3MD
    L2MD --- HMD
    L2MD --- BTMD
    L2MD --- ROIV
    L2MD --- FMD
    L3MD --- HMD
    L3MD --- BTMD
    L3MD --- ROIV
```
**Sources:** [hftbacktest/src/depth/mod.rs:27-162](), [hftbacktest/src/depth/hashmapmarketdepth.rs:21-32](), [hftbacktest/src/depth/roivectormarketdepth.rs:15-28](), [hftbacktest/src/depth/btreemarketdepth.rs:24-33]()

### Implementation Example: ROIVectorMarketDepth
The `ROIVectorMarketDepth` uses a `Vec<f64>` for a specific Range of Interest (ROI) to improve performance by avoiding hash map overhead for prices near the mid-price.

```rust
pub struct ROIVectorMarketDepth {
    pub tick_size: f64,
    pub lot_size: f64,
    pub ask_depth: Vec<f64>,
    pub bid_depth: Vec<f64>,
    pub roi_ub: i64,
    pub roi_lb: i64,
    // ...
}
```
**Sources:** [hftbacktest/src/depth/roivectormarketdepth.rs:15-28]()

Key implementation patterns for Market Depth:
1. **Tick Indexing**: Prices are converted to `i64` ticks using `(price / tick_size).round() as i64` [hftbacktest/src/depth/roivectormarketdepth.rs:145]().
2. **Sentinel Values**: Use `INVALID_MIN` (i64::MIN) and `INVALID_MAX` (i64::MAX) to represent empty books [hftbacktest/src/depth/mod.rs:21-24]().
3. **L2 Updates**: `update_bid_depth` and `update_ask_depth` return a tuple containing previous and current best ticks to help exchange processors detect crossing events [hftbacktest/src/depth/mod.rs:71-89]().

---

## Implementing Custom Processors

The `Processor` trait is the core of the event loop. Both the `Local` strategy state and the `Exchange` simulation implement this trait. You can wrap these to add custom event handling logic.

### Custom Local Event Handler
To handle market events or order responses in a custom way (e.g., logging or complex state updates), you can wrap the standard `Local` processor.

```rust
pub struct LocalEvHandler<AT, LM, MD, FM>
where
    AT: AssetType,
    LM: LatencyModel,
    MD: MarketDepth,
    FM: FeeModel,
{
    local: Local<AT, LM, MD, FM>,
}

impl<AT, LM, MD, FM> Processor for LocalEvHandler<AT, LM, MD, FM>
where
    AT: AssetType,
    LM: LatencyModel,
    MD: MarketDepth + L2MarketDepth,
    FM: FeeModel,
{
    fn process(&mut self, ev: &Event) -> Result<(), BacktestError> {
        // 1. Delegate to the core processor
        self.local.process(ev)?;
        
        // 2. Implement custom logic for market feed events
        // e.g., if ev.is(DEPTH_EVENT) { ... }
        Ok(())
    }

    fn process_recv_order(
        &mut self,
        timestamp: i64,
        wait_resp_order_id: Option<OrderId>,
    ) -> Result<bool, BacktestError> {
        // Implement logic for handling order response events
        let result = self.local.process_recv_order2(timestamp, wait_resp_order_id, |order| {
            // Custom logic here when an order response is received
        })?;
        Ok(result)
    }
    
    // Delegate other methods...
}
```
**Sources:** [hftbacktest/examples/custom_evhandling.rs:29-37](), [hftbacktest/examples/custom_evhandling.rs:122-159]()

### Event Flow in Processors
The `Backtest` engine coordinates the flow of events between processors.

**Processor Event Flow**
```mermaid
sequenceDiagram
    participant BT as "Backtest Engine"
    participant LEH as "LocalEvHandler (Processor)"
    participant EX as "Exchange (Processor)"
    
    BT->>LEH: process(MarketEvent)
    LEH->>LEH: local.process(MarketEvent)
    LEH-->>BT: Ok
    
    BT->>EX: process(MarketEvent)
    EX->>EX: matching_logic()
    EX-->>BT: Ok
    
    BT->>LEH: process_recv_order(ts)
    LEH->>LEH: handle_order_responses()
    LEH-->>BT: bool (received)
```
**Sources:** [hftbacktest/examples/custom_evhandling.rs:133-159](), [hftbacktest/examples/custom_evhandling.rs:202-206]()

---

## Integration via Manual Construction

While the `build_asset!` macro is common, manual construction allows for full customization of the core components.

```rust
let local = LocalEvHandler {
    local: Local::new(
        HashMapMarketDepth::new(tick_size, lot_size),
        State::new(
            LinearAsset::new(1.0),
            TradingValueFeeModel::new(CommonFees::new(-0.00005, 0.0007)),
        ),
        0,
        order_l2e,
    ),
};

let exch = NoPartialFillExchange::new(
    HashMapMarketDepth::new(tick_size, lot_size),
    State::new(
        LinearAsset::new(1.0),
        TradingValueFeeModel::new(CommonFees::new(-0.00005, 0.0007)),
    ),
    ProbQueueModel::new(PowerProbQueueFunc3::new(3.0)),
    order_e2l,
);

let mut hbt = Backtest::new(vec![Box::new(local)], vec![Box::new(exch)], vec![reader]);
```
**Sources:** [hftbacktest/examples/custom_evhandling.rs:180-202]()

---

# Page: Adding Exchange Connectors

# Adding Exchange Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [connector/README.md](connector/README.md)
- [connector/src/bybit/mod.rs](connector/src/bybit/mod.rs)
- [connector/src/connector.rs](connector/src/connector.rs)
- [connector/src/main.rs](connector/src/main.rs)

</details>



## Purpose and Scope

This page provides a technical guide for implementing new exchange connectors to enable live trading with additional cryptocurrency exchanges or brokers. A connector is responsible for establishing WebSocket connections, managing REST API interactions, tracking order states, and translating exchange-specific messages into HftBacktest's unified `LiveEvent` and `LiveRequest` types.

This guide assumes familiarity with the live trading architecture. For an overview of how connectors interact with bots, see [Live Trading Overview](#4.1). For details on the IPC communication layer, see [IPC Communication](#4.2).

**Sources:** [connector/src/connector.rs:31-54](), [hftbacktest/src/types.rs:1-50]()

---

## Connector Architecture Overview

A connector operates as a separate process that bridges trading bots with exchange APIs. The architecture consists of three main components: the connector trait interface, the multi-stream connection management, and the order management system.

### Component Interaction Diagram
This diagram maps natural language concepts to the specific code entities responsible for their execution.

```mermaid
graph TB
    subgraph "Connector Process [connector/src/main.rs]"
        RECEIVE["Receive Task<br/>run_receive_task()"]
        PUBLISH["Publish Task<br/>run_publish_task()"]
        CONNECTOR["Connector Trait Object<br/>Box&lt;dyn Connector&gt;"]
        
        subgraph "Connector Components [connector/src/bybit/mod.rs]"
            PUBLIC["PublicStream<br/>Market Data"]
            PRIVATE["PrivateStream<br/>Account/Position"]
            TRADE["TradeStream<br/>Order Execution"]
            REST["BybitClient<br/>REST API"]
            ORDERMGR["OrderManager<br/>State Tracking"]
        end
    end
    
    subgraph "IPC Layer [hftbacktest/src/live/ipc/]"
        FROMBOT["bot_rx: IceoryxReceiver<br/>LiveRequest"]
        TOBOT["bot_tx: IceoryxSender<br/>LiveEvent"]
    end
    
    subgraph "Exchange APIs"
        WS_PUBLIC["Public WebSocket<br/>orderbook/trades"]
        WS_PRIVATE["Private WebSocket<br/>account updates"]
        WS_TRADE["Trade WebSocket<br/>order updates"]
        REST_API["REST API<br/>submit/cancel orders"]
    end
    
    RECEIVE -->|"receive LiveRequest"| FROMBOT
    RECEIVE -->|"connector.register()"| CONNECTOR
    RECEIVE -->|"connector.submit()"| CONNECTOR
    
    CONNECTOR -->|"spawn PublicStream"| PUBLIC
    CONNECTOR -->|"spawn PrivateStream"| PRIVATE
    CONNECTOR -->|"spawn TradeStream"| TRADE
    CONNECTOR --> REST
    CONNECTOR --> ORDERMGR
    
    PUBLIC --> WS_PUBLIC
    PRIVATE --> WS_PRIVATE
    TRADE --> WS_TRADE
    REST --> REST_API
    
    PUBLIC -->|"PublishEvent"| PUBLISH
    PRIVATE -->|"PublishEvent"| PUBLISH
    TRADE -->|"PublishEvent"| PUBLISH
    ORDERMGR --> PUBLISH
    
    PUBLISH -->|"bot_tx.send()"| TOBOT
```

**Connector Process Flow:**
1. **Receive Task** listens for `LiveRequest` messages from bots via IPC using `run_receive_task` [connector/src/main.rs:57-115]().
2. **Connector** manages WebSocket streams and REST API client, typically implemented in exchange-specific modules like `bybit` [connector/src/bybit/mod.rs:118-125]().
3. **Order Manager** validates and tracks order states, ensuring local and exchange states remain synchronized [connector/src/bybit/ordermanager.rs:1-50]().
4. **Publish Task** broadcasts `LiveEvent` messages to bots via IPC using `run_publish_task` [connector/src/main.rs:117-200]().

**Sources:** [connector/src/main.rs:57-200](), [connector/src/connector.rs:31-54]()

---

## Core Trait Interfaces

### The Connector Trait

The `Connector` trait defines the interface that all exchange connectors must implement. It consists of five methods that handle registration, order operations, and lifecycle management.

```mermaid
classDiagram
    class Connector {
        <<trait>>
        +register(symbol: String)
        +order_manager() Arc~Mutex~dyn GetOrders~~
        +run(tx: UnboundedSender~PublishEvent~)
        +submit(symbol: String, order: Order, tx: UnboundedSender~PublishEvent~)
        +cancel(symbol: String, order: Order, tx: UnboundedSender~PublishEvent~)
    }
    
    class ConnectorBuilder {
        <<trait>>
        +build_from(config: &str) Result~Self, Self::Error~
    }
    
    class GetOrders {
        <<trait>>
        +orders(symbol: Option~String~) Vec~Order~
    }
    
    class Bybit {
        -config: Config
        -order_tx: Sender~OrderOp~
        -order_manager: SharedOrderManager
        -symbols: SharedSymbolSet
        -client: BybitClient
        -symbol_tx: Sender~String~
    }
    
    Connector <|.. Bybit
    ConnectorBuilder <|.. Bybit
    GetOrders <|.. OrderManager
```

**Method Responsibilities:**

| Method | Description | Blocking | Error Handling |
|--------|-------------|----------|----------------|
| `register(symbol)` | Subscribes to market data and trading streams for a symbol [connector/src/connector.rs:34]() | No | Panics on internal errors |
| `order_manager()` | Returns the order manager for querying current orders [connector/src/connector.rs:37]() | No | N/A |
| `run(tx)` | Initializes WebSocket connections and starts event loops [connector/src/connector.rs:43]() | No | Sends `LiveError` via `tx` |
| `submit(symbol, order, tx)` | Places a new order on the exchange [connector/src/connector.rs:48]() | No | Sends `LiveError` via `tx` |
| `cancel(symbol, order, tx)` | Cancels an existing order [connector/src/connector.rs:53]() | No | Sends `LiveError` via `tx` |

**Key Design Principles:**
- **Non-blocking:** All methods must return immediately without blocking the main event loop [connector/src/connector.rs:39-42]().
- **Async Communication:** Responses are sent through `UnboundedSender<PublishEvent>` [connector/src/connector.rs:43]().
- **Error Isolation:** Exchange errors are conveyed as `LiveError` events via `PublishEvent::LiveEvent`, not Rust `Result::Err` [connector/src/connector.rs:10-20]().

**Sources:** [connector/src/connector.rs:22-54](), [connector/src/bybit/mod.rs:284-353]()

---

### The ConnectorBuilder Trait

The `ConnectorBuilder` trait provides a standardized way to construct connector instances from TOML configuration strings [connector/src/connector.rs:23-29]().

```rust
// From connector/src/connector.rs:23-29
pub trait ConnectorBuilder {
    type Error: Debug;

    fn build_from(config: &str) -> Result<Self, Self::Error>
    where
        Self: Sized;
}
```

**Implementation Pattern:**
Connectors parse configuration using `serde::Deserialize` [connector/src/bybit/mod.rs:104-114]().

```rust
// Configuration structure (from connector/src/bybit/mod.rs:104-114)
#[derive(Deserialize)]
pub struct Config {
    public_url: String,    // WebSocket URL for market data
    private_url: String,   // WebSocket URL for account updates
    trade_url: String,     // WebSocket URL for order operations
    rest_url: String,      // REST API base URL
    api_key: String,       // API authentication key
    secret: String,        // API secret for signing
    category: String,      // Product category (linear/spot)
    order_prefix: String,  // Prefix for order IDs (max 8 chars)
}
```

**Sources:** [connector/src/connector.rs:22-29](), [connector/src/bybit/mod.rs:258-281]()

---

### The GetOrders Trait

The `GetOrders` trait enables the connector process to retrieve current working orders, which are sent to newly connected bots during registration [connector/src/connector.rs:57-59]().

**Usage Context:**
When a bot registers an instrument via `LiveRequest::RegisterInstrument`, the publish task sends current orders to initialize the bot's local state [connector/src/main.rs:144-152]().

**Sources:** [connector/src/connector.rs:56-59](), [connector/src/main.rs:144-152]()

---

## Multi-Stream Architecture

Exchanges typically provide separate WebSocket streams for different data types. The standard pattern implements three concurrent streams managed by dedicated Tokio tasks [connector/src/bybit/mod.rs:128-255]().

### Stream Task Interaction Diagram
This diagram shows how different stream tasks interact with shared state and the event publishing system.

```mermaid
graph TB
    subgraph "Connector Implementation [connector/src/bybit/mod.rs]"
        CONN["Bybit Struct"]
        ORDERMGR["SharedOrderManager<br/>Arc&lt;Mutex&lt;OrderManager&gt;&gt;"]
        SYMBOLS["SharedSymbolSet<br/>Arc&lt;Mutex&lt;HashSet&gt;&gt;"]
    end
    
    subgraph "Public Stream Task [connector/src/bybit/public_stream.rs]"
        PUB_WS["WebSocket Connection"]
        PUB_PARSE["PublicStream::handle_message()"]
        PUB_DEPTH["FusedHashMapMarketDepth"]
        PUB_EVENT["Emit Feed Events"]
    end
    
    subgraph "Private Stream Task [connector/src/bybit/private_stream.rs]"
        PRIV_WS["WebSocket Connection"]
        PRIV_AUTH["Authentication Request"]
        PRIV_PARSE["PrivateStream::handle_message()"]
        PRIV_POS["Position Updates"]
        PRIV_ORDER["Order Updates"]
    end
    
    subgraph "Trade Stream Task [connector/src/bybit/trade_stream.rs]"
        TRADE_WS["WebSocket Connection"]
        TRADE_RX["Receive OrderOp from Sender&lt;OrderOp&gt;"]
        TRADE_SEND["Submit Order Request"]
        TRADE_RESP["Parse Response"]
    end
    
    subgraph "Event Flow"
        PUB_TX["UnboundedSender&lt;PublishEvent&gt;"]
    end
    
    CONN -->|"tokio::spawn"| PUB_WS
    CONN -->|"tokio::spawn"| PRIV_WS
    CONN -->|"tokio::spawn"| TRADE_WS
    CONN --> ORDERMGR
    CONN --> SYMBOLS
    
    PUB_WS --> PUB_PARSE
    PUB_PARSE --> PUB_DEPTH
    PUB_DEPTH --> PUB_EVENT
    PUB_EVENT --> PUB_TX
    
    PRIV_WS --> PRIV_AUTH
    PRIV_AUTH --> PRIV_PARSE
    PRIV_PARSE --> PRIV_POS
    PRIV_PARSE --> PRIV_ORDER
    PRIV_POS --> PUB_TX
    PRIV_ORDER --> PUB_TX
    
    TRADE_WS --> TRADE_RX
    TRADE_RX --> TRADE_SEND
    TRADE_SEND --> TRADE_RESP
    TRADE_RESP --> ORDERMGR
    TRADE_RESP --> PUB_TX
```

### Public Stream: Market Data
The public stream provides orderbook depth updates and trade data without authentication [connector/src/bybit/mod.rs:128-166]().

**Connection Pattern:**
```rust
// From connector/src/bybit/mod.rs:128-166
fn connect_public_stream(&self, ev_tx: UnboundedSender<PublishEvent>) {
    let public_url = self.config.public_url.clone();
    let symbol_tx = self.symbol_tx.clone();

    tokio::spawn(async move {
        let _ = Retry::new(ExponentialBackoff::default())
            .error_handler(|error: BybitError| {
                // Send ConnectionInterrupted error to bots
                ev_tx.send(PublishEvent::LiveEvent(LiveEvent::Error(LiveError::with(
                    ErrorKind::ConnectionInterrupted,
                    error.to_value(),
                )))).unwrap();
                Ok(())
            })
            .retry(|| async {
                let mut stream = PublicStream::new(ev_tx.clone(), symbol_tx.subscribe());
                stream.connect(&public_url).await?;
                Err(BybitError::ConnectionInterrupted)
            })
            .await;
    });
}
```

**Sources:** [connector/src/bybit/mod.rs:128-166](), [connector/src/bybit/public_stream.rs:1-50]()

---

### Private Stream: Account and Position
The private stream handles authenticated WebSocket connections for account-level updates [connector/src/bybit/mod.rs:168-221]().

**Key Responsibilities:**
- Authenticate WebSocket connection using API credentials [connector/src/bybit/private_stream.rs:1-50]().
- Subscribe to position and order channels.
- Parse position updates and emit `LiveEvent::Position` [connector/src/main.rs:154-163]().
- Parse order execution updates and update the shared `OrderManager`.

**Sources:** [connector/src/bybit/private_stream.rs:1-50](), [connector/src/bybit/mod.rs:168-221]()

---

### Trade Stream: Order Operations
The trade stream handles order submission and cancellation requests, providing dedicated low-latency order management [connector/src/bybit/mod.rs:223-255]().

When the connector's `submit()` or `cancel()` method is called, it validates the order and sends an `OrderOp` message through a broadcast channel to the trade stream task [connector/src/bybit/mod.rs:313-332]().

**Sources:** [connector/src/bybit/trade_stream.rs:1-50](), [connector/src/bybit/mod.rs:223-255]()

---

## Order Manager Implementation

The order manager maintains a consistent view of order states and provides validation before submission [connector/src/bybit/ordermanager.rs:1-50]().

### Order ID Management
Each connector must implement a consistent order ID mapping strategy to link exchange IDs with bot IDs [connector/src/utils.rs:279-307]().

**Order Prefix Pattern:**
- Use a configurable prefix (max 8 characters) to identify orders from this connector [connector/src/bybit/mod.rs:113]().
- Encode bot order ID into exchange order ID format.
- Parse exchange order ID back to bot order ID on responses.

**Sources:** [connector/src/bybit/ordermanager.rs:1-50](), [connector/src/utils.rs:279-307]()

---

## REST API Client

Many exchanges provide REST APIs for operations not available via WebSocket, such as fetching depth snapshots or querying account information [connector/src/bybit/rest.rs:1-50]().

### Request Signing
Most exchanges require HMAC-SHA256 or Ed25519 signatures for authenticated requests [connector/src/utils.rs:133-148]().

**HMAC-SHA256 Pattern:**
```rust
// From connector/src/utils.rs:133-142
pub fn sign_hmac_sha256(secret: &str, s: &str) -> String {
    let mut mac = Hmac::<Sha256>::new_from_slice(secret.as_bytes()).unwrap();
    mac.update(s.as_bytes());
    let hash = mac.finalize().into_bytes();
    let mut tmp = String::with_capacity(hash.len() * 2);
    for c in hash {
        write!(&mut tmp, "{c:02x}").unwrap();
    }
    tmp
}
```

**Sources:** [connector/src/utils.rs:133-148](), [connector/src/bybit/rest.rs:1-50]()

---

## Error Handling and Retry Logic

Robust error handling is critical for maintaining stable connections.

### Exponential Backoff and Retry
Use the provided `Retry` and `ExponentialBackoff` utilities to handle connection failures [connector/src/utils.rs:175-277]().

**Backoff Configuration:**
- **Initial delay:** 100ms [connector/src/utils.rs:194]().
- **Max delay:** 60 seconds [connector/src/utils.rs:195]().
- **Factor:** 2 (exponential) [connector/src/utils.rs:192]().
- **Reset interval:** 300 seconds (resets backoff if connection stays up) [connector/src/utils.rs:193]().

**Sources:** [connector/src/utils.rs:175-277](), [connector/src/bybit/mod.rs:179-220]()

---

## Integration with Connector Process

Once the connector is implemented, integrate it into the main connector process in `connector/src/main.rs`.

### Registration in main.rs
Add the connector to the match statement in the `main()` function [connector/src/main.rs:383-415]().

```rust
// From connector/src/main.rs:383-415
let mut connector: Box<dyn Connector> = match args.connector.as_str() {
    "binancefutures" => {
        let mut connector = BinanceFutures::build_from(&config).unwrap();
        connector.run(pub_tx.clone());
        Box::new(connector)
    }
    "bybit" => {
        let mut connector = Bybit::build_from(&config).unwrap();
        connector.run(pub_tx.clone());
        Box::new(connector)
    }
    // Add new connector here
    connector => {
        error!(%connector, "This connector doesn't exist.");
        exit(1);
    }
};
```

**Sources:** [connector/src/main.rs:383-415](), [connector/src/main.rs:41-46]()

---

## Message Type Conversions

Connectors must translate between exchange-specific formats and HftBacktest's unified types defined in `hftbacktest::types`.

### Feed Events
Market depth and trade events must be converted to `Event` structs [hftbacktest/src/types.rs:312-331]().

**Event Flags:**
- `LOCAL_BID_DEPTH_EVENT` [hftbacktest/src/types.rs:151]()
- `LOCAL_ASK_DEPTH_EVENT` [hftbacktest/src/types.rs:153]()
- `DEPTH_SNAPSHOT_EVENT` [hftbacktest/src/types.rs:161]()

### Order Events
Exchange order updates must be mapped to the `Order` struct [hftbacktest/src/types.rs:488-525]().

**Status Mapping:**
- `Status::New` [hftbacktest/src/types.rs:358]()
- `Status::PartiallyFilled` [hftbacktest/src/types.rs:360]()
- `Status::Filled` [hftbacktest/src/types.rs:362]()
- `Status::Canceled` [hftbacktest/src/types.rs:364]()

**Sources:** [hftbacktest/src/types.rs:147-262](), [hftbacktest/src/types.rs:312-644]()

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/release-python.yml](.github/workflows/release-python.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.readthedocs.yml](.readthedocs.yml)
- [py-hftbacktest/tests/test_hftbacktest.py](py-hftbacktest/tests/test_hftbacktest.py)

</details>



This document describes the testing strategy, continuous integration (CI) workflows, and release processes used in the HftBacktest project. It covers test organization, automated build pipelines, security scanning, and documentation deployment for the hybrid Rust-Python architecture.

---

## Testing Strategy

### Test Organization

The project employs a multi-layered testing approach across its crates and the Python interface.

| Crate/Component | Test Location | Purpose |
| :--- | :--- | :--- |
| `hftbacktest` | `hftbacktest/src/*/tests.rs` | Unit tests for core logic (depth, queue models) |
| `py-hftbacktest` | `py-hftbacktest/tests/` | Python integration and API verification |
| `connector` | `connector/src/*/tests.rs` | Live trading connector protocol tests |

### Python Integration Testing
Python tests utilize `unittest` and `numba` to verify the backtesting engine's behavior when accessed via the Python API. These tests often simulate a full backtest loop to ensure that orders are submitted, filled, and processed correctly across the Rust-Python boundary.

For example, `test_run_backtest` in `py-hftbacktest/tests/test_hftbacktest.py` [py-hftbacktest/tests/test_hftbacktest.py:58-77]() sets up a `BacktestAsset` [py-hftbacktest/tests/test_hftbacktest.py:61-73]() and runs a simulation loop using `ROIVectorMarketDepthBacktest` [py-hftbacktest/tests/test_hftbacktest.py:76-77]().

**Sources:** [py-hftbacktest/tests/test_hftbacktest.py:1-78]()

---

## CI/CD Pipeline Architecture

### GitHub Actions Workflows
The project uses GitHub Actions for automated building, security scanning, and releases.

#### Release Python Workflow
The `release-python.yml` workflow is the primary pipeline for building and publishing the `hftbacktest` Python package. It is triggered manually via `workflow_dispatch` [.github/workflows/release-python.yml:8-17]().

**Diagram: Release Pipeline Flow**
```mermaid
graph TD
    Trigger["workflow_dispatch (Manual)"] --> Setup["Global Setup<br/>Python 3.11, Rust 1.91.1"]
    
    subgraph "Parallel Build Matrix"
        Linux["linux (x86_64, aarch64, armv7)"]
        Musl["musllinux (x86_64, aarch64, armv7)"]
        Win["windows (x64)"]
        Mac["macos (aarch64, x86_64)"]
        Sdist["sdist (Source Dist)"]
    end
    
    Setup --> Linux
    Setup --> Musl
    Setup --> Win
    Setup --> Mac
    Setup --> Sdist
    
    Linux --> Upload["Upload Artifacts"]
    Musl --> Upload
    Win --> Upload
    Mac --> Upload
    Sdist --> Upload
    
    Upload --> Release["Release Job (Needs all)"]
    Release --> PyPI["Publish to PyPI<br/>maturin upload"]
```

**Sources:** [.github/workflows/release-python.yml:6-198]()

#### Build Environment Configuration
The CI environment is standardized on specific versions to ensure build reproducibility:
*   **Python:** 3.11 [.github/workflows/release-python.yml:20]()
*   **Rust:** 1.91.1 [.github/workflows/release-python.yml:21]()
*   **Maturin:** Used via `PyO3/maturin-action@v1` [.github/workflows/release-python.yml:46]()

### Cross-Platform Build Details

The build matrix ensures compatibility across major operating systems and architectures.

| Job | Target | Implementation Details |
| :--- | :--- | :--- |
| **Linux** | x86_64, aarch64, armv7 | Uses `manylinux: 2_28`. armv7 requires `gcc-multilib` [.github/workflows/release-python.yml:51-57](). |
| **Musl** | x86_64, aarch64, armv7 | Uses `manylinux: musllinux_1_2` [.github/workflows/release-python.yml:89](). |
| **Windows** | x64 | Uses `windows-latest` runner and `sccache` [.github/workflows/release-python.yml:108-127](). |
| **macOS** | aarch64, x86_64 | Uses `macos-14` (ARM) and `macos-15-intel`. Requires `openssl` via brew [.github/workflows/release-python.yml:139-152](). |

**Sources:** [.github/workflows/release-python.yml:27-164]()

---

## Security and Maintenance

### CodeQL Analysis
The project integrates GitHub's CodeQL for static analysis of the Python codebase. It runs on every push to `master` and on a weekly schedule [.github/workflows/codeql.yml:14-21]().

**Sources:** [.github/workflows/codeql.yml:1-77]()

### Stale Issue Management
To maintain a healthy issue tracker, the `stale.yml` workflow automatically marks issues as stale after 90 days of inactivity and closes them after a further 30 days [.github/workflows/stale.yml:11-16]().

**Sources:** [.github/workflows/stale.yml:1-21]()

---

## Documentation Deployment

### ReadTheDocs Configuration
The project documentation is hosted on ReadTheDocs, configured via `.readthedocs.yml`.

**Diagram: Documentation Build Process**
```mermaid
graph LR
    Trigger["Push to Master"] --> Environment["OS: ubuntu-22.04<br/>Python: 3.11"]
    Environment --> RustInstall["asdf install rust 1.91.1"]
    RustInstall --> Prepare["Copy examples/*.ipynb<br/>to docs/tutorials"]
    Prepare --> InstallPkg["pip install ./py-hftbacktest"]
    InstallPkg --> Sphinx["sphinx-build -b html"]
```

**Key Build Steps:**
1.  **Rust Setup:** The build environment installs Rust 1.91.1 via `asdf` because the Python package requires a Rust compiler to build from source during the documentation generation process [.readthedocs.yml:14-15]().
2.  **Tutorial Integration:** Jupyter notebooks from the `examples/` directory are copied into the documentation source to be rendered as tutorials [.readthedocs.yml:16]().
3.  **Package Installation:** The documentation build installs the local `py-hftbacktest` package to allow Sphinx to inspect docstrings [.readthedocs.yml:21]().

**Sources:** [.readthedocs.yml:1-24]()

---

## Release Process

The release process is semi-automated:

1.  **Trigger:** A maintainer triggers the `Release Python` workflow manually via GitHub Actions UI.
2.  **SHA Specification:** The workflow allows building from a specific commit SHA [.github/workflows/release-python.yml:11-13]().
3.  **Dry Run:** A `dry-run` flag allows verifying the build matrix without pushing to PyPI [.github/workflows/release-python.yml:14-17]().
4.  **Publishing:** If `dry-run` is false, the `release` job uses `MATURIN_PYPI_TOKEN` to upload all collected wheels and the sdist to PyPI [.github/workflows/release-python.yml:183-198]().

**Sources:** [.github/workflows/release-python.yml:6-198]()

---

# Page: Advanced Topics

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

# Page: Custom Queue Models

# Custom Queue Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Level-3 Backtesting.ipynb](examples/Level-3 Backtesting.ipynb)
- [examples/Probability Queue Models.ipynb](examples/Probability Queue Models.ipynb)
- [examples/Queue-Based Market Making in Large Tick Size Assets.ipynb](examples/Queue-Based Market Making in Large Tick Size Assets.ipynb)
- [hftbacktest/src/backtest/models/queue.rs](hftbacktest/src/backtest/models/queue.rs)

</details>



## Purpose and Scope

This document provides a detailed technical guide to implementing custom queue position models for order fill simulation in HftBacktest. Queue models estimate when a passive limit order resting in the order book will be filled based on market activity. This is critical for realistic backtesting because the fill timing of maker orders significantly affects strategy profitability.

For an overview of the built-in queue models (`RiskAdverseQueueModel`, `ProbQueueModel`, `L3FIFOQueueModel`) and their usage, see [Queue Models](#2.4). For information about using Level-3 Market-By-Order data, see [Level-3 Order Book Backtesting](#7.4).

This page covers:
- The `QueueModel<MD>` trait for Level-2 aggregated order book data
- The `Probability` trait for custom probability functions
- The `L3QueueModel<MD>` trait for Level-3 Market-By-Order data
- Integration with exchange processors
- Implementation examples

---

## Queue Position Estimation Overview

When a limit order is placed in the order book, it joins a queue behind other orders at the same price level. The order's position in this queue determines when it will be filled. Queue position modeling estimates:

1. **Initial queue position**: How much quantity is ahead of your order when it's placed.
2. **Queue advancement**: How the position changes as trades occur and orders are canceled.
3. **Fill determination**: Whether and when your order reaches the front and gets filled.

The challenge is that with Level-2 (aggregated) market data, you only see total quantity at each price level, not individual order positions. Queue models use statistical methods to estimate queue dynamics from this limited information.

**Queue Position Lifecycle:**

```mermaid
graph TB
    NewOrder["New Order Submitted<br/>@price_tick"]
    InitQueue["new_order()<br/>Initialize Queue Position<br/>order.q = front_qty"]
    
    MarketEvent{"Market Event"}
    TradeEvent["Trade at Same Price<br/>trade(order, qty, depth)"]
    DepthEvent["Depth Change at Same Price<br/>depth(order, prev_qty, new_qty, depth)"]
    
    CheckFill["is_filled(order, depth)<br/>Returns fillable qty"]
    Filled{"Qty > 0?"}
    Execute["Order Filled/Partially Filled"]
    
    NewOrder --> InitQueue
    InitQueue --> MarketEvent
    MarketEvent --> TradeEvent
    MarketEvent --> DepthEvent
    TradeEvent --> CheckFill
    DepthEvent --> CheckFill
    CheckFill --> Filled
    Filled -->|Yes| Execute
    Filled -->|No| MarketEvent

    style InitQueue fill:#f9f9f9
    style CheckFill fill:#f9f9f9
    style Execute fill:#f9f9f9
```

**Sources:** [hftbacktest/src/backtest/models/queue.rs:24-40]()

---

## The QueueModel Trait

The `QueueModel<MD>` trait defines the interface for Level-2 queue position models. It operates on aggregated market depth data where individual orders are not visible.

### Trait Definition

```rust
pub trait QueueModel<MD>
where
    MD: MarketDepth,
{
    fn new_order(&self, order: &mut Order, depth: &MD);
    fn trade(&self, order: &mut Order, qty: f64, depth: &MD);
    fn depth(&self, order: &mut Order, prev_qty: f64, new_qty: f64, depth: &MD);
    fn is_filled(&self, order: &mut Order, depth: &MD) -> f64;
}
```

**Sources:** [hftbacktest/src/backtest/models/queue.rs:25-40]()

### Method Responsibilities

| Method | When Called | Purpose |
|--------|-------------|---------|
| `new_order` | Exchange accepts the order | Initialize queue position in `order.q` |
| `trade` | Trade occurs at order's price | Adjust queue position based on trade quantity |
| `depth` | Depth quantity changes at order's price | Adjust queue position based on book changes |
| `is_filled` | After `trade` or `depth` events | Return quantity that should be filled (0 if none) |

### The Order.q Field

Queue models store their state in `order.q: Box<dyn AnyClone>`, allowing each model to maintain custom data structures. `AnyClone` is a trait that allows for cloning and downcasting `Box<dyn Any>`.

- **RiskAdverseQueueModel**: Stores `f64` representing quantity ahead in queue. [hftbacktest/src/backtest/models/queue.rs:73-73]()
- **ProbQueueModel**: Stores `QueuePos` struct with `front_q_qty` and `cum_trade_qty`. [hftbacktest/src/backtest/models/queue.rs:98-103]()

**Example: Accessing Queue State**

```rust
// In RiskAdverseQueueModel
let front_q_qty = order.q.as_any_mut().downcast_mut::<f64>().unwrap();
*front_q_qty -= qty;

// In ProbQueueModel
let q = order.q.as_any_mut().downcast_mut::<QueuePos>().unwrap();
q.front_q_qty -= qty;
q.cum_trade_qty += qty;
```

**Sources:** [hftbacktest/src/backtest/models/queue.rs:77-79](), [hftbacktest/src/backtest/models/queue.rs:176-179]()

---

## Implementing Custom Probability Functions

The `ProbQueueModel` uses a probability function to estimate how queue position changes when book depth changes. You can implement custom probability functions by implementing the `Probability` trait.

### The Probability Trait

```rust
pub trait Probability {
    fn prob(&self, front: f64, back: f64) -> f64;
}
```

The `prob` method returns the probability (0.0 to 1.0) that a given quantity decrease came from behind your order, given:
- `front`: Quantity ahead of your order.
- `back`: Quantity behind your order.

**Sources:** [hftbacktest/src/backtest/models/queue.rs:125-128]()

### How ProbQueueModel Uses Probability

When depth decreases at a price level, `ProbQueueModel` estimates how much came from ahead vs. behind:

```rust
let mut prob = self.prob.prob(front, back);
if prob.is_infinite() {
    prob = 1.0;
}

let est_front = front - (1.0 - prob) * chg + (back - prob * chg).min(0.0);
q.front_q_qty = est_front.min(new_qty);
```

**Sources:** [hftbacktest/src/backtest/models/queue.rs:198-204]()

### Built-in Probability Functions

HftBacktest provides several probability function implementations:

| Function | Formula | Use Case |
|----------|---------|----------|
| `PowerProbQueueFunc` | `f(back) / (f(back) + f(front))` where `f(x) = x^n` | Adjustable aggressiveness with power parameter. [hftbacktest/src/backtest/models/queue.rs:221-230]() |
| `LogProbQueueFunc` | `ln(1+back) / (ln(1+back) + ln(1+front))` | Logarithmic scaling. [hftbacktest/src/backtest/models/queue.rs:249-258]() |
| `LogProbQueueFunc2` | `ln(1+back) / ln(1+back+front)` | Alternative logarithmic. [hftbacktest/src/backtest/models/queue.rs:271-280]() |
| `PowerProbQueueFunc2` | `f(back) / f(back+front)` where `f(x) = x^n` | Alternative power function. [hftbacktest/src/backtest/models/queue.rs:293-302]() |
| `PowerProbQueueFunc3` | `1 - f(front/(front+back))` where `f(x) = x^n` | Inverse formulation. [hftbacktest/src/backtest/models/queue.rs:315-324]() |

---

## The L3QueueModel Trait

For Level-3 Market-By-Order data, where individual orders are visible, HftBacktest provides the `L3QueueModel<MD>` trait. This trait manages the interaction between backtest orders and market feed orders with precise queue positioning.

### Trait Definition

```rust
pub trait L3QueueModel<MD> {
    fn contains_backtest_order(&self, order_id: OrderId) -> bool;
    fn on_best_bid_update(&mut self, prev_best_tick: i64, new_best_tick: i64) -> Result<Vec<Order>, BacktestError>;
    fn on_best_ask_update(&mut self, prev_best_tick: i64, new_best_tick: i64) -> Result<Vec<Order>, BacktestError>;
    fn add_backtest_order(&mut self, order: Order, depth: &MD) -> Result<(), BacktestError>;
    fn add_market_feed_order(&mut self, order: &Event, depth: &MD) -> Result<(), BacktestError>;
    fn cancel_backtest_order(&mut self, order_id: OrderId, depth: &MD) -> Result<Order, BacktestError>;
    fn cancel_market_feed_order(&mut self, order_id: OrderId, depth: &MD) -> Result<(), BacktestError>;
    fn modify_backtest_order(&mut self, order_id: OrderId, order: &mut Order, depth: &MD) -> Result<(), BacktestError>;
    fn modify_market_feed_order(&mut self, order_id: OrderId, order: &Event, depth: &MD) -> Result<(), BacktestError>;
    fn fill_market_feed_order<const DELETE: bool>(&mut self, order_id: OrderId, order: &Event, depth: &MD) -> Result<Vec<Order>, BacktestError>;
    fn clear_orders(&mut self, side: Side) -> Vec<Order>;
}
```

**Sources:** [hftbacktest/src/backtest/models/queue.rs:382-471]()

### L3FIFOQueueModel Implementation

The `L3FIFOQueueModel` maintains FIFO queues at each price level, interleaving backtest orders with market feed orders.

**State Structure:**

```rust
pub struct L3FIFOQueueModel {
    pub backtest_orders: HashMap<OrderId, (Side, i64)>,
    pub mkt_feed_orders: HashMap<OrderId, (Side, i64)>,
    pub bid_queue: HashMap<i64, VecDeque<Order>>,
    pub ask_queue: HashMap<i64, VecDeque<Order>>,
}
```

**Order Source Tagging:**

Each order in the queue is tagged with its source using `order.q`. The `L3OrderSource` enum identifies whether an order came from the market feed or the backtest.

```rust
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum L3OrderSource {
    MarketFeed,
    Backtest,
}
```

**Sources:** [hftbacktest/src/backtest/models/queue.rs:332-337](), [hftbacktest/src/backtest/models/queue.rs:480-495]()

### Integration with Exchange Processors

Exchange processors call queue model methods when processing market events. For example, `PartialFillExchange` interacts with the `QueueModel` as follows:

```mermaid
graph LR
    Event["Market Event<br/>(Depth/Trade)"]
    Exchange["PartialFillExchange"]
    
    DepthUpdate["on_bid_qty_chg()<br/>on_ask_qty_chg()"]
    TradeCheck["check_if_buy_filled()<br/>check_if_sell_filled()"]
    
    QueueModel["QueueModel Methods"]
    DepthCall["depth(order, prev_qty, new_qty)"]
    TradeCall["trade(order, qty)"]
    FillCall["is_filled(order) -> qty"]
    
    FillOrder["fill(order, exec_qty)"]
    
    Event --> Exchange
    Exchange --> DepthUpdate
    Exchange --> TradeCheck
    DepthUpdate --> QueueModel
    TradeCheck --> QueueModel
    QueueModel --> DepthCall
    QueueModel --> TradeCall
    QueueModel --> FillCall
    FillCall --> FillOrder

    style Exchange fill:#f9f9f9
    style QueueModel fill:#f9f9f9
```

**Sources:** [hftbacktest/src/backtest/models/queue.rs:25-40]()

---

## Implementation Checklist

### For L2 QueueModel

- [ ] Define a struct for your queue model.
- [ ] Implement `QueueModel<MD>` trait. [hftbacktest/src/backtest/models/queue.rs:25]()
- [ ] Define what data to store in `order.q` (must implement `AnyClone`). [hftbacktest/src/backtest/models/queue.rs:46]()
- [ ] Implement `new_order()`: Initialize queue position. [hftbacktest/src/backtest/models/queue.rs:31]()
- [ ] Implement `trade()`: Handle queue advancement on trades. [hftbacktest/src/backtest/models/queue.rs:34]()
- [ ] Implement `depth()`: Handle queue changes when depth changes. [hftbacktest/src/backtest/models/queue.rs:37]()
- [ ] Implement `is_filled()`: Determine if order should fill. [hftbacktest/src/backtest/models/queue.rs:39]()

### For Probability Functions

- [ ] Define a struct for your probability function.
- [ ] Implement `Probability` trait. [hftbacktest/src/backtest/models/queue.rs:125]()
- [ ] Implement `prob()` method returning value in [0, 1]. [hftbacktest/src/backtest/models/queue.rs:127]()
- [ ] Use with `ProbQueueModel::new(your_prob_func)`. [hftbacktest/src/backtest/models/queue.rs:152]()

### For L3 L3QueueModel

- [ ] Define struct with order queues and lookup maps. [hftbacktest/src/backtest/models/queue.rs:480]()
- [ ] Implement `L3QueueModel<MD>` trait. [hftbacktest/src/backtest/models/queue.rs:382]()
- [ ] Handle backtest order lifecycle: add, modify, cancel.
- [ ] Handle market feed order lifecycle: add, modify, cancel, fill.
- [ ] Implement crossing detection: `on_best_bid_update`, `on_best_ask_update`. [hftbacktest/src/backtest/models/queue.rs:385-391]()

**Sources:** [hftbacktest/src/backtest/models/queue.rs:1-1069]()

---

# Page: Accelerated Backtesting

# Accelerated Backtesting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Accelerated Backtesting.ipynb](examples/Accelerated Backtesting.ipynb)
- [examples/Fusing Depth Data.ipynb](examples/Fusing Depth Data.ipynb)
- [examples/Market Making with Alpha - APT.ipynb](examples/Market Making with Alpha - APT.ipynb)
- [examples/Market Making with Alpha - Basis.ipynb](examples/Market Making with Alpha - Basis.ipynb)
- [examples/Market Making with Alpha - Order Book Imbalance.ipynb](examples/Market Making with Alpha - Order Book Imbalance.ipynb)
- [hftbacktest/src/backtest/mod.rs](hftbacktest/src/backtest/mod.rs)
- [hftbacktest/src/backtest/proc/mod.rs](hftbacktest/src/backtest/proc/mod.rs)

</details>



## Purpose and Scope

This page describes the accelerated backtesting approach in HftBacktest, which trades simulation accuracy for significantly improved speed. This technique is designed for rapid strategy prototyping and parameter optimization when the full accuracy of queue position modeling is not critical.

For standard high-accuracy backtesting with queue position simulation, see [Backtesting](#2). For queue position estimation models, see [Queue Models](#2.4).

---

## Overview

Standard backtesting in HftBacktest provides highly accurate results by:
- Processing every market depth update [hftbacktest/src/backtest/proc/mod.rs:129-139]()
- Estimating queue positions for each order [hftbacktest/src/backtest/mod.rs:234-240]()
- Modeling order response latency separately from entry latency [hftbacktest/src/backtest/proc/mod.rs:98-100]()
- Simulating partial fills based on queue advancement [hftbacktest/src/backtest/mod.rs:126-131]()

However, this accuracy comes at the cost of computational speed. Accelerated backtesting improves performance by **precomputing fill conditions** for discrete time intervals and processing the backtest in a single loop iteration without maintaining separate local and exchange states.

### Performance vs. Accuracy Trade-off

| Aspect | Standard Backtesting | Accelerated Backtesting |
|--------|---------------------|------------------------|
| Queue position modeling | Full estimation with multiple models | Ignored |
| Order response latency | Fully modeled | Ignored |
| Order entry latency | Modeled | Modeled |
| Feed latency | Modeled | Modeled |
| Partial fills | Supported | Not supported (all-or-nothing) |
| Market depth replay | Full event-by-event | Interval-based sampling |
| Processing speed | Slower | Significantly faster |

**Sources:** [examples/Accelerated Backtesting.ipynb:11-18]()

---

## Key Simplifications

### What is Modeled

- **Feed latency**: Delay between exchange timestamp and local timestamp [examples/Accelerated Backtesting.ipynb:14-15]()
- **Order entry latency**: Time for order to reach exchange after submission [examples/Accelerated Backtesting.ipynb:14-15]()
- **Best bid/ask at order acknowledgment**: Market state when order accepted [examples/Accelerated Backtesting.ipynb:96-97]()

### What is Ignored

- **Queue position**: Orders do not track their position in the order book queue [examples/Accelerated Backtesting.ipynb:13-14]()
- **Order response latency**: State changes (acceptance, fills, cancellations) reflected immediately on local side [examples/Accelerated Backtesting.ipynb:59-60]()
- **Partial fills**: Orders either completely fill or not at all [examples/Accelerated Backtesting.ipynb:15-16]()
- **Granular depth updates**: Only samples market state at interval boundaries [examples/Accelerated Backtesting.ipynb:13-14]()

This approach is most suitable when:
- Tick sizes are small relative to spreads (less importance of queue position) [examples/Accelerated Backtesting.ipynb:16-17]()
- Strategy logic doesn't rely heavily on partial fills
- Rapid iteration and parameter optimization are priorities [examples/Accelerated Backtesting.ipynb:11-12]()
- Approximate performance metrics are sufficient for initial testing

**Sources:** [examples/Accelerated Backtesting.ipynb:11-18]()

---

## Fill Logic

### Fill Conditions

Orders are eligible for fill when the market price **strictly crosses** the order price [examples/Accelerated Backtesting.ipynb:35]():

**Buy Order Fills When:**
```
order_price >= best_ask  OR  order_price > sell_trade_price
```

**Sell Order Fills When:**
```
order_price <= best_bid  OR  order_price < buy_trade_price
```

**Important:** Equality at trade price does NOT count as a fill (since queue position is ignored):
- `buy_price == sell_trade_price` → **NOT FILLED** [examples/Accelerated Backtesting.ipynb:32]()
- `sell_price == buy_trade_price` → **NOT FILLED** [examples/Accelerated Backtesting.ipynb:33]()

### Interval-Based Fill Prices

For a time interval `[t_i, t_i+1]`, fill prices are precomputed as [examples/Accelerated Backtesting.ipynb:38]():

**Bid Fill Price** (applies to buy orders):
```python
bid_fill_price = min(
    lowest_best_ask_over_interval,
    lowest_sell_trade_price_over_interval + tick_size
)
```

An open buy order with `order_price >= bid_fill_price` is considered filled in the interval [examples/Accelerated Backtesting.ipynb:42-47]().

**Ask Fill Price** (applies to sell orders):
```python
ask_fill_price = max(
    highest_best_bid_over_interval,
    highest_buy_trade_price_over_interval - tick_size
)
```

An open sell order with `order_price <= ask_fill_price` is considered filled in the interval [examples/Accelerated Backtesting.ipynb:52-57]().

**Sources:** [examples/Accelerated Backtesting.ipynb:21-62]()

---

## Preprocessed Data Structure

### Timeline Diagram

The following diagram illustrates the temporal relationship between local timestamps, exchange timestamps, and precomputed fill conditions:

```mermaid
sequenceDiagram
    participant Local as "Local (Strategy)"
    participant Exchange as "Exchange"
    
    Note over Local: local_ts[t]
    Note over Local: best_bid[t], best_ask[t]
    
    Local->>Exchange: Submit order<br/>(order entry latency)
    
    Note over Exchange: order_ack_ts[t]<br/>best_bid_ack[t]<br/>best_ask_ack[t]
    
    Note over Exchange: bid_fill_ack[t]<br/>ask_fill_ack[t]<br/>(fills before ack)
    
    Note over Exchange: bid_fill_after_ack[t]<br/>ask_fill_after_ack[t]<br/>(fills after ack)
    
    Note over Exchange: bid_fill[t+1]<br/>ask_fill[t+1]
    
    Note over Local: local_ts[t+1]
    Note over Local: best_bid[t+1], best_ask[t+1]
```

**Preprocessed Data Row Structure**

Each preprocessed row `t` contains [examples/Accelerated Backtesting.ipynb:70-91]():

| Field | Description |
|-------|-------------|
| `local_ts[t]` | Local timestamp (strategy side) |
| `best_bid[t]`, `best_ask[t]` | Market state at local timestamp |
| `order_ack_ts[t]` | Exchange timestamp when order from `local_ts[t]` is acknowledged |
| `best_bid_ack[t]`, `best_ask_ack[t]` | Best bid/ask at order acknowledgment time |
| `bid_fill_ack[t]`, `ask_fill_ack[t]` | Fill prices from `local_ts[t]` to `order_ack_ts[t]` |
| `bid_fill_after_ack[t]`, `ask_fill_after_ack[t]` | Fill prices from `order_ack_ts[t]` to `local_ts[t+1]` |
| `bid_fill[t+1]`, `ask_fill[t+1]` | Fill prices from `local_ts[t]` to `local_ts[t+1]` |

### Order Lifecycle Examples

**New Order Submission at `local_ts[t]`:**

1. Order checked for acceptance using `best_bid_ack[t]` or `best_ask_ack[t]` (for GTX or marketable orders) [examples/Accelerated Backtesting.ipynb:96-97]()
2. If accepted, checked for fill until `local_ts[t+1]` using `bid_fill_after_ack[t]` or `ask_fill_after_ack[t]` [examples/Accelerated Backtesting.ipynb:96-97]()
3. Strategy becomes aware of fill at `local_ts[t+1]` [examples/Accelerated Backtesting.ipynb:96-97]()

**Cancel Order Submission at `local_ts[t]`:**

1. Open order checked if filled before cancel acknowledgment using `bid_fill_ack[t]` or `ask_fill_ack[t]` [examples/Accelerated Backtesting.ipynb:98]()
2. Strategy becomes aware of result at `local_ts[t+1]` [examples/Accelerated Backtesting.ipynb:98]()

**Existing Open Order:**

- Checked for fill using `bid_fill[t+1]` or `ask_fill[t+1]` based on fill conditions [examples/Accelerated Backtesting.ipynb:94]()
- Strategy becomes aware of fill at `local_ts[t+1]` [examples/Accelerated Backtesting.ipynb:94]()

**Sources:** [examples/Accelerated Backtesting.ipynb:64-136]()

---

## Data Preprocessing Implementation

### Clock Management

```mermaid
classDiagram
    class Clock {
        +int64[] timestamp
        +int64 rn
        +int64 ts
        +__init__(timestamp, rn)
        +next()
    }
    
    note for Clock "Manages iteration through<br/>timestamp arrays for<br/>different data sources"
```

The `Clock` class tracks the current row number (`rn`) and timestamp (`ts`) for a particular data source (e.g., book ticker, trades). When timestamps are exhausted, `ts` is set to `INVALID_MAX` [examples/Accelerated Backtesting.ipynb:164-189]().

### Event Selection

```python
select_event(timestamps) -> int
```

Selects the data source with the earliest timestamp to process next, enabling synchronized replay across multiple feeds (book ticker, trades, etc.) [examples/Accelerated Backtesting.ipynb:191-200]().

### Order Latency Interpolation

```mermaid
classDiagram
    class IntpOrderLatency {
        +int64 rn
        +order_latency_dtype[] data
        +__init__(data)
        +entry(timestamp) int64
    }
    
    class order_latency_dtype {
        int64 req_ts
        int64 exch_ts
        int64 resp_ts
        int64 _padding
    }
    
    IntpOrderLatency --> order_latency_dtype
    
    note for IntpOrderLatency "Interpolates order entry<br/>latency based on historical<br/>latency samples"
```

The `IntpOrderLatency` class computes order entry latency at arbitrary timestamps by linear interpolation between recorded latency samples [examples/Accelerated Backtesting.ipynb:206-248]():

```python
entry_latency = (next_latency - prev_latency) / (next_req_ts - prev_req_ts) 
                * (timestamp - prev_req_ts) + prev_latency
```

### Fill Price Computation

The `ack_order()` function computes fill prices around the order acknowledgment timestamp [examples/Accelerated Backtesting.ipynb:252-283]():

**Inputs:**
- `tick_size`: Instrument tick size
- `order_ack_ts`: Timestamp when order acknowledged by exchange
- `next_local_ts`: Next local timestamp (interval end)
- Book ticker and trades data with current row numbers and timestamps

**Outputs:**
- `best_bid_tick_ack`, `best_ask_tick_ack`: Market state at acknowledgment
- `bid_fill_tick_ack`, `ask_fill_tick_ack`: Fill prices before acknowledgment
- `bid_fill_tick`, `ask_fill_tick`: Fill prices from `local_ts[t]` to `next_local_ts`

The function iterates through book ticker and trades data, tracking:
- Lowest best ask and highest best bid
- Highest buy trade price and lowest sell trade price
- Different fill price ranges based on acknowledgment time

**Sources:** [examples/Accelerated Backtesting.ipynb:144-283]()

---

## Preprocessing Pipeline

```mermaid
flowchart TD
    Input["Raw Market Data<br/>(Book Ticker + Trades)"]
    Latency["Order Latency Data<br/>(Historical Samples)"]
    
    Clock1["Clock: Book Ticker"]
    Clock2["Clock: Trades"]
    Clock3["Clock: Local Timestamps"]
    
    SelectEvent["select_event()<br/>Choose earliest timestamp"]
    
    IntpLatency["IntpOrderLatency<br/>Compute entry latency"]
    
    AckOrder["ack_order()<br/>Compute fill prices"]
    
    Output["Preprocessed Data<br/>(Interval-based rows)"]
    
    Input --> Clock1
    Input --> Clock2
    Input --> Clock3
    
    Latency --> IntpLatency
    
    Clock1 --> SelectEvent
    Clock2 --> SelectEvent
    Clock3 --> SelectEvent
    
    SelectEvent --> AckOrder
    IntpLatency --> AckOrder
    
    AckOrder --> Output
    
    Output -.-> BacktestLoop["Single-loop<br/>backtesting"]
```

### Preprocessing Steps

1. **Initialize Clocks**: Create `Clock` instances for book ticker, trades, and desired local timestamp intervals [examples/Accelerated Backtesting.ipynb:164-189]().
2. **For each local timestamp interval `[t, t+1]`**:
   - Compute order entry latency using `IntpOrderLatency.entry()` [examples/Accelerated Backtesting.ipynb:235-248]().
   - Determine `order_ack_ts[t]` = `local_ts[t]` + entry latency
   - Call `ack_order()` to compute fill prices and market state at acknowledgment [examples/Accelerated Backtesting.ipynb:252-283]().
   - Store precomputed values in row `t`
3. **Save preprocessed data**: Write to NPZ file for fast loading

**Sources:** [examples/Accelerated Backtesting.ipynb:144-283]()

---

## Code Entity Map

```mermaid
graph TB
    subgraph "Data Structures"
        OrderLatencyDtype["order_latency_dtype<br/>{req_ts, exch_ts, resp_ts}"]
    end
    
    subgraph "Core Classes"
        Clock["Clock<br/>(timestamp management)"]
        IntpOrderLatency["IntpOrderLatency<br/>(latency interpolation)"]
    end
    
    subgraph "Processing Functions"
        SelectEvent["select_event()<br/>(event scheduling)"]
        AckOrder["ack_order()<br/>(fill price computation)"]
    end
    
    subgraph "Constants"
        InvalidMin["INVALID_MIN = 0"]
        InvalidMax["INVALID_MAX = 2^63-2"]
    end
    
    Clock --> InvalidMax
    IntpOrderLatency --> OrderLatencyDtype
    SelectEvent --> Clock
    AckOrder --> Clock
    AckOrder --> IntpOrderLatency
```

**File Locations:**

| Entity | Location |
|--------|----------|
| `Clock` class | [examples/Accelerated Backtesting.ipynb:164-189]() |
| `IntpOrderLatency` class | [examples/Accelerated Backtesting.ipynb:206-248]() |
| `select_event()` function | [examples/Accelerated Backtesting.ipynb:191-200]() |
| `ack_order()` function | [examples/Accelerated Backtesting.ipynb:252-283]() |
| `order_latency_dtype` | [examples/Accelerated Backtesting.ipynb:210]() |

**Sources:** [examples/Accelerated Backtesting.ipynb:144-283]()

---

## Usage Considerations

### When to Use Accelerated Backtesting

✅ **Good Use Cases:**
- Initial strategy prototyping and rapid iteration [examples/Accelerated Backtesting.ipynb:11-12]()
- Parameter grid search and optimization
- Strategies on small-tick instruments (crypto with 0.01 tick sizes) [examples/Accelerated Backtesting.ipynb:16-17]()
- Scenarios where queue position is less critical
- Performance screening across many instruments

❌ **Poor Use Cases:**
- Final strategy validation before live deployment
- Large-tick instruments where queue position matters [examples/Accelerated Backtesting.ipynb:16-17]()
- Strategies heavily reliant on partial fills [examples/Accelerated Backtesting.ipynb:15-16]()
- Precise risk management requiring accurate fill simulation
- Regulatory compliance requiring audit-grade backtests

### Workflow Recommendation

1. **Develop** strategy logic using accelerated backtesting for speed
2. **Optimize** parameters using accelerated backtesting
3. **Validate** final parameters using standard backtesting with queue models
4. **Deploy** to live trading after full accuracy validation

This two-stage approach balances development speed with deployment accuracy.

**Sources:** [examples/Accelerated Backtesting.ipynb:11-18]()

---

## Comparison with Standard Backtesting

```mermaid
flowchart LR
    subgraph Standard["Standard Backtesting"]
        direction TB
        StdLoop["Event-by-event loop"]
        StdQueue["Queue position tracking"]
        StdLatency["Separate local/exchange state"]
        StdPartial["Partial fill simulation"]
        
        StdLoop --> StdQueue --> StdLatency --> StdPartial
    end
    
    subgraph Accelerated["Accelerated Backtesting"]
        direction TB
        AccPreproc["Preprocess fill conditions"]
        AccInterval["Interval-based processing"]
        AccSingle["Single state, single loop"]
        AccFull["All-or-nothing fills"]
        
        AccPreproc --> AccInterval --> AccSingle --> AccFull
    end
    
    Standard -->|"Higher Accuracy<br/>Lower Speed"| Result1["Detailed fills<br/>Queue effects"]
    Accelerated -->|"Lower Accuracy<br/>Higher Speed"| Result2["Approximate fills<br/>No queue effects"]
```

**Sources:** [examples/Accelerated Backtesting.ipynb:11-62], [hftbacktest/src/backtest/mod.rs:125-145]()

---

# Page: Latency Impact Analysis

# Latency Impact Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/latencies.png](docs/images/latencies.png)
- [docs/images/latency-comparison.png](docs/images/latency-comparison.png)
- [docs/images/liquidity-and-trade-activities.png](docs/images/liquidity-and-trade-activities.png)
- [examples/Data Preparation.ipynb](examples/Data Preparation.ipynb)
- [examples/Order Latency Data.ipynb](examples/Order Latency Data.ipynb)
- [hftbacktest/examples/1_ticker.py](hftbacktest/examples/1_ticker.py)
- [hftbacktest/examples/2_download_tardis.py](hftbacktest/examples/2_download_tardis.py)
- [hftbacktest/examples/4_latency.py](hftbacktest/examples/4_latency.py)
- [hftbacktest/examples/5_backtest.py](hftbacktest/examples/5_backtest.py)
- [hftbacktest/examples/6_gridsearch.py](hftbacktest/examples/6_gridsearch.py)

</details>



## Purpose and Scope

This page explains methods for analyzing how order and feed latency affect strategy profitability. Understanding latency sensitivity is critical for determining whether a strategy is viable in production and setting realistic performance expectations.

In `hftbacktest`, latency is modeled through `constant_order_latency` or `intp_order_latency` methods on the `BacktestAsset` class. This page focuses on the technical implementation of latency analysis, the data flow for generating latency files, and how to interpret the resulting performance metrics.

Sources: [hftbacktest/examples/4_latency.py:1-46](), [examples/Order Latency Data.ipynb:1-12]()

---

## Latency Modeling Architecture

The system supports two primary methods for injecting latency into a backtest. These models simulate the time it takes for an order to reach the exchange (entry latency) and the time it takes for the response to return to the local bot (response latency).

### Component Interaction

```mermaid
graph TD
    subgraph "Local State (Bot)"
        "BotAPI"["Bot API"]
        "LocalTS"["local_ts (Event Receipt)"]
    end

    subgraph "Latency Model"
        "OrderEntry"["Order Entry Latency"]
        "OrderResp"["Order Response Latency"]
    end

    subgraph "Exchange Model"
        "ExchTS"["exch_ts (Execution)"]
    end

    "BotAPI" -- "Submit Order" --> "OrderEntry"
    "OrderEntry" -- "req_ts + entry_lat" --> "ExchTS"
    "ExchTS" -- "Execution Result" --> "OrderResp"
    "OrderResp" -- "exch_ts + resp_lat" --> "resp_ts (Bot Receipt)"
```

### Data Flow for Latency Calculation
The framework allows generating realistic order latency by correlating it with feed latency (the difference between exchange timestamp and local receipt timestamp).

| Variable | Definition | Source |
| :--- | :--- | :--- |
| `exch_ts` | Timestamp when the event occurred at the exchange | [hftbacktest/examples/4_latency.py:32]() |
| `local_ts` | Timestamp when the event was received locally | [hftbacktest/examples/4_latency.py:33]() |
| `feed_latency` | `local_ts - exch_ts` | [hftbacktest/examples/4_latency.py:34]() |
| `req_ts` | Timestamp when the bot submits a request | [hftbacktest/examples/4_latency.py:38]() |
| `order_exch_ts` | Timestamp when the order arrives at the exchange | [hftbacktest/examples/4_latency.py:39]() |
| `resp_ts` | Timestamp when the bot receives the response | [hftbacktest/examples/4_latency.py:40]() |

Sources: [hftbacktest/examples/4_latency.py:29-45](), [examples/Data Preparation.ipynb:61-68]()

---

## Generating Latency Data

To obtain realistic backtesting results, it is recommended to collect actual historical order latency. If this is unavailable, `hftbacktest` provides utilities to artificially generate latency data using multipliers and offsets applied to the observed feed latency.

### Latency Generation Logic
The function `generate_order_latency_nb` demonstrates the mathematical relationship used to synthesize latency:

```python
# Synthesis of order entry and response latency
order_entry_latency = mul_entry * feed_latency + offset_entry
order_resp_latency = mul_resp * feed_latency + offset_resp

# Resulting timestamps
order_exch_ts = req_ts + order_entry_latency
resp_ts = order_exch_ts + order_resp_latency
```

### Order Latency Data Structure
Latency files are typically stored as compressed NumPy files (`.npz`) containing a structured array with the following fields:

| Field | Type | Description |
| :--- | :--- | :--- |
| `req_ts` | `i8` | Local request timestamp |
| `exch_ts` | `i8` | Exchange arrival timestamp |
| `resp_ts` | `i8` | Local response receipt timestamp |

Sources: [hftbacktest/examples/4_latency.py:29-45](), [hftbacktest/examples/4_latency.py:64-67]()

---

## Parameter Sweep Methodology

A standard approach to latency impact analysis involves a parameter sweep where the `mul_entry` and `mul_resp` factors are varied to see how strategy profitability (PnL) and risk metrics (Sharpe ratio) degrade.

### Implementation Pattern
The `hftbacktest` examples use a combination of Python for orchestration and Rust for execution to perform these sweeps in parallel.

```mermaid
graph LR
    subgraph "Python Orchestrator"
        "ParamGrid"["Parameter Grid"]
        "Pool"["multiprocessing.Pool"]
    end

    subgraph "Rust Backtest Instance"
        "Asset"["BacktestAsset"]
        "ExchModel"["Exchange Model"]
    end

    "ParamGrid" --> "Pool"
    "Pool" -- "Spawn Process" --> "Rust Backtest Instance"
    "Rust Backtest Instance" -- "Output Result" --> "CSV/NPZ"
```

### Latency File Integration
In the Rust-based backtest configuration, latency files are passed alongside data files to provide the temporal model for order execution:

```bash
./gridtrading_backtest_args \
  --data-files ./BTCUSDT_20240501.npz \
  --latency-files ./latency_20240501.npz \
  ...
```

Sources: [hftbacktest/examples/5_backtest.py:48-65](), [hftbacktest/examples/6_gridsearch.py:51-67]()

---

## Analyzing Performance Degradation

When evaluating the impact of latency, specific market conditions and strategy types show different sensitivity profiles.

### Liquidity and Trade Activity
Latency impact is often non-linear and correlated with market volatility and order book liquidity. Strategies that rely on high-frequency queue position (e.g., Market Making) are significantly more sensitive than those with longer holding periods.

| Activity Type | Sensitivity | Reason |
| :--- | :--- | :--- |
| **Market Making** | High | Relies on capturing spread before price moves |
| **Arbitrage** | Critical | Purely latency-driven race to capture mispricing |
| **Trend Following** | Low | Holding periods usually exceed latency jitter |

### Comparison Metrics
Key metrics to track across different latency scenarios:
1. **Fill Rate**: Percentage of submitted limit orders that result in a trade.
2. **Adverse Selection**: Frequency of being filled just before a significant price move against the position.
3. **Queue Position**: How often the bot reaches the front of the queue before the price level is exhausted.

Sources: [docs/images/latency-comparison.png:1-23](), [docs/images/liquidity-and-trade-activities.png:1-23](), [docs/images/latencies.png:1-20]()

---

## Technical Implementation Details

### Feed Latency Correction
During data preparation, the `convert` utility (e.g., `binancefutures.convert`) calculates the drift between local and exchange clocks to ensure the backtest environment accurately reflects the "view" the bot had at that moment in time.

```python
# Output from data conversion utility
# "local_timestamp is ahead of exch_timestamp by 1272156851"
data = binancefutures.convert('raw_data.gz', combined_stream=True)
```

### Event Reordering
The conversion process reorders events based on `local_ts` to ensure that the backtest engine processes information in the exact order it was received by the live trading system, preventing look-ahead bias caused by exchange-side timestamping.

Sources: [examples/Data Preparation.ipynb:89-104](), [examples/Data Preparation.ipynb:75-77]()

---

# Page: Level-3 Order Book Backtesting

# Level-3 Order Book Backtesting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Level-3 Backtesting.ipynb](examples/Level-3 Backtesting.ipynb)
- [examples/Queue-Based Market Making in Large Tick Size Assets.ipynb](examples/Queue-Based Market Making in Large Tick Size Assets.ipynb)
- [hftbacktest/src/backtest/proc/l3_local.rs](hftbacktest/src/backtest/proc/l3_local.rs)
- [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs](hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs)
- [hftbacktest/src/backtest/proc/local.rs](hftbacktest/src/backtest/proc/local.rs)
- [hftbacktest/src/backtest/proc/nopartialfillexchange.rs](hftbacktest/src/backtest/proc/nopartialfillexchange.rs)
- [hftbacktest/src/backtest/proc/partialfillexchange.rs](hftbacktest/src/backtest/proc/partialfillexchange.rs)
- [py-hftbacktest/hftbacktest/data/utils/databento.py](py-hftbacktest/hftbacktest/data/utils/databento.py)

</details>



## Purpose and Scope

This document describes Level-3 (L3) Market-By-Order backtesting capabilities in HftBacktest, which provide the highest fidelity order fill simulation by tracking individual orders in the order book. L3 backtesting uses granular order-level data (add, modify, cancel, fill events) rather than aggregated price-level depth updates.

For general backtesting concepts and the Level-2 Market-By-Price model, see [2.1](). For queue position models that work with L2 data, see [2.4](). For exchange processors that handle partial fills with L2 data, see [2.5]().

---

## Overview: L3 vs L2 Backtesting

Level-3 backtesting differs fundamentally from Level-2 backtesting in how market depth and order execution are modeled. While L2 tracks aggregated volume at price ticks, L3 tracks the specific lifecycle of every order on the exchange.

| Aspect | Level-2 (Market-By-Price) | Level-3 (Market-By-Order) |
|--------|---------------------------|---------------------------|
| **Data Granularity** | Aggregated quantity at each price level | Individual orders with unique IDs |
| **Depth Updates** | Price level changes (bid/ask depth) | Order lifecycle events (add/modify/cancel/fill) |
| **Queue Position** | Estimated via probability models | Tracked precisely via FIFO queue |
| **Fill Simulation** | Probabilistic or risk-adverse | Deterministic based on queue position |
| **Exchange Processor** | `PartialFillExchange` or `NoPartialFillExchange` | `L3NoPartialFillExchange` |

### Architecture Comparison

```mermaid
graph TB
    subgraph "Level-2 Architecture (Market-By-Price)"
        L2_DATA["L2 Market Data<br/>EXCH_BID_DEPTH_EVENT<br/>EXCH_ASK_DEPTH_EVENT"]
        L2_DEPTH["L2MarketDepth Trait<br/>HashMapMarketDepth<br/>ROIVectorMarketDepth"]
        L2_QUEUE["QueueModel Trait<br/>RiskAdverse<br/>Probability-based"]
        L2_EXCH["NoPartialFillExchange<br/>PartialFillExchange"]
        
        L2_DATA --> L2_DEPTH
        L2_DEPTH --> L2_QUEUE
        L2_QUEUE --> L2_EXCH
    end
    
    subgraph "Level-3 Architecture (Market-By-Order)"
        L3_DATA["L3 Market Data<br/>EXCH_BID_ADD_ORDER_EVENT<br/>EXCH_MODIFY_ORDER_EVENT<br/>EXCH_FILL_EVENT"]
        L3_DEPTH["L3MarketDepth Trait<br/>HashMapMarketDepth"]
        L3_QUEUE["L3QueueModel Trait<br/>L3FIFOQueueModel"]
        L3_EXCH["L3NoPartialFillExchange"]
        
        L3_DATA --> L3_DEPTH
        L3_DEPTH --> L3_QUEUE
        L3_QUEUE --> L3_EXCH
    end
```

**Sources:**
- [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:58-70]()
- [hftbacktest/src/backtest/proc/nopartialfillexchange.rs:64-85]()
- [hftbacktest/src/backtest/proc/partialfillexchange.rs:78-99]()

---

## L3 Market Depth and Queue Models

### L3MarketDepth Trait
The `L3MarketDepth` trait defines the interface for order-level book management. Unlike L2 models that use `on_bid_qty_chg`, L3 models process specific order IDs.

| Method | Role |
|--------|------|
| `add_buy_order` | Adds a buy order with a specific ID to the book. |
| `add_sell_order` | Adds a sell order with a specific ID to the book. |
| `modify_order` | Updates the price or quantity of an existing order ID. |
| `delete_order` | Removes an order ID from the book. |
| `clear_orders` | Clears all orders (used for snapshots or depth resets). |

**Sources:**
- [hftbacktest/src/backtest/proc/l3_local.rs:230-247]()
- [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:10-10]()

### L3QueueModel and FIFO Simulation
The `L3FIFOQueueModel` is the standard implementation for L3 backtesting. It tracks the exact position of the user's backtest order relative to other market orders at the same price tick.

- **`add_backtest_order`**: Places the user's order at the end of the current FIFO queue for that price [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:208-210]().
- **`on_best_bid_update` / `on_best_ask_update`**: Detects when the market price moves through the user's order price, triggering a fill [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:140-170]().

---

## Exchange Processor: L3NoPartialFillExchange

The `L3NoPartialFillExchange` is the core engine for L3 simulation. It manages the interaction between market events and the user's active orders.

### Execution Logic

The exchange model processes events from the market data feed and determines if any user orders are filled.

```mermaid
graph TD
    EV_IN["Market Event Received"]
    TYPE{"Event Type?"}
    
    TYPE -- "ADD_ORDER" --> UPD_DEPTH["Update L3MarketDepth"]
    UPD_DEPTH --> UPD_Q["Update L3QueueModel Position"]
    
    TYPE -- "FILL_EVENT" --> MKT_FILL["Market Order Executed"]
    MKT_FILL --> CHECK_BT["Check if Backtest Order<br/>is ahead in FIFO queue"]
    CHECK_BT -- "Yes" --> BT_FILL["Execute fill() for Backtest Order"]
    
    TYPE -- "PRICE_MOVE" --> CROSS{"Price crosses<br/>Order Price?"}
    CROSS -- "Yes" --> BT_FILL
```

**Sources:**
- [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:338-408]()
- [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:106-138]()

### Conditions for Full Execution
- **Passive Orders**: A buy order is filled if the best ask price reaches or falls below the order price, or if a sell trade occurs at the order price and the user is at the front of the queue [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:40-50]().
- **Aggressive Orders**: Liquidity-taking orders are executed immediately against the best available price in the `L3MarketDepth` [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:52-57]().

---

## Local Processor: L3Local

`L3Local` provides the strategy-side interface for L3 backtesting. It maintains a local copy of the `L3MarketDepth` so the strategy can inspect individual orders in the book.

### Event Handling in L3Local
`L3Local` implements the `Processor` trait to handle incoming events from the market data feed to update the local state.

| Code Entity | Logic |
|-------------|-------|
| `process()` | Dispatches events like `LOCAL_BID_ADD_ORDER_EVENT` or `LOCAL_MODIFY_ORDER_EVENT` to the local `L3MarketDepth` instance [hftbacktest/src/backtest/proc/l3_local.rs:228-247](). |
| `submit_order()` | Creates a new `Order` object and sends it to the exchange via `order_l2e.request()` [hftbacktest/src/backtest/proc/l3_local.rs:85-118](). |
| `clear_inactive_orders()` | Removes orders with status `Filled`, `Canceled`, or `Expired` from the local tracking map [hftbacktest/src/backtest/proc/l3_local.rs:175-181](). |

**Sources:**
- [hftbacktest/src/backtest/proc/l3_local.rs:35-49]()
- [hftbacktest/src/backtest/proc/l3_local.rs:216-256]()

---

## Data Preparation for L3

L3 backtesting requires Market-By-Order (MBO) data. HftBacktest provides utilities to convert data from providers like DataBento.

### DataBento MBO Conversion
The `databento.convert` utility transforms DBN files into the HftBacktest `event_dtype` format.

- **Action Mapping**: DataBento actions ('A' for Add, 'C' for Cancel, 'M' for Modify, 'F' for Fill) are mapped to internal event constants like `ADD_ORDER_EVENT` and `FILL_EVENT` [py-hftbacktest/hftbacktest/data/utils/databento.py:77-90]().
- **Snapshot Handling**: CME data often includes a Start-of-Day (SOD) snapshot. The converter adjusts exchange timestamps to match local timestamps for these snapshot events to maintain chronological order [py-hftbacktest/hftbacktest/data/utils/databento.py:102-107]().
- **Latency Correction**: The utility applies `correct_local_timestamp` and `correct_event_order` to ensure the simulation receives data in a realistic sequence [py-hftbacktest/hftbacktest/data/utils/databento.py:111-121]().

**Sources:**
- [py-hftbacktest/hftbacktest/data/utils/databento.py:22-48]()
- [examples/Level-3 Backtesting.ipynb:45-49]()

---

## Implementation Example

The following logic demonstrates how an L3 backtest is initialized and run using the Python API, as seen in the Level-3 backtesting example.

```python
from hftbacktest import BacktestAsset, ROIVectorMarketDepthBacktest
from hftbacktest.data.utils import databento

# 1. Convert MBO data
databento.convert('data/glbx-mdp3-20240609.mbo.dbn.zst', 'BTCM4', output_filename='data/BTCM4_l3.npz')

# 2. Configure Asset for L3
asset = (
    BacktestAsset()
        .data(['data/BTCM4_l3.npz'])
        .linear_asset(1.0)
        # L3 simulation requires MBO-compatible models
)
```

**Sources:**
- [examples/Level-3 Backtesting.ipynb:45-49]()
- [examples/Level-3 Backtesting.ipynb:163-172]()

### Key Code Associations

```mermaid
classDiagram
    class L3NoPartialFillExchange {
        +depth: L3MarketDepth
        +queue_model: L3QueueModel
        +state: State
        +ack_new(order, timestamp)
        +process(event)
    }
    class L3Local {
        +orders: HashMap
        +depth: L3MarketDepth
        +submit_order(order_id, side, price, qty)
        +process(event)
    }
    class L3FIFOQueueModel {
        +add_backtest_order(order, depth)
        +on_best_bid_update(prev, new)
    }
    
    L3NoPartialFillExchange --> L3FIFOQueueModel : uses for fill logic
    L3Local --> L3NoPartialFillExchange : sends orders via LocalToExch
```

**Sources:**
- [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:58-70]()
- [hftbacktest/src/backtest/proc/l3_local.rs:35-49]()
- [hftbacktest/src/backtest/proc/l3_nopartialfillexchange.rs:172-172]()

---

# Page: FusedHashMapMarketDepth Deep Dive

# FusedHashMapMarketDepth Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Accelerated Backtesting.ipynb](examples/Accelerated Backtesting.ipynb)
- [examples/Fusing Depth Data.ipynb](examples/Fusing Depth Data.ipynb)
- [examples/Market Making with Alpha - APT.ipynb](examples/Market Making with Alpha - APT.ipynb)
- [examples/Market Making with Alpha - Basis.ipynb](examples/Market Making with Alpha - Basis.ipynb)
- [examples/Market Making with Alpha - Order Book Imbalance.ipynb](examples/Market Making with Alpha - Order Book Imbalance.ipynb)
- [hftbacktest/src/depth/btreemarketdepth.rs](hftbacktest/src/depth/btreemarketdepth.rs)
- [hftbacktest/src/depth/fuse.rs](hftbacktest/src/depth/fuse.rs)
- [hftbacktest/src/depth/hashmapmarketdepth.rs](hftbacktest/src/depth/hashmapmarketdepth.rs)
- [hftbacktest/src/depth/mod.rs](hftbacktest/src/depth/mod.rs)
- [hftbacktest/src/depth/roivectormarketdepth.rs](hftbacktest/src/depth/roivectormarketdepth.rs)
- [py-hftbacktest/hftbacktest/binding.py](py-hftbacktest/hftbacktest/binding.py)
- [py-hftbacktest/src/depth.rs](py-hftbacktest/src/depth.rs)
- [py-hftbacktest/src/fuse.rs](py-hftbacktest/src/fuse.rs)

</details>



## Purpose and Scope

This document provides a comprehensive technical analysis of the `FusedHashMapMarketDepth` implementation, a specialized market depth structure designed for timestamp-aware event fusion. This implementation handles out-of-order market data from multiple sources by tracking timestamps at each price level and rejecting stale updates.

For general market depth concepts and the trait hierarchy, see [Market Depth Models](2.3). For usage in live trading scenarios, see [Live Trading Architecture](4.1). For data fusion techniques in strategy development, see [Data Fusion Techniques](5.7).

---

## Overview and Motivation

`FusedHashMapMarketDepth` solves a critical problem in real-time market data processing: **combining multiple market data streams with different latencies without corrupting the order book state**. Unlike standard market depth implementations that assume chronological event arrival, this implementation tracks timestamps per price level to ensure data freshness.

### Primary Use Cases

1.  **Live Trading**: Merging L1 (BBO) and L2 (depth) streams from exchange WebSockets [examples/Fusing Depth Data.ipynb:10-16]().
2.  **Multi-Stream Fusion**: Combining public and private WebSocket feeds.
3.  **Cross-Stream Validation**: Preventing stale data from overwriting fresh data [hftbacktest/src/depth/fuse.rs:81-93]().
4.  **Historical Replay**: Processing pre-recorded data with timestamp-based filtering.

**Sources:** [hftbacktest/src/depth/fuse.rs:1-73](), [examples/Fusing Depth Data.ipynb:10-16]()

---

## Architecture Comparison

```mermaid
graph TB
    subgraph "Standard Implementations"
        HMD["HashMapMarketDepth<br/>HashMap&lt;i64, f64&gt;<br/>No timestamp tracking"]
        ROIVMD["ROIVectorMarketDepth<br/>Vec&lt;f64&gt; within ROI<br/>No timestamp tracking"]
        BTMD["BTreeMarketDepth<br/>BTreeMap&lt;i64, f64&gt;<br/>No timestamp tracking"]
    end
    
    subgraph "Fused Implementation"
        FHMD["FusedHashMapMarketDepth<br/>HashMap&lt;i64, QtyTimestamp&gt;<br/>Per-level timestamps"]
        QTS["QtyTimestamp { qty: f64, ts: i64 }"]
        BBT["best_bid_timestamp: i64"]
        BAT["best_ask_timestamp: i64"]
    end
    
    subgraph "Key Differences"
        REJECT["Rejects outdated events"]
        CROSS["Generates crossing events"]
        MULTISRC["Handles multiple sources"]
    end
    
    FHMD --> QTS
    FHMD --> BBT
    FHMD --> BAT
    
    FHMD --> REJECT
    FHMD --> CROSS
    FHMD --> MULTISRC
    
    HMD -.no timestamp checks.-> REJECT
    ROIVMD -.no timestamp checks.-> REJECT
    BTMD -.no timestamp checks.-> REJECT
```

**Sources:** [hftbacktest/src/depth/fuse.rs:12-35](), [hftbacktest/src/depth/hashmapmarketdepth.rs:21-32](), [hftbacktest/src/depth/roivectormarketdepth.rs:15-28](), [hftbacktest/src/depth/btreemarketdepth.rs:24-33]()

---

## Data Structure Design

### Core Struct Definition

The `FusedHashMapMarketDepth` struct extends the standard HashMap approach with timestamp tracking at multiple levels:

```mermaid
classDiagram
    class FusedHashMapMarketDepth {
        +tick_size: f64
        +lot_size: f64
        +timestamp: i64
        +ask_depth: HashMap~i64, QtyTimestamp~
        +bid_depth: HashMap~i64, QtyTimestamp~
        +best_bid_tick: i64
        +best_ask_tick: i64
        +best_bid_timestamp: i64
        +best_ask_timestamp: i64
        +low_bid_tick: i64
        +high_ask_tick: i64
    }
    
    class QtyTimestamp {
        +qty: f64
        +ts: i64
    }
    
    FusedHashMapMarketDepth --> QtyTimestamp : stores
```

### Field Semantics

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `tick_size` | `f64` | Price discretization unit [hftbacktest/src/depth/fuse.rs:24]() |
| `lot_size` | `f64` | Quantity discretization unit [hftbacktest/src/depth/fuse.rs:25]() |
| `timestamp` | `i64` | Global depth timestamp [hftbacktest/src/depth/fuse.rs:26]() |
| `bid_depth` | `HashMap<i64, QtyTimestamp>` | Bid quantities and timestamps by price tick [hftbacktest/src/depth/fuse.rs:28]() |
| `ask_depth` | `HashMap<i64, QtyTimestamp>` | Ask quantities and timestamps by price tick [hftbacktest/src/depth/fuse.rs:27]() |
| `best_bid_tick` | `i64` | Current best bid in ticks (`INVALID_MIN` if none) [hftbacktest/src/depth/fuse.rs:29]() |
| `best_ask_tick` | `i64` | Current best ask in ticks (`INVALID_MAX` if none) [hftbacktest/src/depth/fuse.rs:30]() |
| `best_bid_timestamp` | `i64` | Timestamp of last best bid update [hftbacktest/src/depth/fuse.rs:31]() |
| `best_ask_timestamp` | `i64` | Timestamp of last best ask update [hftbacktest/src/depth/fuse.rs:32]() |
| `low_bid_tick` | `i64` | Lowest bid tick seen (optimization for search) [hftbacktest/src/depth/fuse.rs:33]() |
| `high_ask_tick` | `i64` | Highest ask tick seen (optimization for search) [hftbacktest/src/depth/fuse.rs:34]() |

The `QtyTimestamp` struct pairs each price level's quantity with its last update timestamp, enabling per-level staleness detection [hftbacktest/src/depth/fuse.rs:12-15]().

**Sources:** [hftbacktest/src/depth/fuse.rs:12-35]()

---

## Timestamp-Based Event Filtering

### Filtering Logic

`FusedHashMapMarketDepth` implements a two-tier timestamp filtering strategy:

1.  **BBO-Level Filtering**: Rejects events that would update BBO with stale timestamps [hftbacktest/src/depth/fuse.rs:81-93]().
2.  **Price-Level Filtering**: Rejects events at specific price levels with older timestamps [hftbacktest/src/depth/fuse.rs:98-108]().

```mermaid
flowchart TD
    START["Event arrives:<br/>price_tick, qty, exch_ts"]
    
    CHECK_BBO{"Is price_tick<br/>near BBO?"}
    
    CHECK_BBO_TS{"exch_ts &gt;= <br/>best_bid/ask_timestamp?"}
    
    CHECK_LEVEL_TS{"Price level exists?"}
    
    GET_LEVEL_TS["Get existing<br/>QtyTimestamp.ts"]
    
    COMPARE{"exch_ts &gt;= <br/>level ts?"}
    
    UPDATE["Update level:<br/>QtyTimestamp{qty, exch_ts}"]
    
    REJECT["Reject event<br/>Return empty Vec"]
    
    INSERT["Insert new level:<br/>QtyTimestamp{qty, exch_ts}"]
    
    EMIT["Add event to result"]
    
    START --> CHECK_BBO
    CHECK_BBO -->|Yes| CHECK_BBO_TS
    CHECK_BBO -->|No| CHECK_LEVEL_TS
    
    CHECK_BBO_TS -->|No| REJECT
    CHECK_BBO_TS -->|Yes| CHECK_LEVEL_TS
    
    CHECK_LEVEL_TS -->|Yes| GET_LEVEL_TS
    CHECK_LEVEL_TS -->|No| INSERT
    
    GET_LEVEL_TS --> COMPARE
    COMPARE -->|No| REJECT
    COMPARE -->|Yes| UPDATE
    
    UPDATE --> EMIT
    INSERT --> EMIT
```

### BBO Protection Logic

For bid updates [hftbacktest/src/depth/fuse.rs:81-93](), the implementation checks:

```rust
if (price_tick >= self.best_bid_tick && ev.exch_ts < self.best_bid_timestamp)
    || (price_tick >= self.best_ask_tick && ev.exch_ts < self.best_ask_timestamp)
{
    return result; // Reject stale BBO update
}
```

This prevents:
*   Stale bid updates from incorrectly moving the best bid.
*   Bids crossing the ask with outdated timestamps.
*   Similar protection exists for ask updates [hftbacktest/src/depth/fuse.rs:197-209]().

**Sources:** [hftbacktest/src/depth/fuse.rs:75-93](), [hftbacktest/src/depth/fuse.rs:191-209]()

---

## Update Operations

### L2 Depth Update Flow

The `update_bid_depth` and `update_ask_depth` methods handle full order book updates:

```mermaid
sequenceDiagram
    participant Caller
    participant FHMD as FusedHashMapMarketDepth
    participant BidMap as bid_depth HashMap
    participant Result as Vec~Event~
    
    Caller->>FHMD: update_bid_depth(ev)
    FHMD->>FHMD: Check BBO timestamp
    alt Event is stale
        FHMD-->>Caller: Return empty Vec
    else Event is fresh
        FHMD->>BidMap: entry(price_tick)
        alt Entry exists
            BidMap-->>FHMD: Occupied(entry)
            FHMD->>FHMD: Check level timestamp
            alt Level timestamp fresh
                FHMD->>BidMap: Update or remove
                FHMD->>Result: Push event
            else Level timestamp stale
                FHMD-->>Caller: Return empty Vec
            end
        else Entry vacant
            BidMap-->>FHMD: Vacant(entry)
            alt qty > 0
                FHMD->>BidMap: Insert QtyTimestamp
                FHMD->>Result: Push event
            end
        end
        FHMD->>FHMD: Update best_bid_tick
        alt Crossing detected
            FHMD->>FHMD: Remove crossed asks
            FHMD->>Result: Push deletion events
        end
        FHMD-->>Caller: Return result Vec
    end
```

### Implementation Details

**Bid Depth Update** [hftbacktest/src/depth/fuse.rs:75-189]():
1.  Convert price to ticks and quantity to lots.
2.  Check if update would affect BBO with stale timestamp → reject if so [hftbacktest/src/depth/fuse.rs:81-93]().
3.  Check existing price level timestamp → reject if older [hftbacktest/src/depth/fuse.rs:98-108]().
4.  Update or insert `QtyTimestamp` entry [hftbacktest/src/depth/fuse.rs:100-103]().
5.  Handle quantity deletion (qty == 0) → update `best_bid_tick` by scanning [hftbacktest/src/depth/fuse.rs:130-132]().
6.  Handle crossing → remove crossed asks and generate deletion events [hftbacktest/src/depth/fuse.rs:148-179]().
7.  Update tracking variables (`low_bid_tick`) [hftbacktest/src/depth/fuse.rs:186]().
8.  Return events that should be propagated.

**Ask Depth Update** [hftbacktest/src/depth/fuse.rs:191-305](): Symmetric logic for ask side.

**Sources:** [hftbacktest/src/depth/fuse.rs:75-189](), [hftbacktest/src/depth/fuse.rs:191-305]()

---

## L1 BBO Update Operations

The `update_best_bid` and `update_best_ask` methods provide optimized paths for updating only the best bid/ask:

```mermaid
flowchart TD
    START["update_best_bid(ev)"]
    
    CHECK_TS{"exch_ts &gt;= <br/>best_bid_timestamp?"}
    
    CHECK_CROSS{"price_tick &gt;= <br/>best_ask_tick?"}
    
    CHECK_CROSS_TS{"exch_ts &gt;= <br/>best_ask_timestamp?"}
    
    UPDATE_ENTRY["Update bid_depth entry<br/>at price_tick"]
    
    CHECK_SAME{"price_tick == best_bid_tick<br/>AND qty == current qty?"}
    
    UPDATE_TS["Only update<br/>best_bid_timestamp"]
    
    UPDATE_BBO["best_bid_tick = price_tick<br/>best_bid_timestamp = exch_ts"]
    
    HANDLE_CROSS["Find new best_ask_tick<br/>Remove crossed asks"]
    
    HANDLE_BACKOFF["Remove stale bids<br/>between old and new best"]
    
    EMIT["Generate events"]
    
    REJECT["Return empty Vec"]
    
    START --> CHECK_TS
    CHECK_TS -->|No| REJECT
    CHECK_TS -->|Yes| CHECK_CROSS
    
    CHECK_CROSS -->|Yes| CHECK_CROSS_TS
    CHECK_CROSS -->|No| UPDATE_ENTRY
    
    CHECK_CROSS_TS -->|No| REJECT
    CHECK_CROSS_TS -->|Yes| UPDATE_ENTRY
    
    UPDATE_ENTRY --> CHECK_SAME
    CHECK_SAME -->|Yes| UPDATE_TS
    CHECK_SAME -->|No| UPDATE_BBO
    
    UPDATE_TS --> REJECT
    UPDATE_BBO --> HANDLE_CROSS
    HANDLE_CROSS --> HANDLE_BACKOFF
    HANDLE_BACKOFF --> EMIT
```

### BBO Update Optimization

The BBO update methods [hftbacktest/src/depth/fuse.rs:347-561]() provide special handling:

1.  **Early rejection** if the event has a stale timestamp relative to `best_bid_timestamp` [hftbacktest/src/depth/fuse.rs:354-356]().
2.  **No-op optimization** if updating the same price/quantity (only refresh timestamp) [hftbacktest/src/depth/fuse.rs:371-375]().
3.  **Forward movement** (bid up / ask down): Handle crossing [hftbacktest/src/depth/fuse.rs:388-422]().
4.  **Backward movement** (bid down / ask up): Generate deletion events for intermediate levels [hftbacktest/src/depth/fuse.rs:424-448]().

This is particularly useful for exchanges that publish separate BBO streams alongside full depth [examples/Fusing Depth Data.ipynb:12-16]().

**Sources:** [hftbacktest/src/depth/fuse.rs:347-453](), [hftbacktest/src/depth/fuse.rs:455-561](), [examples/Fusing Depth Data.ipynb:12-16]()

---

## Crossing Logic and Event Generation

### Crossing Detection

When a bid update crosses the ask (or vice versa), `FusedHashMapMarketDepth` automatically:

1.  Finds the new valid best ask/bid above/below the crossing level [hftbacktest/src/depth/fuse.rs:150-151]().
2.  Removes all crossed levels from the opposite side's HashMap [hftbacktest/src/depth/fuse.rs:161]().
3.  Generates deletion events for each removed level [hftbacktest/src/depth/fuse.rs:167-176]().

```mermaid
stateDiagram-v2
    [*] --> NormalSpread: Initial State
    
    NormalSpread: Best Bid: 100.0
    NormalSpread: Best Ask: 100.1
    
    NormalSpread --> CrossDetected: Bid update @ 100.2
    
    CrossDetected: price_tick=1002 >= best_ask_tick=1001
    
    CrossDetected --> FindNewAsk: Call depth_above()
    
    FindNewAsk: Scan for next valid ask
    FindNewAsk: above 100.2
    
    FindNewAsk --> RemoveCrossed: Found @ 100.4
    
    RemoveCrossed: Remove asks @ 100.1, 100.2, 100.3
    RemoveCrossed: Generate deletion events
    
    RemoveCrossed --> UpdatedSpread: Publish events
    
    UpdatedSpread: Best Bid: 100.2
    UpdatedSpread: Best Ask: 100.4
    
    UpdatedSpread --> [*]
```

### Event Generation Code Path

The crossing logic [hftbacktest/src/depth/fuse.rs:148-179]() for bid updates:

```rust
if price_tick >= self.best_ask_tick {
    let prev_best_ask_tick = self.best_ask_tick;
    self.best_ask_tick =
        depth_above(&self.ask_depth, self.best_bid_tick, self.high_ask_tick);
    self.best_ask_timestamp = ev.exch_ts;

    let mut up_to_ask_tick = self.best_ask_tick;
    if up_to_ask_tick == INVALID_MAX {
        up_to_ask_tick = self.best_bid_tick + 1;
        self.high_ask_tick = INVALID_MIN;
    }

    for t in prev_best_ask_tick..up_to_ask_tick {
        if self.ask_depth.remove(&t).is_some() {
            result.push(Event {
                ev: SELL_EVENT | DEPTH_EVENT,
                exch_ts: ev.exch_ts,
                local_ts: ev.local_ts,
                px: t as f64 * self.tick_size,
                qty: 0.0,
                order_id: 0,
                ival: 0,
                fval: 0.0,
            });
        }
    }
}
```

This ensures the order book remains consistent and downstream consumers see explicit deletion events for crossed levels.

**Sources:** [hftbacktest/src/depth/fuse.rs:144-187](), [hftbacktest/src/depth/fuse.rs:260-303]()

---

## Clearing Operations

The `clear_depth` method [hftbacktest/src/depth/fuse.rs:307-345]() supports partial and full depth clearing:

### Clearing Modes

| Side | `clear_upto_price` | Behavior |
| :--- | :--- | :--- |
| `Side::Buy` | Finite price | Clear bids from `clear_upto` to `best_bid_tick` [hftbacktest/src/depth/fuse.rs:310-318]() |
| `Side::Sell` | Finite price | Clear asks from `best_ask_tick` to `clear_upto` [hftbacktest/src/depth/fuse.rs:326-334]() |
| `Side::Buy` | Non-finite | Clear all bids [hftbacktest/src/depth/fuse.rs:321-322]() |
| `Side::Sell` | Non-finite | Clear all asks [hftbacktest/src/depth/fuse.rs:337-338]() |
| `Side::None` | Ignored | Clear both sides completely [hftbacktest/src/depth/fuse.rs:341-344]() |

After clearing, the implementation:
*   Scans to find new best bid/ask using `depth_below` or `depth_above` [hftbacktest/src/depth/fuse.rs:317, 333]().
*   Updates timestamp tracking (`best_bid_timestamp`, `best_ask_timestamp`) [hftbacktest/src/depth/fuse.rs:319, 335]().
*   Resets boundary trackers if no depth remains [hftbacktest/src/depth/fuse.rs:318, 334]().

**Sources:** [hftbacktest/src/depth/fuse.rs:307-345]()

---

## Trait Implementations

`FusedHashMapMarketDepth` implements two key traits:

### MarketDepth Trait

```mermaid
classDiagram
    class MarketDepth {
        <<trait>>
        +best_bid() f64
        +best_ask() f64
        +best_bid_tick() i64
        +best_ask_tick() i64
        +best_bid_qty() f64
        +best_ask_qty() f64
        +tick_size() f64
        +lot_size() f64
        +bid_qty_at_tick(i64) f64
        +ask_qty_at_tick(i64) f64
    }
    
    class FusedHashMapMarketDepth {
        +best_bid_tick: i64
        +best_ask_tick: i64
        +bid_depth: HashMap
        +ask_depth: HashMap
    }
    
    MarketDepth <|.. FusedHashMapMarketDepth : implements
```

The implementation [hftbacktest/src/depth/fuse.rs:641-711]() is straightforward:
*   `best_bid()` / `best_ask()`: Convert ticks to price, return `NaN` if invalid [hftbacktest/src/depth/fuse.rs:643-657]().
*   `best_bid_qty()` / `best_ask_qty()`: Look up `QtyTimestamp.qty` from HashMap [hftbacktest/src/depth/fuse.rs:673-681]().
*   `bid_qty_at_tick()` / `ask_qty_at_tick()`: Query arbitrary price levels [hftbacktest/src/depth/fuse.rs:693-709]().

### ApplySnapshot Trait

The `ApplySnapshot` trait [hftbacktest/src/depth/fuse.rs:564-639]() enables initialization from snapshot data:

**`apply_snapshot`**: Rebuilds the order book from a data array [hftbacktest/src/depth/fuse.rs:565-603]().
*   Clears existing depth.
*   Iterates through snapshot events.
*   Inserts `QtyTimestamp` entries with event timestamps.
*   Tracks best bid/ask using max/min price ticks.

**`snapshot`**: Exports current depth as event array [hftbacktest/src/depth/fuse.rs:605-638]().
*   Collects bid/ask depths into sorted vectors.
*   Generates `DEPTH_SNAPSHOT_EVENT` events with stored timestamps.

**Sources:** [hftbacktest/src/depth/fuse.rs:641-711](), [hftbacktest/src/depth/fuse.rs:564-639]()

---

## Search Helper Functions

Two utility functions optimize best bid/ask searches when levels are deleted:

### depth_below Function

```mermaid
flowchart LR
    START["depth_below(depth, start, end)"]
    LOOP["for t in (end..start).rev()"]
    CHECK{"depth.get(t).qty > 0?"}
    RETURN_T["return t"]
    RETURN_INV["return INVALID_MIN"]
    
    START --> LOOP
    LOOP --> CHECK
    CHECK -->|Yes| RETURN_T
    CHECK -->|No, continue| LOOP
    LOOP -->|Loop exhausted| RETURN_INV
```

**Purpose** [hftbacktest/src/depth/fuse.rs:38-45](): Find the next valid bid below `start` down to `end`.
*   Used when the best bid is deleted.
*   Scans downward from previous best to lowest tracked bid.
*   Returns `INVALID_MIN` if no valid level found.

### depth_above Function

**Purpose** [hftbacktest/src/depth/fuse.rs:48-55](): Find the next valid ask above `start` up to `end`.
*   Used when the best ask is deleted.
*   Scans upward from previous best to highest tracked ask.
*   Returns `INVALID_MAX` if no valid level found.

These functions leverage the `low_bid_tick` and `high_ask_tick` bounds to minimize scanning range.

**Sources:** [hftbacktest/src/depth/fuse.rs:37-55]()

---

## Usage Patterns

### Live Trading Connector

In the live trading system, `FusedHashMapMarketDepth` is used by the `FuseMarketDepth` wrapper:

```mermaid
sequenceDiagram
    participant PubWS as Public WebSocket
    participant PrivWS as Private WebSocket
    participant Conn as Connector Process
    participant FHMD as FusedHashMapMarketDepth
    participant Bot as LiveBot
    
    PubWS->>Conn: L2 depth update (t=100)
    Conn->>FHMD: update_bid_depth(ev)
    FHMD->>FHMD: Check timestamp
    FHMD-->>Conn: Vec[Event]
    
    PrivWS->>Conn: BBO update (t=99, stale)
    Conn->>FHMD: update_best_bid(ev)
    FHMD->>FHMD: Check timestamp: 99 < 100
    FHMD-->>Conn: Vec[] (rejected)
    
    PubWS->>Conn: L2 depth update (t=105)
    Conn->>FHMD: update_ask_depth(ev)
    FHMD->>FHMD: Detect crossing
    FHMD->>FHMD: Generate deletions
    FHMD-->>Conn: Vec[update, del1, del2]
    
    Conn->>Bot: Publish fresh events only
```

This prevents race conditions where:
*   Private WebSocket (user stream) has different latency than public.
*   Multiple WebSocket connections receive updates out of order.
*   Reconnection causes old data to arrive after newer data.

**Sources:** [py-hftbacktest/src/fuse.rs:41-86]()

---

## Comparison with Standard Implementations

### Feature Matrix

| Feature | HashMapMarketDepth | ROIVectorMarketDepth | BTreeMarketDepth | FusedHashMapMarketDepth |
| :--- | :--- | :--- | :--- | :--- |
| **Per-level timestamps** | ❌ | ❌ | ❌ | ✅ |
| **Rejects stale updates** | ❌ | ❌ | ❌ | ✅ |
| **BBO timestamp tracking** | ❌ | ❌ | ❌ | ✅ |
| **Generates crossing events** | ❌ | ❌ | ❌ | ✅ |
| **L2MarketDepth trait** | ✅ | ✅ | ✅ | ❌ |
| **L3MarketDepth trait** | ✅ | ✅ | ✅ | ❌ |
| **Memory efficiency** | Medium | High (within ROI) | Medium | Medium |
| **Search complexity** | O(n) scan | O(1) within ROI | O(log n) | O(n) scan |
| **Use case** | General L2/L3 | High-frequency, narrow spread | Sorted access | Multi-stream fusion |

### Why Not L2MarketDepth/L3MarketDepth?

`FusedHashMapMarketDepth` does **not** implement `L2MarketDepth` or `L3MarketDepth` traits. Instead, it provides custom methods:
*   `update_bid_depth` / `update_ask_depth` return `Vec<Event>` (not tuple) [hftbacktest/src/depth/fuse.rs:75, 191]().
*   `update_best_bid` / `update_best_ask` for L1-only updates [hftbacktest/src/depth/fuse.rs:347, 455]().
*   `clear_depth` takes an additional `timestamp` parameter [hftbacktest/src/depth/fuse.rs:307]().

This design divergence reflects its specialized purpose: **event-driven fusion with explicit rejection and generation of events**.

**Sources:** [hftbacktest/src/depth/fuse.rs:75-561](), [hftbacktest/src/depth/mod.rs:64-94]()

---

## Performance Considerations

### Time Complexity

| Operation | Best Case | Worst Case | Notes |
| :--- | :--- | :--- | :--- |
| `update_bid_depth` | O(1) | O(n) | O(n) when crossing occurs, must scan and delete. |
| `update_ask_depth` | O(1) | O(n) | O(n) when crossing occurs. |
| `update_best_bid` | O(1) | O(n) | O(n) when bid moves down (backoff deletion). |
| `update_best_ask` | O(1) | O(n) | O(n) when ask moves up (backoff deletion). |
| `best_bid` | O(1) | O(1) | Direct field access. |
| `depth_below` | O(1) | O(range) | Scans from `start` to `end`. |
| `depth_above` | O(1) | O(range) | Scans from `start` to `end`. |

### Optimization Strategies

1.  **Range Tracking**: `low_bid_tick` and `high_ask_tick` bound search ranges [hftbacktest/src/depth/fuse.rs:33-34]().
2.  **Early Rejection**: Timestamp checks before HashMap operations [hftbacktest/src/depth/fuse.rs:81-93]().
3.  **Preallocated Results**: `Vec::new()` for event generation (grows as needed) [hftbacktest/src/depth/fuse.rs:76]().
4.  **Entry API**: Uses `entry()` pattern to avoid double lookups [hftbacktest/src/depth/fuse.rs:95]().

**Sources:** [hftbacktest/src/depth/fuse.rs:37-55](), [hftbacktest/src/depth/fuse.rs:95-126]()

---

## Integration Points

### Module Exports

```mermaid
graph LR
    MOD["depth/mod.rs"]
    FUSE["depth/fuse.rs"]
    
    MOD -->|"pub use"| FHMD["FusedHashMapMarketDepth"]
    
    FUSE --> FHMD
    
    CONN["connector/"]
    BACKTEST["backtest/"]
    
    CONN -.uses.-> FHMD
    BACKTEST -.uses.-> FHMD
```

The implementation is exported from the `depth` module [hftbacktest/src/depth/mod.rs:4]() and used by:
*   **Connector processes**: Real-time market data fusion via `FuseMarketDepth` [py-hftbacktest/src/fuse.rs:17-20]().
*   **Backtest engine**: Historical data replay with fusion.
*   **Data conversion utilities**: Python-side data preparation.

### Event Type Constants

The implementation uses event type flags from `types`:
*   `DEPTH_EVENT`: Marks depth update events [hftbacktest/src/depth/fuse.rs:9]().
*   `BUY_EVENT` / `SELL_EVENT`: Indicates side [hftbacktest/src/depth/fuse.rs:9]().
*   `DEPTH_SNAPSHOT_EVENT`: Snapshot events [hftbacktest/src/depth/fuse.rs:8]().

**Sources:** [hftbacktest/src/depth/mod.rs:1-18](), [hftbacktest/src/depth/fuse.rs:5-10]()

---

## Summary

`FusedHashMapMarketDepth` provides timestamp-aware order book management for multi-stream scenarios. Its key innovations:

1.  **QtyTimestamp Storage**: Per-level timestamp tracking prevents stale updates.
2.  **BBO Protection**: Separate timestamps for best bid/ask prevent crossing with old data.
3.  **Event Generation**: Explicit deletion events for crossed levels ensure consistency.
4.  **Dual Update Paths**: L2 depth updates and L1 BBO updates for flexibility.

This specialized implementation trades some memory and complexity for correctness in asynchronous multi-source environments, making it essential for production live trading systems.

---

# Page: Debugging Backtest vs Live Discrepancies

# Debugging Backtest vs Live Discrepancies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/conf.py](docs/conf.py)
- [docs/debugging_backtesting_and_live_discrepancies.rst](docs/debugging_backtesting_and_live_discrepancies.rst)
- [docs/order_fill.rst](docs/order_fill.rst)
- [hftbacktest/examples/algo.rs](hftbacktest/examples/algo.rs)
- [hftbacktest/examples/gridtrading_live.rs](hftbacktest/examples/gridtrading_live.rs)
- [hftbacktest/examples/gridtrading_live_bybit.rs](hftbacktest/examples/gridtrading_live_bybit.rs)
- [hftbacktest/examples/live_order_error_handling.rs](hftbacktest/examples/live_order_error_handling.rs)
- [hftbacktest/examples/logging_order_latency.rs](hftbacktest/examples/logging_order_latency.rs)
- [hftbacktest/src/live/bot.rs](hftbacktest/src/live/bot.rs)
- [hftbacktest/src/live/mod.rs](hftbacktest/src/live/mod.rs)
- [hftbacktest/src/types.rs](hftbacktest/src/types.rs)

</details>



## Purpose and Scope

This page provides systematic approaches for identifying and resolving discrepancies between backtesting and live trading results. When a strategy that performs well in backtesting produces different results in live trading, the issue typically stems from differences in latency modeling, queue position estimation, market depth reconstruction, or assumptions about market impact.

This page focuses on the technical differences between the `backtest` and `live` execution paths, diagnostic techniques, and calibration approaches.

---

## Common Sources of Discrepancies

### Overview of Backtest vs Live Architecture

The fundamental difference between backtesting and live trading lies in how market events and order responses are generated. In backtesting, the `Processor` and `Exchange` models simulate the environment, while in live trading, the `LiveBot` communicates with a `Connector` over IPC.

```mermaid
graph TB
    subgraph "Backtesting Path"
        BT_DATA["Reader<br/>NPY/NPZ Files"]
        BT_LOCAL["LocalProcessor<br/>hftbacktest/src/backtest/proc/local.rs"]
        BT_EXCH["PartialFillExchange/NoPartialFillExchange<br/>hftbacktest/src/backtest/proc/*.rs"]
        BT_LATENCY["ConstantLatency/IntpOrderLatency<br/>latency.rs"]
        BT_QUEUE["RiskAdverseQueueModel/ProbQueueModel<br/>queue.rs"]
        BT_ORDERBUS["OrderBus<br/>order.rs"]
        
        BT_DATA -->|"Event.local_ts"| BT_LOCAL
        BT_DATA -->|"Event.exch_ts"| BT_EXCH
        BT_LATENCY --> BT_ORDERBUS
        BT_QUEUE --> BT_EXCH
        BT_ORDERBUS --> BT_EXCH
        BT_ORDERBUS --> BT_LOCAL
    end
    
    subgraph "Live Trading Path"
        LIVE_WS["WebSocket Streams<br/>Public/Private/Trade"]
        LIVE_CONN["Connector Process<br/>connector/src/main.rs"]
        LIVE_OM["OrderManager<br/>ordermanager.rs"]
        LIVE_IPC["IceoryxUnifiedChannel<br/>live/ipc/iceoryx.rs"]
        LIVE_BOT["LiveBot<CH,MD><br/>live/bot.rs"]
        LIVE_INST["Instrument<MD><br/>live/mod.rs"]
        LIVE_EXCH["Exchange REST/WS"]
        
        LIVE_WS --> LIVE_CONN
        LIVE_CONN --> LIVE_OM
        LIVE_OM --> LIVE_IPC
        LIVE_IPC --> LIVE_BOT
        LIVE_BOT --> LIVE_INST
        LIVE_BOT --> LIVE_IPC
        LIVE_IPC --> LIVE_CONN
        LIVE_CONN --> LIVE_EXCH
        LIVE_EXCH --> LIVE_CONN
    end
    
    BT_EXCH -.simulated fills.-> BT_LOCAL
    LIVE_EXCH -.actual fills.-> LIVE_CONN
```

**Diagram: Backtesting uses modeled components; Live trading uses real exchange with measured latencies**

Sources: [hftbacktest/src/backtest/proc/local.rs:1-332](), [hftbacktest/src/live/bot.rs:160-166](), [hftbacktest/src/live/mod.rs:16-27](), [docs/order_fill.rst:8-12]()

---

## Timestamp Discrepancies

### Understanding Event Timestamps

The `Event` struct contains two critical timestamps that behave differently in backtesting and live trading:

| Field | Backtesting | Live Trading |
|-------|-------------|--------------|
| `exch_ts` | From historical data file | From exchange WebSocket message |
| `local_ts` | `exch_ts + latency_model` | Actual system time when received by `Connector` |

In backtesting, `local_ts` is deterministically calculated from `exch_ts` using a `LatencyModel`. In live trading, `local_ts` reflects actual network and processing delays recorded when the event arrives at the connector.

Sources: [hftbacktest/src/types.rs:312-331](), [hftbacktest/src/live/bot.rs:213-214]()

### Measuring and Logging Latency

The `Bot` trait provides latency measurement methods:

| Method | Returns | Description |
|--------|---------|-------------|
| `feed_latency(asset_no)` | `Option<(i64, i64)>` | Last feed's `(exch_ts, local_ts)` |
| `order_latency(asset_no)` | `Option<(i64, i64, i64)>` | Last order's `(request_ts, exch_ts, response_ts)` |

In `LiveBot`, latency tracking is implemented as follows:

- **Feed latency capture**: Recorded in `process_event` when a `LiveEvent::Feed` is received [hftbacktest/src/live/bot.rs:214]().
- **Order latency capture**: Recorded in `process_event` when a `LiveEvent::Order` response is received [hftbacktest/src/live/bot.rs:243-247]().

```rust
// hftbacktest/src/live/bot.rs:243-247
instrument.last_order_latency = Some((
    order.local_timestamp,
    order.exch_timestamp,
    Utc::now().timestamp_nanos_opt().unwrap(),
));
```

**Diagnostic approach:**
1. Log `feed_latency()` and `order_latency()` percentiles (p50, p90) from live trading.
2. Compare to `LatencyModel` parameters used in backtest.
3. Check for network jitter where p99 is significantly higher than p50.

Sources: [hftbacktest/src/live/bot.rs:211-248](), [hftbacktest/src/live/mod.rs:24-25](), [docs/debugging_backtesting_and_live_discrepancies.rst:13-19]()

---

## Order Fill Discrepancies

### Queue Position Simulation vs Reality

Backtesting uses `QueueModel` implementations to estimate when orders get filled. The actual queue position in live trading depends on exchange matching logic.

```mermaid
graph TB
    subgraph "Backtesting: QueueModel"
        BT_EVENT["Market Event<br/>(Trade/Depth)"]
        BT_NEW["QueueModel::new_order"]
        BT_TRADE["QueueModel::trade"]
        BT_DEPTH["QueueModel::depth"]
        BT_CHECK["QueueModel::is_filled"]
        BT_FILL["Exchange::fill"]
        
        BT_EVENT --> BT_NEW
        BT_EVENT --> BT_TRADE
        BT_EVENT --> BT_DEPTH
        BT_TRADE --> BT_CHECK
        BT_DEPTH --> BT_CHECK
        BT_CHECK -->|"exec_qty > 0"| BT_FILL
    end
    
    subgraph "Live Trading: Exchange"
        LIVE_ORDER["submit_order"]
        LIVE_QUEUE["Exchange Internal Queue"]
        LIVE_MATCH["Matching Engine"]
        LIVE_RESP["LiveEvent::Order<br/>Status::Filled"]
        
        LIVE_ORDER --> LIVE_QUEUE
        LIVE_QUEUE --> LIVE_MATCH
        LIVE_MATCH --> LIVE_RESP
    end
```

**Diagram: Queue position estimation in backtesting vs actual exchange matching**

The `QueueModel` trait provides methods to handle trade and depth events to update the simulated position. 

- **RiskAdverseQueueModel**: Only advances position on trades. Assumes cancellations happen behind your order [docs/order_fill.rst:107-114]().
- **ProbQueueModel**: Uses probability functions like `PowerProbQueueFunc` or `LogProbQueueFunc` to advance position on both trades and cancellations [docs/order_fill.rst:122-149]().

**Key Discrepancy Factors:**
- **Cancellation Impact**: If live trading fills faster than backtesting, the `RiskAdverseQueueModel` may be too conservative.
- **Market Impact**: Backtesting assumes your order does not change the market [docs/order_fill.rst:8-11](). If your live orders are large, they may cause other participants to cancel or front-run, changing the fill probability.

Sources: [docs/order_fill.rst:94-162](), [docs/debugging_backtesting_and_live_discrepancies.rst:26-36]()

### Exchange Model Selection

The choice between `NoPartialFillExchange` and `PartialFillExchange` affects how liquidity-taking orders are handled:

- **NoPartialFillExchange**: Liquidity-taking orders are fully executed at the best price regardless of quantity [docs/order_fill.rst:40-44]().
- **PartialFillExchange**: Executed based on actual quantity available in the order book [docs/order_fill.rst:82-87]().

If you observe that live market orders have higher slippage or partial fills compared to backtest, you should switch to `PartialFillExchange` and ensure your data includes sufficient depth.

Sources: [docs/order_fill.rst:13-93]()

---

## Market Depth Reconstruction

### Data Fusion and Filtering

In live trading, the `Connector` process typically fuses multiple streams (e.g., BBO and L2 Depth). This is often implemented using a `FusedHashMapMarketDepth` logic to ensure that stale updates do not overwrite fresher data.

```mermaid
graph LR
    subgraph "Connector Data Flow"
        BBO["BBO Stream"]
        L2["L2 Depth Stream"]
        FUSE["Fused Logic<br/>(Timestamp Check)"]
        IPC["IPC Channel"]
        
        BBO --> FUSE
        L2 --> FUSE
        FUSE -->|"if new.ts > old.ts"| IPC
    end
    
    subgraph "LiveBot"
        BOT_RECV["LiveBot::process_event"]
        BOT_DEPTH["Instrument.depth"]
        
        IPC --> BOT_RECV
        BOT_RECV --> BOT_DEPTH
    end
```

**Diagram: Data fusion ensures timestamp-consistent depth updates**

If backtesting data is pre-processed without this fusion logic, the order book state might differ slightly at the moment of order placement.

Sources: [hftbacktest/src/live/bot.rs:215-222](), [hftbacktest/src/live/mod.rs:21-24]()

---

## Debugging Methodology

### Step 1: Configuration Parity

Ensure that the basic asset parameters match exactly between the `BacktestAsset` and the live `Instrument`.

| Parameter | Backtest Entity | Live Entity |
|-----------|-----------------|-------------|
| Tick Size | `asset.tick_size` | `Instrument.tick_size` |
| Lot Size | `asset.lot_size` | `Instrument.lot_size` |
| Depth | `HashMapMarketDepth` | `Instrument.depth` |

Sources: [hftbacktest/src/live/mod.rs:16-27](), [hftbacktest/src/live/bot.rs:175-190]()

### Step 2: Logging and Recording

Use `LoggingRecorder` in live trading to capture the exact state of the bot during execution. This can be compared side-by-side with backtest `Recorder` output.

```rust
// hftbacktest/examples/logging_order_latency.rs:48
let mut recorder = LoggingRecorder::new();
gridtrading(&mut hbt, &mut recorder, ...);
```

**Comparison Checklist:**
1. **PnL/Equity Curve**: Plot both on one chart [docs/debugging_backtesting_and_live_discrepancies.rst:4-6]().
2. **Position**: Check if the bot is getting "stuck" in positions in live that it exits quickly in backtest (indicates fill probability issues).
3. **Order Latency**: Compare the `local_timestamp` of the request and the `exch_timestamp` of the response [hftbacktest/examples/logging_order_latency.rs:16-25]().

Sources: [hftbacktest/src/live/recorder.rs:1-13](), [hftbacktest/examples/logging_order_latency.rs:16-25](), [docs/debugging_backtesting_and_live_discrepancies.rst:4-9]()

### Step 3: Error Handling Reconciliation

Discrepancies can also arise from how the bot handles exchange errors. Use the `error_handler` in `LiveBotBuilder` to log and react to `ErrorKind::OrderError` or `ErrorKind::ConnectionInterrupted`.

```rust
// hftbacktest/examples/live_order_error_handling.rs:29-57
.error_handler(|error| {
    match error.kind {
        ErrorKind::OrderError => {
            let error_val = error.value();
            error!(?error_val, "OrderError");
        }
        ErrorKind::ConnectionInterrupted => {
            error!("ConnectionInterrupted");
        }
        _ => {}
    }
    Ok(())
})
```

If the live bot encounters frequent `OrderError` (e.g., "Post only order will be killed") that are not simulated in backtest (where GTX orders simply expire), this will lead to significant PnL divergence.

Sources: [hftbacktest/src/live/bot.rs:105-113](), [hftbacktest/src/types.rs:119-124](), [hftbacktest/examples/live_order_error_handling.rs:29-57]()

---

## Summary Checklist

| Category | Item | Action |
|----------|------|--------|
| **Latency** | Feed Latency | Log `feed_latency()` and adjust `LatencyModel`. |
| **Latency** | Order Latency | Use `order_recv_hook` to log response times. |
| **Fills** | Queue Position | Adjust `ProbQueueModel` power parameter. |
| **Fills** | Partial Fills | Switch to `PartialFillExchange` if trading large sizes. |
| **Data** | Fusion | Ensure live `Connector` fusion matches backtest data prep. |
| **Logic** | Error Handling | Ensure `LiveBot` handles rejected orders correctly. |

Sources: [docs/debugging_backtesting_and_live_discrepancies.rst:1-36](), [hftbacktest/src/live/bot.rs:115-123]()

---

# Page: Glossary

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