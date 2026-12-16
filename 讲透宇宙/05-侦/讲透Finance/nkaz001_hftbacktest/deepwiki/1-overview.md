<!-- source: DeepWiki mcp.deepwiki.com · repo nkaz001/hftbacktest · page 1 Overview · fetched 2026-11-12 -->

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

