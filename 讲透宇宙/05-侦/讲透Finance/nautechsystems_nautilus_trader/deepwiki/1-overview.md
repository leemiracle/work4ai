<!-- source: DeepWiki mcp.deepwiki.com · repo nautechsystems/nautilus_trader · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/audit.toml](.cargo/audit.toml)
- [.cargo/deny-fuzz.toml](.cargo/deny-fuzz.toml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.supply-chain/audits.toml](.supply-chain/audits.toml)
- [.supply-chain/config.toml](.supply-chain/config.toml)
- [.supply-chain/crate-dates.json](.supply-chain/crate-dates.json)
- [.supply-chain/imports.lock](.supply-chain/imports.lock)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [RELEASES.md](RELEASES.md)
- [SECURITY.md](SECURITY.md)
- [crates/adapters/lighter/fuzz/pornin/Cargo.lock](crates/adapters/lighter/fuzz/pornin/Cargo.lock)
- [crates/common/src/macros.rs](crates/common/src/macros.rs)
- [crates/core/build.rs](crates/core/build.rs)
- [crates/system/src/controller.rs](crates/system/src/controller.rs)
- [crates/system/src/messages/controller.rs](crates/system/src/messages/controller.rs)
- [crates/system/src/messages/mod.rs](crates/system/src/messages/mod.rs)
- [crates/trading/src/macros.rs](crates/trading/src/macros.rs)
- [deny.toml](deny.toml)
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
- [docs/concepts/rust.md](docs/concepts/rust.md)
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
- [docs/how_to/run_rust_backtest.md](docs/how_to/run_rust_backtest.md)
- [docs/how_to/run_rust_live_trading.md](docs/how_to/run_rust_live_trading.md)
- [docs/how_to/write_rust_actor.md](docs/how_to/write_rust_actor.md)
- [docs/how_to/write_rust_strategy.md](docs/how_to/write_rust_strategy.md)
- [docs/integrations/index.md](docs/integrations/index.md)
- [osv-scanner.toml](osv-scanner.toml)
- [python/pyproject.toml](python/pyproject.toml)
- [python/uv.lock](python/uv.lock)
- [version.json](version.json)

</details>





NautilusTrader is an open-source, high-performance, production-grade algorithmic trading platform built on a hybrid Rust/Python architecture. It provides quantitative traders with the ability to backtest portfolios of automated trading strategies on historical data with a deterministic event-driven engine and deploy those same strategies live with no code changes. [README.md:28-44]()

For detailed information about specific subsystems, see the following child pages:
- **[Getting Started](#1.1)** — Guide for installation using `pip` or `uv`, precision mode selection, and running initial examples. Covers the v1 to v2 transition and the use of release-candidate (`--pre`) wheels. [docs/getting_started/installation.md:51-61]()
- **[Key Features and Components](#1.2)** — Overview of the event-driven architecture, multi-venue support, and the implementation paths (v1 Cython, v2 Rust, v2 PyO3).

### The v1 to v2 Transition
The platform has undergone a major architectural transition. **NautilusTrader v1.231.0** is the final release supporting the legacy Cython core. The **v2 Rust + PyO3** runtime is now the primary path for development. [README.md:85-86](). This transition involves the removal of legacy FFI features and Cython-conditioned paths in favor of unified Rust-native implementations. [RELEASES.md:186-193]()

**Sources:** [python/pyproject.toml:1-4](), [README.md:28-44](), [README.md:85-86](), [RELEASES.md:186-193]()

---

## What is NautilusTrader?

NautilusTrader is a Rust-native engine designed for multi-asset, multi-venue trading systems. The system spans research, deterministic simulation, and live execution within a single event-driven architecture. Python serves as the control plane for strategy logic, configuration, and orchestration, while the core remains highly performant in Rust. [README.md:30-38]()

**Core capabilities:**
- **Deterministic Backtesting**: Multiple venues, instruments, and strategies simultaneously using historical quote tick, trade tick, bar, order book, and custom data with nanosecond resolution. [README.md:60-60]()
- **Research-to-Live Parity**: The same execution semantics and deterministic time model operate in both research and live systems. [README.md:41-44]()
- **Asset-Agnostic**: Support for crypto (CEX/DEX), traditional markets (FX, equities, futures, options), and betting exchanges. [README.md:46-48]()
- **Hybrid Architecture**: Performance and safety of Rust with the flexibility of Python for system composition. [README.md:37-39]()

**Sources:** [README.md:28-63](), [python/pyproject.toml:1-22]()

---

## Key Design Principles

### Hybrid Python/Rust Architecture
Performance-critical components like order book management, matching engines, and data serialization are implemented in Rust. These are exposed to Python via `PyO3` bindings. The v2 package makes the Rust + PyO3 runtime the primary path, utilizing the `nautilus_trader._libnautilus` module. [python/pyproject.toml:46-50](), [README.md:85-86]()

### Event-Driven Message Bus
All components communicate via an asynchronous message bus. This architecture ensures that events (market data, order updates, etc.) are processed in a decoupled, scalable, and deterministic manner. [README.md:59-59](). v2 introduces Python v2 Redis message bus backing for `LiveNode`. [RELEASES.md:19-19]()

### Precision and Safety
The platform avoids floating-point errors by using a fixed-point precision system for prices, quantities, and money, supporting both 64-bit and 128-bit (high-precision) modes. [python/pyproject.toml:54-54](). It also makes a "Soundness Pledge" to be free of memory-safety bugs, backed by Rust's compiler guarantees and the use of the `mimalloc` allocator. [README.md:54-54](), [README.md:88-92]()

**Sources:** [README.md:54-55](), [README.md:74-92](), [python/pyproject.toml:54-54](), [RELEASES.md:19-19]()

---

## High-Level Architecture

**Diagram 1: Component Layering and FFI Boundary**

```mermaid
graph TB
    subgraph "Python_Space [Python Control Plane]"
        Strategy["Strategy (nautilus_trader/trading/strategy.py)"]
        Actor["Actor (nautilus_trader/common/actor.py)"]
        TNode["TradingNode (nautilus_trader/live/node.py)"]
    end
    
    subgraph "Rust_Space [Rust Core Engine]"
        Kernel["NautilusKernel (crates/system/src/kernel.rs)"]
        MsgBus["MessageBus (crates/common/src/msgbus/)"]
        DataEng["DataEngine (crates/data/src/engine/)"]
        ExecEng["ExecutionEngine (crates/execution/src/engine/)"]
        Portfolio["Portfolio (crates/portfolio/src/)"]
        EventStore["EventStore (crates/event_store/src/)"]
    end

    subgraph "FFI_Layer [PyO3 Bridge]"
        PyO3["nautilus_pyo3 (crates/pyo3)"]
    end

    Strategy --> PyO3
    Actor --> PyO3
    TNode --> PyO3
    PyO3 <--- "Bound<T>" ---> Kernel
    Kernel --> MsgBus
    Kernel --> DataEng
    Kernel --> ExecEng
    Kernel --> Portfolio
    Kernel --> EventStore
```

**Diagram 2: Execution Contexts Bridge**

```mermaid
graph LR
    subgraph "Natural_Language [Execution Logic]"
        Backtest["Historical Simulation"]
        Live["Production Trading"]
    end

    subgraph "Code_Entities [System Components]"
        BNode["BacktestNode (nautilus_trader/backtest/node.py)"]
        P_TNode["TradingNode (nautilus_trader/live/node.py)"]
        TClock["TestClock (crates/common/src/clock.rs)"]
        LClock["LiveClock (crates/common/src/clock.rs)"]
        BEngine["BacktestEngine (crates/backtest/src/engine.rs)"]
        LNode["LiveNode (crates/live/src/node.rs)"]
        NodeHandle["LiveNodeHandle (docs/concepts/live.md:69)"]
    end

    Backtest --> BNode
    Backtest --> BEngine
    Backtest --> TClock
    Live --> P_TNode
    Live --> LNode
    Live --> LClock
    LNode --> NodeHandle
```

**Sources:** [README.md:50-51](), [Cargo.toml:3-48](), [docs/concepts/live.md:69](), [README.md:85-86]()

---

## Supported Integrations

NautilusTrader uses modular adapters to connect to trading venues and data providers. Adapters in v2 are Rust-native, implementing platform traits in Rust and exposing configurations to Python. [docs/developer_guide/adapters.md:3-9]()

| Category | Integrations |
| :--- | :--- |
| **Crypto CEX** | Binance, Bybit, OKX, Kraken, Deribit, BitMEX (deprecated), Coinbase (Rust-native) |
| **DeFi / DEX** | Hyperliquid, dYdX, Polymarket, Lighter, Derive, Blockchain |
| **Traditional** | Interactive Brokers (v2 PyO3), Architect AX |
| **Data Providers** | Databento, Tardis.dev |
| **Betting** | Betfair |

**Sources:** [Cargo.toml:100-118](), [RELEASES.md:61-61](), [RELEASES.md:101-107]()

---

## Platform Support

NautilusTrader is officially supported on the following 64-bit platforms for Python 3.12-3.14: [docs/getting_started/installation.md:3-10]()

| Operating System | Architecture | Minimum Glibc (Linux) |
| :--- | :--- | :--- |
| **Linux (Ubuntu 22.04+)** | x86_64, ARM64 | 2.35 |
| **macOS (15.0+)** | ARM64 | N/A |
| **Windows Server (2022+)** | x86_64 | N/A |

**MSRV**: The Minimum Supported Rust Version is **1.98.1**. [Cargo.toml:54-54]()

For installation steps using `pip` or `uv`, see **[Getting Started](#1.1)**.

**Sources:** [README.md:17-22](), [docs/getting_started/installation.md:3-22](), [Cargo.toml:53-54]()

---

