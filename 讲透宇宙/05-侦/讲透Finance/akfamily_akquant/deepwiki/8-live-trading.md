<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akquant · page 8 Live Trading · fetched 2026-11-12 -->

# Live Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/zh/textbook/01_foundations.md](docs/zh/textbook/01_foundations.md)
- [docs/zh/textbook/04_backtest_engine.md](docs/zh/textbook/04_backtest_engine.md)
- [docs/zh/textbook/05_strategy.md](docs/zh/textbook/05_strategy.md)
- [docs/zh/textbook/06_stock_a.md](docs/zh/textbook/06_stock_a.md)
- [docs/zh/textbook/07_futures.md](docs/zh/textbook/07_futures.md)
- [docs/zh/textbook/08_options.md](docs/zh/textbook/08_options.md)
- [docs/zh/textbook/09_funds.md](docs/zh/textbook/09_funds.md)
- [docs/zh/textbook/10_analysis.md](docs/zh/textbook/10_analysis.md)
- [docs/zh/textbook/11_optimization.md](docs/zh/textbook/11_optimization.md)
- [docs/zh/textbook/12_ml.md](docs/zh/textbook/12_ml.md)
- [docs/zh/textbook/13_visualization.md](docs/zh/textbook/13_visualization.md)
- [docs/zh/textbook/15_live_trading.md](docs/zh/textbook/15_live_trading.md)
- [docs/zh/textbook/index.md](docs/zh/textbook/index.md)
- [python/akquant/live/_facade.py](python/akquant/live/_facade.py)
- [python/akquant/live/_runner.py](python/akquant/live/_runner.py)

</details>



## Purpose and Scope

This page provides an architectural overview of the live and paper trading subsystem in AKQuant. The live trading subsystem bridges high-level strategy logic with real-time market feeds and broker execution gateways (such as CTP, MiniQMT, PTrade, or the offline replay broker). 

As a parent page, this document outlines the high-level responsibilities of the live subsystem—including entry facades, gateway bundling, event bridging, order submission, and historical warm-up—while delegating deep technical specifics to dedicated child sections.

---

## 8.1. run_live and LiveRunner

The live trading execution is fronted by the top-level facade function `run_live` [python/akquant/live/_facade.py:33-110](), which mirrors the ergonomics of `run_backtest`. Underneath, `LiveRunner` orchestrates the engine lifecycle, initializing the core trading loop, managing multi-slot strategy routing, session tags, shutdown handling, and execution modes (`paper` versus `broker_live`) [python/akquant/live/_runner.py:98-104]().

For detailed documentation on the `run_live` facade, lifecycle states, trading modes, multi-slot strategy routing, session tags, `day_close_delay`, and shutdown procedures, see [run_live and LiveRunner](#8.1).

```mermaid
graph TD
    subgraph "Facade Layer"
        RunLive["run_live(...)"]
    end

    subgraph "Runtime Orchestration"
        Runner["LiveRunner"]
        Engine["Engine (Rust Core)"]
    end

    subgraph "Execution & State"
        Slots["strategies_by_slot"]
        Shutdown["Shutdown Handler"]
    end

    RunLive -->|Initializes| Runner
    Runner -->|Configures| Engine
    Runner -->|Manages| Slots
    Runner -->|Monitors| Shutdown
```
Sources: [python/akquant/live/_facade.py:33-35](), [python/akquant/live/_runner.py:98-104]()

---

## 8.2. Gateway Architecture

AKQuant abstracts broker connectivity through a decoupled protocol design. `MarketGateway` handles real-time data streaming and symbol subscriptions, while `TraderGateway` manages order routing and account synchronization [python/akquant/gateway/protocols.py:8-25](). These components are bundled via `create_gateway_bundle` using a broker registry that supports built-in adapters (CTP, MiniQMT, PTrade) as well as custom user-registered plugins and the offline replay gateway [python/akquant/gateway/factory.py:8-27]().

For detailed specifications on `MarketGateway`, `TraderGateway`, `create_gateway_bundle`, broker registries, and the replay gateway, see [Gateway Architecture](#8.2).

```mermaid
graph TD
    subgraph "Gateway Factory"
        Factory["create_gateway_bundle"]
        Registry["Broker Registry"]
    end

    subgraph "Protocol Protocols"
        MG["MarketGateway"]
        TG["TraderGateway"]
    end

    subgraph "Concrete Adapters"
        CTP["CTPMarketAdapter / CTPTraderAdapter"]
        Replay["Replay Gateway"]
        Custom["Custom Broker Plugin"]
    end

    Factory --> Registry
    Registry -->|Resolves| CTP
    Registry -->|Resolves| Replay
    Registry -->|Resolves| Custom
    CTP -.-> MG
    CTP -.-> TG
    Replay -.-> MG
```
Sources: [python/akquant/gateway/protocols.py:8-25](), [python/akquant/gateway/factory.py:8-27]()

---

## 8.3. Broker Runtime and Event Bridge

The `BrokerRuntime` and `BrokerEventBridge` coordinate asynchronous communication between external broker gateways and the internal event loop. They handle event translation via specialized mappers (`map_order_snapshot`, `map_trade`), deduplicate incoming messages, invalidate stale state caches, maintain recovery cadences, and aggregate broker trade statistics [python/akquant/live/_runner.py:28-29]().

For detailed documentation on `BrokerRuntime`, `BrokerEventBridge`, event adapters, deduplication logic, state cache invalidation, and recovery intervals, see [Broker Runtime and Event Bridge](#8.3).

Sources: [python/akquant/live/_runner.py:28-29](), [python/akquant/gateway/broker_event_adapter.py:8-10]()

---

## 8.4. Order Submission and Local Stops

Order dispatch is managed by `BrokerOrderSubmitter`, which translates strategy intent into structured `OrderReceipt` objects for broker execution. For risk controls and client-side bracket orders, the subsystem employs `LocalStopBook`, handling stop ID remapping and cancel failure recovery paths when broker connections drop or reject requests [python/akquant/gateway/order_submitter.py:32-37]().

For detailed coverage of `BrokerOrderSubmitter`, `OrderReceipt`, execution paths, `LocalStopBook`, stop ID remapping, and cancel error semantics, see [Order Submission and Local Stops](#8.4).

Sources: [python/akquant/gateway/order_submitter.py:32-37]()

---

## 8.5. History Preload and Adding a Broker

To prevent cold-start indicator distortion during live sessions, AKQuant supports historical warm-up via `preload_history` and `preload_bars`. Furthermore, the framework provides an extensibility path for integrating proprietary trading desks via a clear capability matrix and registration guidelines.

For a comprehensive explanation of session warm-up methods and the step-by-step guide to registering a custom broker adapter, see [History Preload and Adding a Broker](#8.5).

Sources: [python/akquant/live/_runner.py:76-83](), [python/akquant/gateway/models.py:29]()

---

