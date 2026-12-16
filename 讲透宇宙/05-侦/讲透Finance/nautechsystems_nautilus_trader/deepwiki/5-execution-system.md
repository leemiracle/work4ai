<!-- source: DeepWiki mcp.deepwiki.com · repo nautechsystems/nautilus_trader · page 5 Execution System · fetched 2026-11-12 -->

# Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/common/src/cache/config.rs](crates/common/src/cache/config.rs)
- [crates/common/src/cache/error.rs](crates/common/src/cache/error.rs)
- [crates/common/src/cache/index.rs](crates/common/src/cache/index.rs)
- [crates/common/src/cache/mod.rs](crates/common/src/cache/mod.rs)
- [crates/common/src/cache/tests.rs](crates/common/src/cache/tests.rs)
- [crates/common/src/clients/execution.rs](crates/common/src/clients/execution.rs)
- [crates/common/src/python/cache.rs](crates/common/src/python/cache.rs)
- [crates/execution/src/engine/mod.rs](crates/execution/src/engine/mod.rs)
- [crates/execution/src/engine/stubs.rs](crates/execution/src/engine/stubs.rs)
- [crates/execution/tests/integration/exec_engine.rs](crates/execution/tests/integration/exec_engine.rs)
- [crates/execution/tests/integration/matching_engine/cache_database.rs](crates/execution/tests/integration/matching_engine/cache_database.rs)
- [crates/live/src/execution/client.rs](crates/live/src/execution/client.rs)
- [crates/model/src/events/order/denied_reason.rs](crates/model/src/events/order/denied_reason.rs)
- [crates/model/src/events/portfolio/snapshot.rs](crates/model/src/events/portfolio/snapshot.rs)
- [crates/model/src/python/events/portfolio/snapshot.rs](crates/model/src/python/events/portfolio/snapshot.rs)
- [crates/portfolio/src/config.rs](crates/portfolio/src/config.rs)
- [crates/portfolio/src/portfolio.rs](crates/portfolio/src/portfolio.rs)
- [crates/portfolio/src/python/mod.rs](crates/portfolio/src/python/mod.rs)
- [crates/portfolio/tests/portfolio.rs](crates/portfolio/tests/portfolio.rs)
- [crates/risk/src/engine/mod.rs](crates/risk/src/engine/mod.rs)
- [crates/risk/tests/risk_engine.rs](crates/risk/tests/risk_engine.rs)
- [crates/trading/src/algorithm/config.rs](crates/trading/src/algorithm/config.rs)
- [crates/trading/src/algorithm/core.rs](crates/trading/src/algorithm/core.rs)
- [crates/trading/src/algorithm/mod.rs](crates/trading/src/algorithm/mod.rs)
- [crates/trading/src/algorithm/twap.rs](crates/trading/src/algorithm/twap.rs)
- [docs/concepts/cache.md](docs/concepts/cache.md)
- [docs/concepts/execution/algorithms.md](docs/concepts/execution/algorithms.md)
- [docs/concepts/execution/index.md](docs/concepts/execution/index.md)
- [docs/concepts/execution/policies.md](docs/concepts/execution/policies.md)
- [docs/concepts/execution/reconciliation.md](docs/concepts/execution/reconciliation.md)
- [docs/concepts/portfolio.md](docs/concepts/portfolio.md)
- [python/nautilus_trader/portfolio/__init__.pyi](python/nautilus_trader/portfolio/__init__.pyi)
- [python/tests/unit/portfolio/test_portfolio.py](python/tests/unit/portfolio/test_portfolio.py)

</details>



## Purpose and Scope

The Execution System in NautilusTrader orchestrates the complete order lifecycle, routing trading orders from initial strategy submission through risk validation, optional emulation of complex order types, venue routing via execution clients, and final reconciliation. This parent page provides a high-level overview of the execution pipeline and links to dedicated child pages for deep technical details.

For detailed documentation on specific subsystems, see:
- [ExecutionEngine Architecture](#5.1) — Order lifecycle management, client routing, position updates, event publishing, and reconciliation.
- [RiskEngine and Pre-trade Checks](#5.2) — Pre-trade validation, notional and balance limits, trading state enforcement, and rate limiting.
- [OrderEmulator and Complex Orders](#5.3) — Local simulation of stop/trailing orders and matching core triggers.
- [Execution Algorithms](#5.4) — `ExecAlgorithm` framework (TWAP/VWAP) and execution optimization.
- [Contingent Orders and Order Manager](#5.5) — OTO/OCO contingent order linking, order lists, and bracket routing.

---

## System Architecture and Pipeline

The execution engine processes `TradingCommand` messages through a coordinated pipeline of components. Commands flow from strategies through risk validation and execution routing to venue endpoints.

### Component to Code Entity Mapping

| System Component | Code Entity | Key Methods / Structs |
|------------------|-------------|-----------------------|
| RiskEngine | `RiskEngine` in `[crates/risk/src/engine/mod.rs:94-112]()` | `execute()`, balance and limit checks, `Throttler` |
| ExecutionEngine | `ExecutionEngine` in `[crates/execution/src/engine/mod.rs:107-128]()` | `execute()`, `routing_map`, position updates |
| ExecutionClient | `ExecutionClient` in `[crates/common/src/clients/execution.rs]()` | `submit_order()`, `modify_order()`, `cancel_order()` |
| Cache | `Cache` in `[crates/common/src/cache/mod.rs:103-139]()` | In-memory store for orders, positions, instruments |
| Portfolio | `Portfolio` in `[crates/portfolio/src/portfolio.rs:61-90]()` | PnL accounting, exposure, and account balances |
| ExecAlgorithm | `ExecutionAlgorithm` in `[crates/trading/src/algorithm/mod.rs:76-110]()` | `execute()`, order slicing, child order spawning |

Sources: `[crates/risk/src/engine/mod.rs:94-112]()`, `[crates/execution/src/engine/mod.rs:107-128]()`, `[crates/common/src/cache/mod.rs:103-139]()`, `[crates/portfolio/src/portfolio.rs:61-90]()`, `[crates/trading/src/algorithm/mod.rs:76-110]()`

### Order Execution Pipeline

```mermaid
graph TB
    Strategy["Strategy<br/>submit_order()"]
    RiskEngine["RiskEngine<br/>crates/risk/src/engine/mod.rs<br/>RiskEngine::execute()"]
    ExecEngine["ExecutionEngine<br/>crates/execution/src/engine/mod.rs<br/>ExecutionEngine"]
    ExecClient["ExecutionClient<br/>crates/common/src/clients/execution.rs"]
    Venue["Venue API<br/>FIX/REST/WS"]
    Cache["Cache<br/>crates/common/src/cache/mod.rs"]
    Portfolio["Portfolio<br/>crates/portfolio/src/portfolio.rs"]

    Strategy -->|SubmitOrder| RiskEngine
    RiskEngine -->|Validated & Throttled| ExecEngine
    ExecEngine -->|Route to Client| ExecClient
    ExecClient -->|API Request| Venue
    Venue -->|OrderAccepted / FillReport| ExecClient
    ExecClient -->|OrderEvent| ExecEngine
    ExecEngine -->|Update State| Cache
    ExecEngine -->|Update Portfolio| Portfolio
```

Sources: `[crates/risk/src/engine/mod.rs:148-159]()`, `[crates/execution/src/engine/mod.rs:170-174]()`

---

## Command and Event Flow

The execution pipeline operates asynchronously via message passing over the `MessageBus`. Commands (`SubmitOrder`, `ModifyOrder`, `CancelOrder`) drive outgoing requests, while order events (`OrderAccepted`, `OrderFilled`, `OrderCanceled`) and execution reports update internal state.

For details on risk validation rules and throttling, see [RiskEngine and Pre-trade Checks](#5.2). For details on venue routing and position updates, see [ExecutionEngine Architecture](#5.1).

Sources: `[crates/risk/src/engine/mod.rs:148-172]()`, `[crates/execution/src/engine/mod.rs:170-185]()`

---

## Subsystems Overview

### 1. ExecutionEngine Architecture
The `ExecutionEngine` (`[crates/execution/src/engine/mod.rs:107-128]()`) manages the primary order lifecycle, routing commands to registered execution clients, handling position updates, publishing events to the `MessageBus`, and executing startup/snapshot reconciliation.
For details, see [ExecutionEngine Architecture](#5.1).

### 2. RiskEngine and Pre-trade Checks
The `RiskEngine` (`[crates/risk/src/engine/mod.rs:94-112]()`) acts as the pre-trade gateway, enforcing price and quantity precision limits, notional limits, account balance checks, trading state validation, and rate-limiting via embedded `Throttler` instances.
For details, see [RiskEngine and Pre-trade Checks](#5.2).

### 3. OrderEmulator and Complex Orders
The `OrderEmulator` provides local emulation for conditional order types (such as stop-loss, take-profit, and trailing stop orders) that are not natively supported by all destination venues.
For details, see [OrderEmulator and Complex Orders](#5.3).

### 4. Execution Algorithms
The `ExecutionAlgorithm` trait (`[crates/trading/src/algorithm/mod.rs:76-110]()`) and concrete implementations like `TwapAlgorithm` (`[crates/trading/src/algorithm/twap.rs:59-70]()`) enable automated order slicing and execution optimization.
For details, see [Execution Algorithms](#5.4).

### 5. Contingent Orders and Order Manager
The `OrderManager` handles order lists, bracket orders, and contingent order workflows (OTO/OCO) linking primary orders to secondary triggers.
For details, see [Contingent Orders and Order Manager](#5.5).

Sources: `[crates/execution/src/engine/mod.rs:107-128]`, `[crates/risk/src/engine/mod.rs:94-112]`, `[crates/trading/src/algorithm/mod.rs:76-110]`, `[crates/trading/src/algorithm/twap.rs:59-70]`

---

