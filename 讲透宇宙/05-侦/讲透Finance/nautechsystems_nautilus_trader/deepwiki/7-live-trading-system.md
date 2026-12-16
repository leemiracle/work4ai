<!-- source: DeepWiki mcp.deepwiki.com · repo nautechsystems/nautilus_trader · page 7 Live Trading System · fetched 2026-11-12 -->

# Live Trading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/adapters/binance/tests/integration/futures/exec_client.rs](crates/adapters/binance/tests/integration/futures/exec_client.rs)
- [crates/live/src/execution/config.rs](crates/live/src/execution/config.rs)
- [crates/live/src/execution/manager.rs](crates/live/src/execution/manager.rs)
- [crates/live/src/execution/mod.rs](crates/live/src/execution/mod.rs)
- [crates/live/src/execution/recency.rs](crates/live/src/execution/recency.rs)
- [crates/live/src/execution/reconciliation.rs](crates/live/src/execution/reconciliation.rs)
- [crates/live/src/execution/reports.rs](crates/live/src/execution/reports.rs)
- [crates/live/src/node/mod.rs](crates/live/src/node/mod.rs)
- [crates/live/src/node/reconciliation.rs](crates/live/src/node/reconciliation.rs)
- [crates/live/tests/integration/manager.rs](crates/live/tests/integration/manager.rs)
- [crates/live/tests/integration/node.rs](crates/live/tests/integration/node.rs)

</details>



This page describes the architecture and components used for live trading deployments in NautilusTrader. It covers how the `TradingNode` (Python) and `LiveNode` (Rust) orchestrate live trading operations, manage state persistence, and coordinate with venue adapters and execution engines.

For the backtesting system architecture, see [Backtesting System](#6). For individual venue integrations, see [Venue Adapters](#8). For the underlying core kernel shared between live and backtest environments, see [NautilusKernel and System Orchestration](#2.2).

For details on specific sub-topics, refer to the child pages:
- [TradingNode Architecture](#7.1)
- [Live Engine Configuration](#7.2)
- [State Persistence and Recovery](#7.3)
- [Client Factory Pattern](#7.4)

---

## Architecture Overview

The live trading system is structured around dual orchestrators reflecting NautilusTrader’s hybrid Python/Rust design:

- **`TradingNode` (Python/Cython)**: Manages the legacy Python-facing live environment, owning the `asyncio` event loop and coordinating lifecycle transitions [crates/live/src/node/mod.rs:16-34]().
- **`LiveNode` (Rust)**: A high-performance Rust-native live trading node built on a single-threaded `tokio` event loop [crates/live/src/node/mod.rs:16-24](). It owns system lifecycle, reconciliation scheduling, report futures, and signal handling (`SIGTERM`) [crates/live/src/node/mod.rs:18-24]().
- **`NautilusKernel`**: The core dependency injection container orchestrating data, execution, risk engines, and infrastructure [crates/live/src/node/mod.rs:87-118]().

### Live Trading Component Mapping (Natural Language to Code Entity)

```mermaid
graph TB
  subgraph OrchestrationLayer
    LN["LiveNode (Rust)"]
    NK["NautilusKernel"]
    Builder["LiveNodeBuilder"]
  end

  subgraph EngineLayer
    DE["LiveDataEngine"]
    EE["LiveExecutionEngine"]
    RE["LiveRiskEngine"]
    PF["Portfolio"]
  end

  subgraph Infrastructure
    Cache["Cache"]
    Bus["MessagingSwitchboard"]
    Clock["Clock"]
  end

  Builder -->|"builds and assembles"| LN
  LN -->|"drives and owns"| NK
  
  NK --> DE
  NK --> EE
  NK --> RE
  NK --> PF

  DE -->|"publishes/subscribes"| Bus
  EE -->|"publishes/subscribes"| Bus
  
  PF -->|"reads"| Cache
  EE -->|"writes"| Cache
```

**Diagram:** Mapping of live trading system orchestration and core components to code entities.

Sources: [crates/live/src/node/mod.rs:16-118]()

---

## TradingNode and LiveNode Lifecycle

The live trading node lifecycle ensures safe startup sequencing, event loop multiplexing, continuous maintenance, and orderly shutdown [crates/live/src/node/mod.rs:35-83]().

### Startup Sequencing

Client connection occurs in two distinct phases to guarantee that instrument metadata is loaded into the cache before execution clients or strategies read them [crates/live/src/node/mod.rs:35-49]().

1. **Data Clients Connection**: Connect data clients so that instruments arrive as buffered `DataEvent`s [crates/live/src/node/mod.rs:40-40]().
2. **Data Flush**: Flush pending data events and commands into the cache via `flush_pending_data` [crates/live/src/node/mod.rs:41-43]().
3. **Execution Clients Connection**: Connect execution clients (`load_instruments_from_cache` now finds fully populated instruments) [crates/live/src/node/mod.rs:44-45]().
4. **Reconciliation**: Drain remaining events and execute startup reconciliation [crates/live/src/node/mod.rs:46-46]().

For deeper details on node lifecycle, build/run/stop sequencing, engine queue monitoring, and graceful shutdown, see [TradingNode Architecture](#7.1).

Sources: [crates/live/src/node/mod.rs:16-83]()

---

## Live Engine Configuration

Live engines and execution managers are configured via strongly typed structs that expose tuning parameters, thresholds, and limits [crates/live/src/execution/config.rs:31-77]().

- **`ExecutionManagerConfig`**: Governs lookback periods (`lookback_mins`), reconciliation thresholds (`open_check_threshold_ns`), retry limits (`inflight_max_retries`, `open_check_missing_retries`), and purge buffers (`purge_closed_orders_buffer_mins`) [crates/live/src/execution/config.rs:32-77]().
- **Validation**: All configuration objects implement thorough validation logic (`validate()`) that aggregates field-level configuration errors [crates/live/src/execution/config.rs:109-150]().

For detailed configuration schemas, engine parameters, and signal handling rules, see [Live Engine Configuration](#7.2).

Sources: [crates/live/src/execution/config.rs:31-150]()

---

## State Persistence and Recovery

Live trading systems require robust state persistence and automated reconciliation to recover gracefully from network disconnects or process restarts [crates/live/src/execution/manager.rs:16-27]().

- **`ExecutionManager`**: Tracks activity windows, retry states, fill identities, and cache-dependent discrepancy decisions [crates/live/src/execution/manager.rs:18-26](). It coordinates startup reconciliation, continuous inflight order checks, external order discovery, and fill report validation [crates/live/src/execution/manager.rs:125-142]().
- **Persistence Backends**: Backing stores like Redis or PostgreSQL can be attached to persist orders, positions, accounts, and instruments across node runs.

For complete coverage of backing databases, crash recovery workflows, and PostgreSQL schemas, see [State Persistence and Recovery](#7.3).

Sources: [crates/live/src/execution/manager.rs:16-142]()

---

## Client Factory Pattern

To support dynamic multi-venue routing and client initialization, the live system utilizes factory abstractions [crates/live/src/node/mod.rs:137-150]().

- **Client Registration**: Factories register data and execution clients during node assembly [crates/live/src/node/mod.rs:40-46]().
- **Routing Configuration**: Maps instruments and accounts to specific venue client implementations [crates/live/src/execution/manager.rs:94-101]().

For detailed information on client factories, dynamic creation, and node builders, see [Client Factory Pattern](#7.4).

Sources: [crates/live/src/node/mod.rs:137-150](), [crates/live/src/execution/manager.rs:94-101]()

---

## References to Child Pages

- [TradingNode Architecture](#7.1) — Node lifecycle, build/run/stop, engine queue monitoring, graceful shutdown/SIGTERM, Rust LiveNode builder, `run_async`/`LiveNodeHandle`/`NodeState`.
- [Live Engine Configuration](#7.2) — `TradingNodeConfig`, engine configs, reconciliation settings, retry logic, queue management, signal handling.
- [State Persistence and Recovery](#7.3) — Redis/PostgreSQL persistence, state recovery, MessageBus external streaming, crash recovery, PostgreSQL schema.
- [Client Factory Pattern](#7.4) — `LiveDataClientFactory`/`LiveExecClientFactory`, client registration, routing config, dynamic creation, node builder.

---

Sources:
- [crates/live/src/node/mod.rs:16-161]()
- [crates/live/src/execution/manager.rs:16-155]()
- [crates/live/src/execution/config.rs:31-150]()

---

