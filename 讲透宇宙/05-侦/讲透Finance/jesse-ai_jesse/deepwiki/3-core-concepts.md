<!-- source: DeepWiki mcp.deepwiki.com · repo jesse-ai/jesse · page 3 Core Concepts · fetched 2026-11-12 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/helpers.py](jesse/helpers.py)
- [jesse/models/ClosedTrade.py](jesse/models/ClosedTrade.py)
- [jesse/models/Order.py](jesse/models/Order.py)
- [jesse/models/Position.py](jesse/models/Position.py)
- [jesse/routes/__init__.py](jesse/routes/__init__.py)
- [jesse/services/order_service.py](jesse/services/order_service.py)
- [jesse/services/position_service.py](jesse/services/position_service.py)
- [jesse/store/__init__.py](jesse/store/__init__.py)
- [jesse/store/state_orders.py](jesse/store/state_orders.py)
- [jesse/strategies/Test45/__init__.py](jesse/strategies/Test45/__init__.py)
- [jesse/strategies/TestOversizedReduceOnlyExitAccounting/__init__.py](jesse/strategies/TestOversizedReduceOnlyExitAccounting/__init__.py)
- [jesse/utils.py](jesse/utils.py)
- [tests/test_helpers.py](tests/test_helpers.py)
- [tests/test_position.py](tests/test_position.py)
- [tests/test_router.py](tests/test_router.py)
- [tests/test_state_orders.py](tests/test_state_orders.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This document explains the fundamental building blocks of Jesse's trading framework: **Routes**, **Strategies**, **Positions**, and **Orders**. These four concepts form the foundation of all trading operations in Jesse and must be understood before developing strategies or running backtests.

**Scope**: This page provides an overview of these core concepts and their relationships. For detailed documentation on specific aspects, see:
- Routes configuration and management: [Routes and Router System](#3.1)
- Strategy development and lifecycle: [Strategy Lifecycle](#3.2)
- Position state and calculations: [Position Management](#3.3)
- Order types and execution: [Order Management](#3.4)

## The Four Core Concepts

Jesse's trading architecture is built around four primary abstractions that work together to execute trading logic:

| Concept | Purpose | Key Class | Manages |
|---------|---------|-----------|---------|
| **Route** | Defines what to trade | `Route` | Exchange-symbol-timeframe-strategy mappings |
| **Strategy** | Implements trading logic | `Strategy` | Entry/exit signals and order submission |
| **Position** | Tracks open trades | `Position` | Quantity, PNL, entry/exit prices |
| **Order** | Represents trade requests | `Order` | Order types, execution, lifecycle |

Sources: [jesse/models/Route.py:1-20](), [jesse/models/Position.py:6-22](), [jesse/models/Order.py:12-40]()

## Conceptual Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        [Route] --> ["Route<br/>jesse/models/Route.py"]
    end
    
    subgraph "Logic Layer"
        [Strategy] --> ["Strategy<br/>jesse/strategies/Strategy.py"]
    end
    
    subgraph "State Layer"
        [Position] --> ["Position<br/>jesse/models/Position.py"]
        [Order] --> ["Order<br/>jesse/models/Order.py"]
    end
    
    subgraph "Execution Layer"
        [order_service] --> ["order_service<br/>jesse/services/order_service.py"]
        [position_service] --> ["position_service<br/>jesse/services/position_service.py"]
    end
    
    [Route] -->|"defines"| [Strategy]
    [Strategy] -->|"reads"| [Position]
    [Strategy] -->|"submits via"| [order_service]
    [order_service] -->|"manages"| [Order]
    [Order] -->|"updates via position_service"| [Position]
    [Position] -->|"informs"| [Strategy]
```

**Diagram: Core Concepts Relationship Flow**

This diagram illustrates the data flow from configuration (Route) through logic (Strategy) to state management (Position/Order). Services act as the functional interface between strategy decisions and model updates.

Sources: [jesse/routes/__init__.py:108-108](), [jesse/services/order_service.py:15-47](), [jesse/services/position_service.py:145-174]()

## Routes: Trading Configuration

A **Route** defines a single trading configuration by specifying:

- **Exchange**: Where to trade (e.g., `Binance`, `Sandbox`)
- **Symbol**: What asset pair to trade (e.g., `BTC-USDT`)
- **Timeframe**: Candle timeframe for strategy execution (e.g., `5m`, `1h`)
- **Strategy**: Which strategy class to use

### Router System Components

```mermaid
graph LR
    [RouterClass] --> ["RouterClass<br/>jesse/routes/__init__.py"]
    
    [RouterClass] -->|"contains"| [routes_list] --> ["routes: List[Route]"]
    [RouterClass] -->|"contains"| [data_routes_list] --> ["data_routes: List[Route]"]
    
    [routes_list] -->|"trading routes"| [Route1] --> ["Route<br/>exchange='Sandbox'<br/>symbol='BTC-USDT'<br/>strategy='MyStrategy'"]
    
    [data_routes_list] -->|"data-only routes"| [DataRoute1] --> ["Route<br/>exchange='Binance'<br/>symbol='ETH-USDT'<br/>strategy=None"]
```

**Diagram: Router and Route Structure**

The `router` singleton (an instance of `RouterClass`) manages all routes. Trading routes execute strategies, while data routes provide additional market data.

Sources: [jesse/routes/__init__.py:9-12](), [jesse/routes/__init__.py:108-113]()

## Strategies: Trading Logic

A **Strategy** is a Python class that extends the `Strategy` base class. It interacts with the `Position` and `Order` models to execute trades.

### Strategy State and Properties

Each strategy instance has access to critical state through properties:

| Property | Type | Description |
|----------|------|-------------|
| `self.position` | `Position` | Current position for the route's symbol [jesse/models/Position.py:6]() |
| `self.orders` | `List[Order]` | List of orders for the route [jesse/models/Order.py:12]() |
| `self.price` | `float` | Current market price (latest candle close) |

Sources: [jesse/models/Position.py:22](), [jesse/store/state_orders.py:64-66]()

## Positions: Trade State Management

A **Position** represents the current state of a trade for a specific exchange-symbol pair. It tracks whether the trade is long, short, or closed.

### Position Properties

| Property | Type | Description | Formula / Source |
|----------|------|-------------|------------------|
| `qty` | `float` | Quantity (+ for long, - for short) | [jesse/models/Position.py:11]() |
| `entry_price` | `float` | Average entry price | [jesse/models/Position.py:8]() |
| `pnl` | `float` | Unrealized profit/loss | [jesse/models/Position.py:146-163]() |
| `type` | `str` | `'long'`, `'short'`, or `'close'` | [jesse/models/Position.py:77-88]() |
| `is_open` | `bool` | True if position is long or short | [jesse/models/Position.py:166-172]() |

Sources: [jesse/models/Position.py:6-22](), [jesse/models/Position.py:146-163]()

### Position State Transitions

The `position_service` handles mutating the state of a position based on executed orders.

```mermaid
stateDiagram-v2
    [*] --> Closed: qty = 0
    Closed --> Long: _mutating_open(qty > 0)
    Closed --> Short: _mutating_open(qty < 0)
    
    Long --> Long: _mutating_increase / _mutating_reduce
    Short --> Short: _mutating_increase / _mutating_reduce
    
    Long --> Closed: _mutating_close
    Short --> Closed: _mutating_close
```

Sources: [jesse/services/position_service.py:31-115](), [tests/test_position.py:67-83]()

## Orders: Execution Requests

An **Order** is a persistent model representing a request to the exchange.

### Order Statuses
Orders transition through several states defined in `order_statuses`:
- `ACTIVE`: Submitted and waiting for execution [jesse/models/Order.py:61-63]()
- `EXECUTED`: Fully filled [jesse/models/Order.py:87-89]()
- `PARTIALLY_FILLED`: Partially filled [jesse/models/Order.py:95-97]()
- `CANCELED`: Canceled by user or exchange [jesse/models/Order.py:57-59]()
- `QUEUED`: Waiting for submission (live mode) [jesse/models/Order.py:72-80]()

### Order Execution Flow
The `order_service` manages the lifecycle of an order:
1. `create_order()`: Instantiates and stores the order [jesse/services/order_service.py:15-47]().
2. `execute_order()`: Marks an order as filled and triggers position updates [jesse/services/order_service.py:50-99]().
3. `cancel_order()`: Marks an order as canceled [jesse/services/order_service.py:139-161]().

Sources: [jesse/models/Order.py:12-40](), [jesse/services/order_service.py:1-138]()

## State Storage: The Store Singleton

All instances of `Position` and `Order` are managed within the `store` singleton, specifically inside `PositionsState` and `OrdersState`.

| State Object | File | Purpose |
|--------------|------|---------|
| `store.positions` | `jesse/store/state_positions.py` | Stores current `Position` for each route |
| `store.orders` | `jesse/store/state_orders.py` | Stores `Order` history and active orders |

Sources: [jesse/store/state_orders.py:9-15](), [jesse/services/position_service.py:14-19]()

## Interaction Summary

1. **Router** initializes routes and assigns strategies [jesse/routes/__init__.py:18-23]().
2. **Strategy** logic determines a trade is needed and requests orders.
3. **Order Service** creates `Order` objects and adds them to `OrdersState` [jesse/services/order_service.py:37]().
4. Upon execution, **Order Service** calls `position_service.on_executed_order()` [jesse/services/order_service.py:98]().
5. **Position Service** updates the `Position` model's `qty` and `entry_price` [jesse/services/position_service.py:117-139]().
6. The updated **Position** is reflected back in the **Strategy** for the next candle.

For details, see:
- [Routes and Router System](#3.1)
- [Strategy Lifecycle](#3.2)
- [Position Management](#3.3)
- [Order Management](#3.4)

---

