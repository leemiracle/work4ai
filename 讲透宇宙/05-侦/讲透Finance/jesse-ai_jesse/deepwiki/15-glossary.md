<!-- source: DeepWiki mcp.deepwiki.com · repo jesse-ai/jesse · page 15 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/helpers.py](jesse/helpers.py)
- [jesse/mcp/manager.py](jesse/mcp/manager.py)
- [jesse/mcp/resources/__init__.py](jesse/mcp/resources/__init__.py)
- [jesse/mcp/server.py](jesse/mcp/server.py)
- [jesse/mcp/test.py](jesse/mcp/test.py)
- [jesse/mcp/tools/general.py](jesse/mcp/tools/general.py)
- [jesse/models/ClosedTrade.py](jesse/models/ClosedTrade.py)
- [jesse/models/Order.py](jesse/models/Order.py)
- [jesse/models/Position.py](jesse/models/Position.py)
- [jesse/modes/backtest_mode.py](jesse/modes/backtest_mode.py)
- [jesse/research/backtest.py](jesse/research/backtest.py)
- [jesse/services/api.py](jesse/services/api.py)
- [jesse/services/broker.py](jesse/services/broker.py)
- [jesse/services/charts.py](jesse/services/charts.py)
- [jesse/services/order_service.py](jesse/services/order_service.py)
- [jesse/services/position_service.py](jesse/services/position_service.py)
- [jesse/store/state_orders.py](jesse/store/state_orders.py)
- [jesse/strategies/Strategy.py](jesse/strategies/Strategy.py)
- [jesse/strategies/Test45/__init__.py](jesse/strategies/Test45/__init__.py)
- [jesse/strategies/TestOversizedReduceOnlyExitAccounting/__init__.py](jesse/strategies/TestOversizedReduceOnlyExitAccounting/__init__.py)
- [jesse/testing_utils.py](jesse/testing_utils.py)
- [jesse/utils.py](jesse/utils.py)
- [tests/test_backtest.py](tests/test_backtest.py)
- [tests/test_broker.py](tests/test_broker.py)
- [tests/test_helpers.py](tests/test_helpers.py)
- [tests/test_isolated_backtest.py](tests/test_isolated_backtest.py)
- [tests/test_parent_strategy.py](tests/test_parent_strategy.py)
- [tests/test_position.py](tests/test_position.py)
- [tests/test_router.py](tests/test_router.py)
- [tests/test_state_orders.py](tests/test_state_orders.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Jesse trading framework.

## Core Domain Terms

### Strategy
The central logic component where trading rules are defined. Every strategy must inherit from the `Strategy` base class [jesse/strategies/Strategy.py:25-29](). It manages its own state, including indicators, current position, and order variables like `buy`, `sell`, `stop_loss`, and `take_profit` [jesse/strategies/Strategy.py:49-56]().

### Position
Represents the current holding of a specific asset on an exchange. It tracks `qty`, `entry_price`, and `current_price` [jesse/models/Position.py:6-12](). A position can be in one of three states: `long`, `short`, or `close` [jesse/models/Position.py:77-88]().
*   **Implementation:** Managed by the `Position` class [jesse/models/Position.py:6]().
*   **PNL Calculation:** Calculated as the difference between current value and entry cost, adjusted for side (long/short) [jesse/models/Position.py:146-163]().

### Order
An instruction sent to an exchange to buy or sell an asset. Orders have statuses such as `ACTIVE`, `EXECUTED`, `CANCELED`, `PARTIALLY_FILLED`, and `QUEUED` [jesse/models/Order.py:30]().
*   **Types:** Supported types include `MARKET`, `LIMIT`, and `STOP` [jesse/enums.py]().
*   **Persistence:** Orders are stored in the database via the `Order` model [jesse/models/Order.py:12]().

### Route
A configuration mapping a specific `exchange`, `symbol`, and `timeframe` to a `Strategy` [jesse/research/backtest.py:50-51](). The `router` system initializes these mappings to direct candle data to the correct strategy instances [jesse/modes/backtest_mode.py:110]().

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DNA** | A string representation of strategy hyperparameters used in optimization. | [jesse/helpers.py:165-195]() |
| **HP** | Hyperparameters. Configuration variables for a strategy that can be tuned. | [jesse/strategies/Strategy.py:36]() |
| **PNL** | Profit and Loss. Can be absolute or percentage-based. | [jesse/helpers.py:224-244]() |
| **ROI** | Return on Investment. | [jesse/models/Position.py:100-108]() |
| **MCP** | Model Context Protocol. A server enabling AI agents to interact with Jesse. | [jesse/mcp/server.py]() |

---

## System Architecture Diagrams

### From Natural Language to Code Entities: Execution
The following diagram maps high-level concepts to the specific classes and functions that handle execution in Jesse.

Title: Execution Logic Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Backtesting Process"]
        B["Trading Logic"]
        C["Order Execution"]
    end

    subgraph "Code Entity Space"
        A --> D["jesse.modes.backtest_mode.simulator"]
        B --> E["jesse.strategies.Strategy"]
        C --> F["jesse.services.broker.Broker"]
        
        D -- "iterates candles" --> E
        E -- "submits orders via" --> F
        F -- "updates" --> G["jesse.models.Order"]
    end
```
Sources: [jesse/modes/backtest_mode.py:158-170](), [jesse/strategies/Strategy.py:25](), [jesse/services/broker.py]()

### From Natural Language to Code Entities: State Management
This diagram shows how the conceptual "System State" is represented by concrete code objects in the Jesse `store`.

Title: State Representation Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        State["System State"]
        Balance["Wallet Balance"]
        ActiveOrders["Open Orders"]
        MarketData["Price History"]
    end

    subgraph "Code Entity Space"
        State --> Store["jesse.store.store"]
        Balance --> AppState["store.app"]
        ActiveOrders --> OrdersState["jesse.store.state_orders.OrdersState"]
        MarketData --> CandlesState["store.candles"]
        
        OrdersState -- "contains" --> OrderModel["jesse.models.Order"]
    end
```
Sources: [jesse/store/state_orders.py:9](), [jesse/modes/backtest_mode.py:112-124](), [jesse/models/Order.py:12]()

---

## Key Calculations

### PNL Estimation
The framework provides helper functions to estimate PNL before a trade is finalized.
*   **Absolute PNL:** `(qty * (exit_price - entry_price))` for longs, reversed for shorts, minus fees [jesse/helpers.py:224-233]().
*   **Entry Price Averaging:** When increasing a position, the new entry price is calculated as:
    `((abs(order_qty) * order_price) + (abs(current_qty) * current_entry_price)) / (abs(order_qty) + abs(current_qty))` [jesse/helpers.py:206-221]().

### Risk Management
Jesse includes utilities for calculating position sizes based on risk.
*   **Risk to Size:** Determines the capital to allocate based on a percentage of total capital and the distance to the stop loss [jesse/utils.py:169-185]().
*   **Size to Qty:** Converts the allocated capital (size) into the asset quantity (qty) based on current price and exchange fees [jesse/utils.py:188-208]().

---

## Metrics & Reporting

Jesse generates a variety of performance metrics after a backtest session:
*   **Daily Balance:** Tracked in `store.app.daily_balance` to compute equity curves [jesse/services/charts.py:185]().
*   **Drawdown:** Calculated as the percentage drop from the equity peak [jesse/services/charts.py:64-74]().
*   **Charts:** The `charts` service generates visual reports including equity curves, drawdown maps, and monthly return heatmaps using `matplotlib` [jesse/services/charts.py:17-61]().

Sources: [jesse/strategies/Strategy.py](), [jesse/models/Position.py](), [jesse/models/Order.py](), [jesse/helpers.py](), [jesse/utils.py](), [jesse/modes/backtest_mode.py](), [jesse/services/charts.py](), [jesse/store/state_orders.py]()