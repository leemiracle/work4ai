<!-- source: DeepWiki mcp.deepwiki.com · repo nautechsystems/nautilus_trader · page 2 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [crates/analysis/Cargo.toml](crates/analysis/Cargo.toml)
- [crates/backtest/Cargo.toml](crates/backtest/Cargo.toml)
- [crates/common/Cargo.toml](crates/common/Cargo.toml)
- [crates/data/Cargo.toml](crates/data/Cargo.toml)
- [crates/execution/Cargo.toml](crates/execution/Cargo.toml)
- [crates/live/Cargo.toml](crates/live/Cargo.toml)
- [crates/live/src/lib.rs](crates/live/src/lib.rs)
- [crates/model/Cargo.toml](crates/model/Cargo.toml)
- [crates/portfolio/Cargo.toml](crates/portfolio/Cargo.toml)
- [crates/risk/Cargo.toml](crates/risk/Cargo.toml)
- [crates/system/Cargo.toml](crates/system/Cargo.toml)
- [crates/system/src/builder.rs](crates/system/src/builder.rs)
- [crates/system/src/config.rs](crates/system/src/config.rs)
- [crates/system/src/kernel.rs](crates/system/src/kernel.rs)
- [crates/system/src/lib.rs](crates/system/src/lib.rs)
- [crates/trading/Cargo.toml](crates/trading/Cargo.toml)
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

</details>



## Purpose and Scope

This document describes the fundamental architecture of NautilusTrader, covering the core components that form the foundation of the system. This includes the `NautilusKernel` orchestrator, the event-driven messaging infrastructure, state management, clock abstractions, and the component lifecycle model. The architecture is common to all runtime environments: backtesting, sandbox, and live trading [crates/system/src/kernel.rs:18-35]().

NautilusTrader uses a **hybrid multi-layer design** where performance-critical components execute in Rust and are exposed to Python through FFI layers (Cython and PyO3) [docs/developer_guide/rust.md:5-8](). Python serves as the control plane for strategy logic, configuration, and orchestration [README.md:34-38]().

This page provides a high-level overview and links to detailed child pages for each subsystem. For specifics on the hybrid architecture including the PyO3 bridge and Cython fallback, see [Hybrid Python/Rust Architecture](#2.1).

---

## System Overview

### Architecture Stack and Layers

NautilusTrader is composed of several layers, integrating Rust core crates, Python control surfaces, and external infrastructure. The key layers are:

```mermaid
graph TB
    subgraph "User_Layer" ["User Layer (Python)"]
        UserStrategy["Strategy\n`nautilus_trader.trading.strategy.Strategy`"]
        UserActor["Actor\n`nautilus_trader.common.actor.Actor`"]
    end

    subgraph "Control_Plane" ["Control Plane (Python)"]
        TradingNode["TradingNode\n`nautilus_trader.live.node`"]
        Kernel["NautilusKernel\n`nautilus_trader.system.kernel.NautilusKernel`"]
        Trader["Trader\n`nautilus_trader.trading.trader.Trader`"]
    end

    subgraph "Engine_Layer" ["Core Engines (Rust, PyO3)"]
        DataEngine["DataEngine\n`nautilus_trader.data.engine.DataEngine`"]
        ExecEngine["ExecutionEngine\n`nautilus_trader.execution.engine.ExecutionEngine`"]
        RiskEngine["RiskEngine\n`nautilus_trader.risk.engine.RiskEngine`"]
        OrderEmulator["OrderEmulator\n`nautilus_trader.execution.emulator.OrderEmulator`"]
    end

    subgraph "FFI_Bridge" ["FFI Binding Layer"]
        PyO3["`nautilus_pyo3` PyO3 bindings"]
    end

    subgraph "Rust_Core" ["Rust Core Crates"]
        NautilusModel["`nautilus-model`\nCore data types like Price, Quantity, Instrument"]
        NautilusCommon["`nautilus-common`\nClock, MessageBus, utilities"]
        NautilusPersistence["`nautilus-persistence`\nCache and Event Store"]
    end

    subgraph "Infrastructure" ["External Systems"]
        Redis[("Redis")]
        Postgres[("PostgreSQL")]
    end

    UserStrategy --> Trader
    UserActor --> Trader

    TradingNode --> Kernel
    Kernel --> DataEngine
    Kernel --> ExecEngine
    Kernel --> RiskEngine

    DataEngine --> PyO3
    ExecEngine --> PyO3

    NautilusPersistence --> Redis
    NautilusPersistence --> Postgres
```

This layered architecture supports performant, thread-safe Rust operations behind Python control interfaces, with message-driven interaction and optional external persistence.

**Sources**: [crates/system/src/kernel.rs:18-35](), [README.md:34-38]()

---

### Supported Environment Contexts

NautilusTrader operates in three primary environment contexts with corresponding clock and execution modes:

| Environment   | Description                            | Clock Type  | Execution Mode         |
|---------------|------------------------------------|-------------|-----------------------|
| `BACKTEST`    | Deterministic simulation on historical data | `TestClock` | `BacktestEngine`       |
| `SANDBOX`     | Real-time with virtual execution    | `LiveClock` | `OrderEmulator`        |
| `LIVE`        | Real capital deployment             | `LiveClock` | `ExecutionClient`      |

The `Clock` abstraction enables flexible switching between real-time and test-time without changes in component code.

**Sources**: [crates/system/src/kernel.rs:58-61]()

---

## NautilusKernel: The Core Orchestrator

The `NautilusKernel` is the system’s central orchestrator, implemented in Rust [crates/system/src/kernel.rs:98-142](). It manages core components such as:

- Shared in-memory `Cache` [crates/system/src/kernel.rs:111]()
- `Clock` instance (Live or Test) [crates/system/src/kernel.rs:114]()
- `Portfolio` manager [crates/system/src/kernel.rs:117]()
- Core Engines for Data, Risk, Execution, and Order Emulation [crates/system/src/kernel.rs:119-125]()
- `Trader` component managing strategy lifecycles [crates/system/src/kernel.rs:127]()

It provides lifecycle management, orchestrates component startup and shutdown, and connects components through an in-process `MessageBus` [crates/system/src/kernel.rs:18-35]().

The kernel also optionally supports persistence via event sourcing (`KernelEventStore`) and cache state saving [crates/system/src/kernel.rs:136-137]().

For a detailed discussion of the orchestration and lifecycle, see [NautilusKernel and System Orchestration](#2.2).

**Sources**: [crates/system/src/kernel.rs:18-35](), [crates/system/src/kernel.rs:98-142]()

---

## Core Engines

### DataEngine

Manages market data ingestion, fan-in from venue clients, subscription routing, bar aggregation, and order book state maintenance [docs/concepts/architecture.md:99-109]().

Refer to [DataEngine Architecture](#3.1) for details.

### ExecutionEngine

Responsible for order lifecycle management, routing order commands to execution clients, and updating the portfolio state with fills [docs/concepts/architecture.md:112-118]().

See [ExecutionEngine Architecture](#5.1) for more.

### RiskEngine

Conducts pre-trade risk checks across orders, including limits, balance verification, and rate limiting prior to venue submission [docs/concepts/architecture.md:126-131]().

See [RiskEngine and Pre-trade Checks](#5.2).

### OrderEmulator

Handles virtual order execution in sandbox mode, supporting local stop, trailing stops, and complex order logic internally [crates/system/src/kernel.rs:125]().

Refer [OrderEmulator and Complex Orders](#5.3).

**Sources**: [docs/concepts/architecture.md:99-131](), [crates/system/src/kernel.rs:125]()

---

## MessageBus and Communication Patterns

The `MessageBus` implements a flexible event-driven communication layer facilitating pub/sub, point-to-point, and request/response messaging patterns [docs/concepts/architecture.md:81-86]().

It supports topic-based routing and pattern matching, with external streaming capability enabled via Redis [docs/concepts/architecture.md:87-90]().

Details in [MessageBus and Communication Patterns](#2.3).

**Sources**: [docs/concepts/architecture.md:81-90]()

---

## Cache and Event Sourcing

### Cache

Central in-memory store for trading state such as orders, positions, instruments, and accounts. Backed optionally by Redis or PostgreSQL for persistence and recovery [docs/concepts/architecture.md:93-97]().

### Event Store

The durable source of truth for all state-affecting events. It allows replay and recovery of system state, ensuring deterministic results [docs/concepts/index.md:51-55]().

For details see [Cache and State Management](#2.4) and [Event Sourcing and Event Store](#2.11).

**Sources**: [docs/concepts/architecture.md:93-97](), [docs/concepts/index.md:51-55]()

---

## Clock System and Time Management

The kernel leverages a nanosecond-precision `Clock` abstraction supporting both `LiveClock` (for real-time) and `TestClock` (for deterministic and controlled time advancements) [crates/system/src/kernel.rs:114]().

This abstraction allows components to be agnostic of clock implementation while supporting realistic simulations.

See [Clock System and Time Management](#2.5) for detailed information.

**Sources**: [crates/system/src/kernel.rs:114]()

---

## Component Lifecycle and State Machine

All major components implement a finite state machine (FSM) to manage lifecycle transitions, allowing controlled initialization, running, stopping, fault handling, and disposal:

```mermaid
stateDiagram-v2
    [*] --> PRE_INITIALIZED
    PRE_INITIALIZED --> READY : INITIALIZE
    READY --> STARTING : START
    STARTING --> RUNNING : START_COMPLETED
    RUNNING --> STOPPING : STOP
    STOPPING --> STOPPED : STOP_COMPLETED
    STOPPED --> RESUMING : RESUME
    RESUMING --> RUNNING : RESUME_COMPLETED
    RUNNING --> DISPOSING : DISPOSE
    DISPOSING --> DISPOSED : DISPOSE_COMPLETED
    RUNNING --> FAULTING : FAULT
    FAULTING --> FAULTED : FAULT_COMPLETED
```

This is enforced in Rust and exposed to Python components, ensuring consistent lifecycle management across engines, actors, and strategies.

See [Component Lifecycle and State Machine](#2.9).

**Sources**: [docs/concepts/live.md:38-50]()

---

## Fixed-Point Precision System

To ensure accurate financial calculations and avoid floating-point errors, NautilusTrader uses a fixed-point decimal system for representing prices, quantities, and money.

It supports two precision modes:

- 64-bit mode for typical use cases
- 128-bit mode (high-precision) for asset classes like DeFi that require extreme numeric precision [crates/common/Cargo.toml:44-48]()

Types such as `Price`, `Quantity`, and `Money` are immutable and support arithmetic operations consistent with trading semantics [docs/concepts/index.md:37-40]().

See [Fixed-Point Precision System](#2.7).

**Sources**: [crates/common/Cargo.toml:44-48](), [docs/concepts/index.md:37-40]()

---

## Further Reading

To explore details of these core architecture components and their interaction, please consult the dedicated child pages:

- [Hybrid Python/Rust Architecture](#2.1)
- [NautilusKernel and System Orchestration](#2.2)
- [MessageBus and Communication Patterns](#2.3)
- [Cache and State Management](#2.4)
- [Clock System and Time Management](#2.5)
- [Data Models and FFI Layer](#2.6)
- [Fixed-Point Precision System](#2.7)
- [Logging System](#2.8)
- [Component Lifecycle and State Machine](#2.9)
- [Plugin System](#2.10)
- [Event Sourcing and Event Store](#2.11)
- [Configuration System](#2.12)
- [Networking Layer](#2.13)

---

**Sources:**

- [crates/system/src/kernel.rs:18-35]()
- [crates/system/src/kernel.rs:58-61]()
- [crates/system/src/kernel.rs:98-142]()
- [crates/common/Cargo.toml:44-48]()
- [docs/concepts/architecture.md:81-90]()
- [docs/concepts/architecture.md:93-97]()
- [docs/concepts/architecture.md:99-131]()
- [docs/concepts/index.md:37-40]()
- [docs/concepts/index.md:51-55]()
- [docs/developer_guide/rust.md:5-8]()
- [docs/concepts/live.md:38-50]()
- [README.md:34-38]()

---

