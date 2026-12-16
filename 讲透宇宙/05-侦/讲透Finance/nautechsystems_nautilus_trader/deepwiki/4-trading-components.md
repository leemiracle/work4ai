<!-- source: DeepWiki mcp.deepwiki.com · repo nautechsystems/nautilus_trader · page 4 Trading Components · fetched 2026-11-12 -->

# Trading Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/backtest/src/data_client.rs](crates/backtest/src/data_client.rs)
- [crates/common/src/actor/data_actor.rs](crates/common/src/actor/data_actor.rs)
- [crates/common/src/actor/tests.rs](crates/common/src/actor/tests.rs)
- [crates/common/src/msgbus/switchboard.rs](crates/common/src/msgbus/switchboard.rs)
- [crates/common/src/python/actor.rs](crates/common/src/python/actor.rs)
- [crates/data/src/client.rs](crates/data/src/client.rs)
- [crates/data/src/engine/book.rs](crates/data/src/engine/book.rs)
- [crates/data/src/engine/mod.rs](crates/data/src/engine/mod.rs)
- [crates/model/src/orders/any.rs](crates/model/src/orders/any.rs)
- [crates/model/src/orders/limit.rs](crates/model/src/orders/limit.rs)
- [crates/model/src/orders/limit_if_touched.rs](crates/model/src/orders/limit_if_touched.rs)
- [crates/model/src/orders/market.rs](crates/model/src/orders/market.rs)
- [crates/model/src/orders/market_if_touched.rs](crates/model/src/orders/market_if_touched.rs)
- [crates/model/src/orders/market_to_limit.rs](crates/model/src/orders/market_to_limit.rs)
- [crates/model/src/orders/mod.rs](crates/model/src/orders/mod.rs)
- [crates/model/src/orders/stop_limit.rs](crates/model/src/orders/stop_limit.rs)
- [crates/model/src/orders/stop_market.rs](crates/model/src/orders/stop_market.rs)
- [crates/model/src/orders/trailing_stop_limit.rs](crates/model/src/orders/trailing_stop_limit.rs)
- [crates/model/src/orders/trailing_stop_market.rs](crates/model/src/orders/trailing_stop_market.rs)
- [crates/system/src/trader.rs](crates/system/src/trader.rs)
- [crates/trading/src/python/algorithm.rs](crates/trading/src/python/algorithm.rs)
- [crates/trading/src/python/strategy.rs](crates/trading/src/python/strategy.rs)
- [crates/trading/src/strategy/config.rs](crates/trading/src/strategy/config.rs)
- [crates/trading/src/strategy/core.rs](crates/trading/src/strategy/core.rs)
- [crates/trading/src/strategy/mod.rs](crates/trading/src/strategy/mod.rs)
- [python/nautilus_trader/common/__init__.pyi](python/nautilus_trader/common/__init__.pyi)
- [python/nautilus_trader/trading/__init__.pyi](python/nautilus_trader/trading/__init__.pyi)
- [python/tests/unit/backtest/test_backtest_engine_exec_algorithms.py](python/tests/unit/backtest/test_backtest_engine_exec_algorithms.py)
- [python/tests/unit/common/test_actor.py](python/tests/unit/common/test_actor.py)
- [python/tests/unit/trading/test_trading.py](python/tests/unit/trading/test_trading.py)

</details>



This page documents the core trading components that strategies interact with when implementing algorithmic trading logic. This includes the `Strategy` base class, order types and lifecycle, position management, portfolio accounting, instrument metadata, and technical indicators. These components form the primary interface between user-written strategy code and the NautilusTrader execution system.

**Scope:** This page covers the trading-level abstractions used by strategy implementations. For lower-level execution engine internals, see [Execution System](#5). For data ingestion and processing, see [Data System](#3). For backtest-specific venue simulation, see [Backtesting System](#6).

---

## Strategy Architecture

The `Strategy` trait (defined in Rust in [`crates/trading/src/strategy/mod.rs:105-181`]()), along with its implementation struct `StrategyCore` ([`crates/trading/src/strategy/core.rs:50-65`]()), form the foundation of strategy logic in NautilusTrader. This trait extends the general data actor capabilities with specialized functions for order and position management, enabling submission, cancellation, modification, and portfolio query.

Users implement the `Strategy` trait to define their algorithmic trading logic. The trait provides access to:

- The strategy's unique identifier and external order claims
- Order creation and submission interfaces (`OrderApi`)
- Portfolio read-only queries (`PortfolioApi`)
- Lifecycle callback hooks for handling orders, positions, and market data

The `StrategyCore` struct manages internal state such as configuration, portfolio reference, order management, and timers.

### Code Entity Mapping: Strategy to Execution

```mermaid
graph TB
    subgraph "Natural-Language-Space"
        UserStrategy["User Strategy Logic"]
        RiskChecks["Pre-trade Risk"]
        VenueClient["Exchange Connectivity"]
    end

    subgraph "Code-Entity-Space"
        StrategyTrait["Strategy Trait<br/>`Strategy` (crates/trading/src/strategy/mod.rs)"]
        StrategyCore["StrategyCore Struct<br/>`StrategyCore` (crates/trading/src/strategy/core.rs)"]
        StrategyPython["Python `Strategy` PyClass<br/>(crates/trading/src/python/strategy.rs)"]
        Trader["Trader Orchestrator<br/>(crates/system/src/trader.rs)"]
    end

    UserStrategy -->|Implements/extends| StrategyTrait
    StrategyTrait --> StrategyCore
    StrategyPython --> StrategyCore
    Trader -- "Manages Lifecycle" --> StrategyCore
```

This mapping shows how user strategy code corresponds to Rust traits and core structs, with Python bindings bridging to Python strategy classes.

**Sources:** [crates/trading/src/strategy/mod.rs:105-181](), [crates/trading/src/strategy/core.rs:50-65](), [crates/trading/src/python/strategy.rs:96-180](), [crates/system/src/trader.rs:97-130]()

---

## Strategy Configuration and Registration

Strategies are configured via `StrategyConfig` ([`crates/trading/src/strategy/config.rs:24-63`]()), specifying parameters like:

- `strategy_id`: Unique ID for the strategy
- `order_id_tag`: Tag appended to client order IDs for uniqueness
- `oms_type`: Order management system type (e.g., `NETTING`, `HEDGING`)
- Logging flags and order management control parameters

A typical registration involves the `Trader` component ([`crates/system/src/trader.rs:90-146`]()) linking the strategy to system services and managing its lifecycle.

**Sources:** [crates/trading/src/strategy/config.rs:24-63](), [crates/system/src/trader.rs:90-146]()

---

## Order Types and Lifecycle

NautilusTrader supports a rich set of order types, including `LimitOrder`, `MarketOrder`, `StopMarketOrder`, `StopLimitOrder`, and trailing variants ([crates/model/src/orders/mod.rs:16-42]()). All order types implement the `Order` trait and are wrapped by the `OrderAny` enum ([crates/model/src/orders/any.rs:55-178]()).

Order events drive state transitions from initialization through submission, acceptance, filling, cancellation, or denial ([crates/model/src/orders/mod.rs:80-94]()).

```mermaid
stateDiagram-v2
    [*] --> OrderInitialized: "Strategy.submit_order()"
    OrderInitialized --> OrderSubmitted: "RiskEngine validation"
    OrderSubmitted --> OrderAccepted: "OrderAccepted event"
    OrderAccepted --> OrderFilled: "OrderFilled event"
    OrderAccepted --> OrderCanceled: "OrderCanceled event"
    OrderInitialized --> OrderDenied: "OrderDenied (Risk Failure)"
```

**Sources:** [crates/model/src/orders/mod.rs:16-130](), [crates/model/src/orders/any.rs:55-178]()

---

## Position and Portfolio Management

Positions track open exposure per instrument and side for a strategy. NautilusTrader supports different OMS types such as `NETTING` and `HEDGING`. The `Portfolio` aggregates all positions and provides accounting and performance metrics ([crates/trading/src/strategy/core.rs:50-117]()).

```mermaid
graph LR
    StrategyCore["StrategyCore"]
    Portfolio["Portfolio"]
    Position["Position"]

    StrategyCore -- manages --> OrderManager["OrderManager"]
    StrategyCore -- accesses --> Portfolio
    Portfolio -- tracks --> Position
    OrderManager -- updates --> Position
```

**Sources:** [crates/trading/src/strategy/core.rs:50-117]()

---

## Account Management

The system supports custody and margin models including `CashAccount`, `MarginAccount`, and `BettingAccount`. These track balances, leverage, margin requirements, and cross-margin conventions.

**Sources:** [crates/trading/src/strategy/mod.rs:33]()

---

## Instruments and Market Metadata

Instruments represent tradable entities across asset classes (Currency pairs, Equities, Futures, Options, Crypto Perpetuals, CFDs, and Synthetics), providing precision rules, fees, and symbology.

**Sources:** [crates/trading/src/strategy/mod.rs:56-58]()

---

## Technical Indicators and Options Analytics

NautilusTrader provides built-in technical indicators implementing the `Indicator` trait, as well as option analytics modules including Greeks calculation and option chain aggregation.

**Sources:** [crates/trading/src/strategy/mod.rs:105-181]()

---

## Summary Diagram: Natural Language to Trading Components Code Entities

```mermaid
graph TD
    subgraph "User Trading Concepts"
        StrategyLogic["Strategy Logic"]
        OrdersConcept["Orders"]
        PositionsConcept["Positions"]
        PortfolioManagement["Portfolio Management"]
    end

    subgraph "NautilusTrader Code Entities"
        StrategyTrait[("Strategy Trait\n(crates/trading/src/strategy/mod.rs)")]
        StrategyCore[("StrategyCore Struct\n(crates/trading/src/strategy/core.rs)")]
        StrategyPython[("Strategy PyClass\n(crates/trading/src/python/strategy.rs)")]
        OrderAny[("OrderAny Enum\n(crates/model/src/orders/any.rs)")]
        OrderTypes[("Order Types\n(crates/model/src/orders/*.rs)")]
        Portfolio[("Portfolio Struct\n(crates/portfolio/src/portfolio.rs)")]
        Position[("Position Struct\n(crates/model/src/position.rs)")]
    end

    StrategyLogic --> StrategyTrait
    StrategyTrait --> StrategyCore
    StrategyPython --> StrategyCore
    StrategyLogic --> OrdersConcept
    OrdersConcept --> OrderAny
    OrderAny --> OrderTypes
    StrategyLogic --> PositionsConcept
    PositionsConcept --> Position
    PortfolioManagement --> Portfolio
    StrategyCore --> Portfolio
    StrategyCore --> OrderAny
```

---

## Links to Detailed Trading Subsystem Documentation

- For strategy authors: [Strategy Implementation](#4.1) — lifecycle, APIs, examples, Rust macro integration.
- For order management detail: [Order Types and Lifecycle](#4.2) — order variants, events, states, and lifecycle.
- For position and portfolio internals: [Position and Portfolio Management](#4.3) — OMS types, accounting, reports.
- For finance management: [Account Management](#4.4) — cash, margin, betting accounts.
- For instrument details: [Instruments and Market Metadata](#4.5) — instrument types, precision, synthetic instruments.
- For analytics: [Technical Indicators and Options Analytics](#4.6) — indicators, Greeks, option chains, and usage.

**Sources:**
- [crates/trading/src/strategy/mod.rs:105-181]()
- [crates/trading/src/strategy/core.rs:50-117]()
- [crates/trading/src/python/strategy.rs:96-180]()
- [crates/model/src/orders/any.rs:55-178]()
- [crates/model/src/orders/mod.rs:16-130]()
- [crates/system/src/trader.rs:90-146]()

---

