<!-- source: DeepWiki mcp.deepwiki.com · repo hummingbot/hummingbot · page 11 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/client/command/gateway_token_command.py](hummingbot/client/command/gateway_token_command.py)
- [hummingbot/client/config/trade_fee_schema_loader.py](hummingbot/client/config/trade_fee_schema_loader.py)
- [hummingbot/connector/budget_checker.py](hummingbot/connector/budget_checker.py)
- [hummingbot/connector/client_order_tracker.py](hummingbot/connector/client_order_tracker.py)
- [hummingbot/connector/derivative/perpetual_budget_checker.py](hummingbot/connector/derivative/perpetual_budget_checker.py)
- [hummingbot/connector/exchange/ascend_ex/ascend_ex_exchange.py](hummingbot/connector/exchange/ascend_ex/ascend_ex_exchange.py)
- [hummingbot/connector/exchange/xrpl/xrpl_api_order_book_data_source.py](hummingbot/connector/exchange/xrpl/xrpl_api_order_book_data_source.py)
- [hummingbot/connector/exchange/xrpl/xrpl_api_user_stream_data_source.py](hummingbot/connector/exchange/xrpl/xrpl_api_user_stream_data_source.py)
- [hummingbot/connector/exchange/xrpl/xrpl_auth.py](hummingbot/connector/exchange/xrpl/xrpl_auth.py)
- [hummingbot/connector/exchange/xrpl/xrpl_constants.py](hummingbot/connector/exchange/xrpl/xrpl_constants.py)
- [hummingbot/connector/exchange/xrpl/xrpl_exchange.py](hummingbot/connector/exchange/xrpl/xrpl_exchange.py)
- [hummingbot/connector/exchange/xrpl/xrpl_order_book.py](hummingbot/connector/exchange/xrpl/xrpl_order_book.py)
- [hummingbot/connector/exchange/xrpl/xrpl_utils.py](hummingbot/connector/exchange/xrpl/xrpl_utils.py)
- [hummingbot/connector/exchange/xrpl/xrpl_web_utils.py](hummingbot/connector/exchange/xrpl/xrpl_web_utils.py)
- [hummingbot/connector/in_flight_order_base.pyx](hummingbot/connector/in_flight_order_base.pyx)
- [hummingbot/core/data_type/in_flight_order.py](hummingbot/core/data_type/in_flight_order.py)
- [hummingbot/core/data_type/order_candidate.py](hummingbot/core/data_type/order_candidate.py)
- [hummingbot/core/data_type/trade.py](hummingbot/core/data_type/trade.py)
- [hummingbot/core/data_type/trade_fee.py](hummingbot/core/data_type/trade_fee.py)
- [hummingbot/strategy/__utils__/trailing_indicators/instant_volatility.py](hummingbot/strategy/__utils__/trailing_indicators/instant_volatility.py)
- [hummingbot/strategy/__utils__/trailing_indicators/trading_intensity.pxd](hummingbot/strategy/__utils__/trailing_indicators/trading_intensity.pxd)
- [hummingbot/strategy/__utils__/trailing_indicators/trading_intensity.pyx](hummingbot/strategy/__utils__/trailing_indicators/trading_intensity.pyx)
- [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pxd](hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pxd)
- [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx](hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx)
- [hummingbot/strategy/avellaneda_market_making/start.py](hummingbot/strategy/avellaneda_market_making/start.py)
- [hummingbot/strategy/conditional_execution_state.py](hummingbot/strategy/conditional_execution_state.py)
- [hummingbot/strategy/data_types.py](hummingbot/strategy/data_types.py)
- [hummingbot/strategy/hanging_orders_tracker.py](hummingbot/strategy/hanging_orders_tracker.py)
- [hummingbot/strategy/pure_market_making/moving_price_band.py](hummingbot/strategy/pure_market_making/moving_price_band.py)
- [hummingbot/strategy/pure_market_making/pure_market_making.pxd](hummingbot/strategy/pure_market_making/pure_market_making.pxd)
- [hummingbot/strategy/pure_market_making/pure_market_making.pyx](hummingbot/strategy/pure_market_making/pure_market_making.pyx)
- [hummingbot/strategy/pure_market_making/pure_market_making_config_map.py](hummingbot/strategy/pure_market_making/pure_market_making_config_map.py)
- [hummingbot/strategy/pure_market_making/start.py](hummingbot/strategy/pure_market_making/start.py)
- [hummingbot/strategy/strategy_v2_base.py](hummingbot/strategy/strategy_v2_base.py)
- [hummingbot/strategy_v2/controllers/controller_base.py](hummingbot/strategy_v2/controllers/controller_base.py)
- [hummingbot/strategy_v2/controllers/directional_trading_controller_base.py](hummingbot/strategy_v2/controllers/directional_trading_controller_base.py)
- [hummingbot/strategy_v2/controllers/market_making_controller_base.py](hummingbot/strategy_v2/controllers/market_making_controller_base.py)
- [hummingbot/strategy_v2/executors/data_types.py](hummingbot/strategy_v2/executors/data_types.py)
- [hummingbot/strategy_v2/executors/executor_orchestrator.py](hummingbot/strategy_v2/executors/executor_orchestrator.py)
- [hummingbot/strategy_v2/models/executors_info.py](hummingbot/strategy_v2/models/executors_info.py)
- [hummingbot/strategy_v2/utils/common.py](hummingbot/strategy_v2/utils/common.py)
- [hummingbot/templates/conf_pure_market_making_strategy_TEMPLATE.yml](hummingbot/templates/conf_pure_market_making_strategy_TEMPLATE.yml)
- [scripts/v2_with_controllers.py](scripts/v2_with_controllers.py)
- [test/hummingbot/client/config/test_config_validators.py](test/hummingbot/client/config/test_config_validators.py)
- [test/hummingbot/connector/derivative/test_perpetual_budget_checker.py](test/hummingbot/connector/derivative/test_perpetual_budget_checker.py)
- [test/hummingbot/connector/exchange/ascend_ex/test_ascend_ex_exchange.py](test/hummingbot/connector/exchange/ascend_ex/test_ascend_ex_exchange.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_amm.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_amm.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_api_order_book_data_source.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_api_order_book_data_source.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_api_user_stream_data_source.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_api_user_stream_data_source.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_auth.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_auth.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_order_book.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_order_book.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_submit_transaction.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_submit_transaction.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_utils.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_utils.py)
- [test/hummingbot/connector/test_budget_checker.py](test/hummingbot/connector/test_budget_checker.py)
- [test/hummingbot/connector/test_client_order_tracker.py](test/hummingbot/connector/test_client_order_tracker.py)
- [test/hummingbot/connector/test_markets_recorder.py](test/hummingbot/connector/test_markets_recorder.py)
- [test/hummingbot/core/data_type/test_in_flight_order.py](test/hummingbot/core/data_type/test_in_flight_order.py)
- [test/hummingbot/core/data_type/test_trade_fee.py](test/hummingbot/core/data_type/test_trade_fee.py)
- [test/hummingbot/strategy/avellaneda_market_making/test_avellaneda_market_making.py](test/hummingbot/strategy/avellaneda_market_making/test_avellaneda_market_making.py)
- [test/hummingbot/strategy/pure_market_making/test_moving_price_band.py](test/hummingbot/strategy/pure_market_making/test_moving_price_band.py)
- [test/hummingbot/strategy/test_conditional_execution_state.py](test/hummingbot/strategy/test_conditional_execution_state.py)
- [test/hummingbot/strategy/test_hanging_orders_tracker.py](test/hummingbot/strategy/test_hanging_orders_tracker.py)
- [test/hummingbot/strategy/test_strategy_v2_base.py](test/hummingbot/strategy/test_strategy_v2_base.py)
- [test/hummingbot/strategy/utils/trailing_indicators/test_trading_intensity.py](test/hummingbot/strategy/utils/trailing_indicators/test_trading_intensity.py)
- [test/hummingbot/strategy_v2/controllers/test_controller_base.py](test/hummingbot/strategy_v2/controllers/test_controller_base.py)
- [test/hummingbot/strategy_v2/controllers/test_directional_trading_controller_base.py](test/hummingbot/strategy_v2/controllers/test_directional_trading_controller_base.py)
- [test/hummingbot/strategy_v2/controllers/test_market_making_controller_base.py](test/hummingbot/strategy_v2/controllers/test_market_making_controller_base.py)
- [test/hummingbot/strategy_v2/executors/test_executor_orchestrator.py](test/hummingbot/strategy_v2/executors/test_executor_orchestrator.py)

</details>



This page provides definitions and technical pointers for codebase-specific terms, trading jargon, and infrastructure concepts used within the Hummingbot repository.

## Purpose and Scope

The Hummingbot glossary serves as a reference for onboarding engineers to understand the mapping between high-level trading concepts and their specific implementations in the `hummingbot` package. It covers core subsystems, data structures, and the specialized vocabulary used in algorithmic market making and decentralized finance (DeFi) connectivity.

## Trading Concepts

### AMM (Automated Market Maker)
A type of decentralized exchange protocol that relies on a mathematical formula (e.g., $x * y = k$) to price assets instead of a traditional order book.
*   **Implementation**: Handled primarily through the Gateway middleware.
*   **Code Pointers**: `GatewaySwap` in [hummingbot/connector/gateway/gateway_base.py](), `GatewayLp` in [hummingbot/client/command/gateway_lp_command.py]().

### CLOB (Central Limit Order Book)
A method of matching customer orders (bids and asks) based on price and time priority.
*   **Implementation**: Standard for Centralized Exchanges (CEX) and certain DEXs like Injective or XRPL.
*   **Code Pointers**: `OrderBook` in `hummingbot/core/data_type/order_book.pyx`, `OrderBookTracker` in `hummingbot/core/data_type/order_book_tracker.py`.

### CLMM (Concentrated Liquidity Market Maker)
An AMM evolution (like Uniswap V3) where liquidity providers can specify price ranges for their capital.
*   **Code Pointers**: `gateway_pool` command in [hummingbot/client/command/gateway_pool_command.py]().

### Hanging Orders
Limit orders that remain on the exchange after the price has moved away, often used in market making to capture "buy low, sell high" cycles over longer timeframes.
*   **Implementation**: Managed by the `HangingOrdersTracker`.
*   **Code Pointers**: `HangingOrdersTracker` in [hummingbot/strategy/hanging_orders_tracker.py:44-44]().

### Inventory Skew
A market making technique that adjusts bid/ask spreads or sizes based on the current balance of base vs. quote assets to maintain a target inventory level.
*   **Implementation**: `inventory_skew_enabled` parameter in Pure Market Making.
*   **Code Pointers**: `c_calculate_bid_ask_ratios_from_base_asset_ratio` in [hummingbot/strategy/pure_market_making/pure_market_making.pyx:26-26](), `inventory_target_base_pct` in [hummingbot/strategy/pure_market_making/pure_market_making.pyx:112-112]().

### Ping-Pong
A strategy mode where the bot only places a new order on one side (e.g., Ask) after an order on the opposite side (e.g., Bid) has been filled.
*   **Code Pointers**: `ping_pong_enabled` in [hummingbot/strategy/pure_market_making/pure_market_making.pyx:78-78]().

### Reservation Price
The "neutral" price at which a market maker is indifferent to buying or selling, adjusted for inventory risk.
*   **Implementation**: Core to the Avellaneda-Stoikov strategy.
*   **Code Pointers**: `_reservation_price` in [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:117-117]().

---

## System Concepts

### Connector
The abstraction layer that translates Hummingbot's internal commands (buy, sell, cancel) into exchange-specific API calls.
*   **Base Class**: `ExchangePyBase` in [hummingbot/connector/exchange_py_base.py:79-79]().
*   **Examples**: `XrplExchange` [hummingbot/connector/exchange/xrpl/xrpl_exchange.py:96-96](), `AscendExExchange` [hummingbot/connector/exchange/ascend_ex/ascend_ex_exchange.py:31-31]().

### In-Flight Order
An order that has been sent to the exchange but whose final state (Filled, Canceled, or Failed) has not yet been confirmed.
*   **Code Pointers**: `InFlightOrder` in [hummingbot/core/data_type/in_flight_order.py:87-87]().

### Order Tracker
A component within a connector or strategy that maintains the state of all active and recently completed orders.
*   **Code Pointers**: `ClientOrderTracker` in [hummingbot/connector/client_order_tracker.py:18-18](), `PureMarketMakingOrderTracker` in [hummingbot/strategy/pure_market_making/pure_market_making.pyx:96-96]().

### Clock & Tick
The synchronization mechanism that drives the execution loop of strategies. A "tick" is a single trigger of the `c_tick` method.
*   **Code Pointers**: `Clock` in `hummingbot/core/clock.pyx`, `c_tick` in [hummingbot/strategy/strategy_base.pyx]().

### Controller & Executor (V2)
In the Strategy V2 framework, **Controllers** contain the trading logic/signals, while **Executors** handle the lifecycle of specific orders or positions.
*   **Code Pointers**: `ControllerBase` in [hummingbot/strategy_v2/controllers/controller_base.py:14-14](), `ExecutorOrchestrator` in [hummingbot/strategy_v2/executors/executor_orchestrator.py:17-17]().

### Budget Checker
A utility used to verify if the bot has enough balance to place an order, considering transaction fees.
*   **Code Pointers**: `BudgetChecker` in [hummingbot/connector/budget_checker.py]().

### Rate Oracle
A global utility that provides exchange rates between different asset pairs, often used for global PnL reporting.
*   **Code Pointers**: `RateOracle` in `hummingbot/core/rate_oracle/rate_oracle.py`.

### Candles Feed
A data source providing OHLCV (Open, High, Low, Close, Volume) data for technical analysis.
*   **Code Pointers**: `CandlesBase` in `hummingbot/data_feed/candles_base.py`, initialized via `MarketDataProvider` [hummingbot/data_feed/market_data_provider.py:68-68]().

### Gateway
An external API server (written in TypeScript) that Hummingbot uses to interact with blockchain protocols and AMMs.
*   **Client**: `GatewayHttpClient` in [hummingbot/core/gateway/gateway_http_client.py:63-63]().

### Listen Key
A temporary token used to authenticate WebSocket user stream connections (common in CEXs like Binance).
*   **Code Pointers**: Handled in various `UserStreamDataSource` implementations.

### Position Mode & Hedge Mode
Settings for perpetual futures trading. **Hedge Mode** allows simultaneous Long and Short positions on the same pair.
*   **Code Pointers**: `PositionMode` enum in [hummingbot/core/data_type/common.py]().

---

## Infrastructure Terms

### mTLS (Mutual TLS)
The security protocol used to encrypt and authenticate communication between the Hummingbot client and the Gateway.
*   **Code Pointers**: Certificate loading in [hummingbot/core/gateway/gateway_http_client.py:115-127]().

### Cython (pyx/pxd)
Hummingbot uses Cython to compile performance-critical components (like the Strategy loop and OrderBook) into C++ extensions.
*   **Code Pointers**: `setup.py` handles the compilation [setup.py:139-143](). `.pyx` files contain implementation, `.pxd` files contain headers (e.g., [hummingbot/strategy/pure_market_making/pure_market_making.pxd]()).

### Conda Environment
The primary method for managing Python dependencies and the build environment.
*   **Configuration**: [setup/environment.yml:1-1]().

### Headless Mode
Running Hummingbot without the terminal UI, typically for server-side deployments.
*   **Code Pointers**: Triggered by specific flags in `bin/hummingbot.py`.

### Placeholder Mode
A state where a connector or configuration is defined but not fully initialized or active.
*   **Usage**: Often seen in `XRPL` domain placeholders [hummingbot/connector/exchange/xrpl/xrpl_constants.py:13-13]().

### TTLCache
A cache where entries expire after a certain Time-To-Live, used to prevent memory leaks in event tracking.
*   **Usage**: Frequently used in `ClientOrderTracker` to manage `lost_order` tracking.

### Lost Order
An order that the connector can no longer find on the exchange and has not received a definitive fill/cancel update for.
*   **Code Pointers**: `_is_order_not_found_during_status_update_error` in [hummingbot/connector/exchange/ascend_ex/ascend_ex_exchange.py:137-137]().

---

## Architecture Diagrams

### From Concept to Code: Order Lifecycle
The following diagram bridges the natural language concept of "Placing an Order" to the specific classes and files involved in the V1 Strategy framework.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Concept["Place a Market Making Order"]
    end

    subgraph "Code Entity Space"
        Strategy["PureMarketMakingStrategy<br/>(pure_market_making.pyx)"]
        Tracker["PureMarketMakingOrderTracker<br/>(pure_market_making.pyx)"]
        Connector["XrplExchange<br/>(xrpl_exchange.py)"]
        InFlight["InFlightOrder<br/>(in_flight_order.py)"]
        
        Concept --> Strategy
        Strategy -- "self._sb_order_tracker" --> Tracker
        Tracker -- "start_order_tracking()" --> InFlight
        Strategy -- "market.buy()" --> Connector
        Connector -- "execute_buy()" --> InFlight
    end
```
**Sources:** [hummingbot/strategy/pure_market_making/pure_market_making.pyx:96-97](), [hummingbot/connector/exchange/xrpl/xrpl_exchange.py:96-96](), [hummingbot/core/data_type/in_flight_order.py:87-87]().

### Strategy V2: Controller and Executor Orchestration
The relationship between logic controllers and the execution engine.

```mermaid
graph TD
    subgraph "Strategy V2 Layer"
        SV2["StrategyV2Base<br/>(strategy_v2_base.py)"]
        Controller["ControllerBase<br/>(controller_base.py)"]
        Orchestrator["ExecutorOrchestrator<br/>(executor_orchestrator.py)"]
    end

    subgraph "Execution Layer"
        Action["ExecutorAction<br/>(executor_actions.py)"]
        Executor["PositionExecutor<br/>(position_executor.py)"]
    end

    SV2 -- "update_controllers()" --> Controller
    Controller -- "propose_actions()" --> Action
    Action -- "queue" --> SV2
    SV2 -- "execute_actions()" --> Orchestrator
    Orchestrator -- "create_executor()" --> Executor
```
**Sources:** [hummingbot/strategy/strategy_v2_base.py:31-44](), [hummingbot/strategy_v2/executors/executor_orchestrator.py:17-32]().

### XRPL Specific Terms
| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Drops** | Smallest unit of XRP (10^-6). | [hummingbot/connector/exchange/xrpl/xrpl_constants.py:36-36]() |
| **Issued Currency** | Non-XRP assets on XRPL (IOUs). | [hummingbot/connector/exchange/xrpl/xrpl_exchange.py:24-24]() |
| **Ledger Offset** | Buffer used when querying ledger state to ensure finality. | [hummingbot/connector/exchange/xrpl/xrpl_constants.py:80-80]() |
| **Sequence Number** | A counter for account transactions to prevent replays and identify errors. | [hummingbot/connector/exchange/xrpl/xrpl_constants.py:109-109]() |

**Sources:** [hummingbot/connector/exchange/xrpl/xrpl_constants.py](), [hummingbot/connector/exchange/xrpl/xrpl_exchange.py]().