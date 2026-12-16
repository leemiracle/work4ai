<!-- source: DeepWiki mcp.deepwiki.com · repo hummingbot/hummingbot · page 4 Exchange Connectors · fetched 2026-11-12 -->

# Exchange Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/connector/client_order_tracker.py](hummingbot/connector/client_order_tracker.py)
- [hummingbot/connector/exchange/ascend_ex/ascend_ex_exchange.py](hummingbot/connector/exchange/ascend_ex/ascend_ex_exchange.py)
- [hummingbot/connector/exchange/okx/okx_api_order_book_data_source.py](hummingbot/connector/exchange/okx/okx_api_order_book_data_source.py)
- [hummingbot/connector/exchange/okx/okx_api_user_stream_data_source.py](hummingbot/connector/exchange/okx/okx_api_user_stream_data_source.py)
- [hummingbot/connector/exchange/okx/okx_constants.py](hummingbot/connector/exchange/okx/okx_constants.py)
- [hummingbot/connector/exchange/okx/okx_exchange.py](hummingbot/connector/exchange/okx/okx_exchange.py)
- [hummingbot/connector/exchange/okx/okx_utils.py](hummingbot/connector/exchange/okx/okx_utils.py)
- [hummingbot/connector/exchange/okx/okx_web_utils.py](hummingbot/connector/exchange/okx/okx_web_utils.py)
- [hummingbot/connector/exchange_py_base.py](hummingbot/connector/exchange_py_base.py)
- [hummingbot/connector/in_flight_order_base.pyx](hummingbot/connector/in_flight_order_base.pyx)
- [hummingbot/connector/test_support/exchange_connector_test.py](hummingbot/connector/test_support/exchange_connector_test.py)
- [hummingbot/core/data_type/in_flight_order.py](hummingbot/core/data_type/in_flight_order.py)
- [test/hummingbot/connector/exchange/ascend_ex/test_ascend_ex_exchange.py](test/hummingbot/connector/exchange/ascend_ex/test_ascend_ex_exchange.py)
- [test/hummingbot/connector/exchange/okx/test_okx_exchange.py](test/hummingbot/connector/exchange/okx/test_okx_exchange.py)
- [test/hummingbot/connector/test_client_order_tracker.py](test/hummingbot/connector/test_client_order_tracker.py)
- [test/hummingbot/core/data_type/test_in_flight_order.py](test/hummingbot/core/data_type/test_in_flight_order.py)

</details>



## Overview

Exchange connectors provide the abstraction layer between Hummingbot strategies and cryptocurrency exchanges. Each connector translates exchange-specific API protocols into Hummingbot's unified event-driven interface, enabling strategies to trade across multiple venues using consistent methods regardless of the underlying exchange implementation.

Hummingbot supports two fundamentally different connector architectures:

1.  **CEX (Centralized Exchange) Connectors** - Direct API integration with centralized exchanges like Binance, Bybit, and OKX. These connectors implement REST and WebSocket protocols specific to each exchange.
2.  **DEX (Decentralized Exchange) Connectors** - Integration with blockchain-based exchanges through the Gateway middleware service. These connectors interact with smart contracts on various blockchains.

This page provides an architectural overview of the connector system. For detailed implementations:
*   [Connector Architecture](#4.1) — Shared framework: `ExchangePyBase`, `ClientOrderTracker`, `InFlightOrder` lifecycle, and data source patterns.
*   [Binance Connectors](#4.2) — Binance spot and perpetual connector implementations.
*   [Bybit Perpetual Connector](#4.3) — Linear/non-linear derivative connector with `WebSocketAdaptor`.
*   [XRPL Connector](#4.4) — Direct blockchain connector using `XRPLNodePool` and `XRPLWorkerPoolManager`.
*   [Paper Trade Exchange](#4.5) — Simulated trading via `PaperTradeExchange`.
*   [Hyperliquid Connector](#4.6) — Spot and perpetual with Ethereum wallet L1 action signing.
*   [OKX Perpetual Connector](#4.7) — `OkxPerpetualDerivative` with HEDGE/ONEWAY position modes.
*   [Gate.io Connector](#4.8) — `GateIoExchange` with dynamic WebSocket subscribe/unsubscribe.
*   [NDAX Connector](#4.9) — Custom `NdaxWebSocketAdaptor` message format and session token auth.
*   [Additional Connectors](#4.10) — Survey of remaining connectors including Injective V2, dYdX V4, Coinbase, Kraken, and more.

**Sources:** [hummingbot/connector/exchange_py_base.py:37-85](), [hummingbot/connector/exchange/ascend_ex/ascend_ex_exchange.py:31-50]()

---

## CEX vs DEX Connector Paths

Hummingbot routes trading operations through two distinct architectural paths depending on the connector type:

**Title: CEX vs DEX Connector Architecture Paths**

```mermaid
graph TB
    Strategy["StrategyBase / StrategyV2Base"]
    
    subgraph "CEX_Path_-_Direct_API_Integration"
        CEXConnector["ExchangePyBase / PerpetualDerivativePyBase"]
        
        subgraph "CEX_Components"
            CEXAuth["AuthBase Implementation<br/>(e.g., OkxAuth, AscendExAuth)"]
            CEXOrderBook["OrderBookTrackerDataSource<br/>(WebSocket + REST)"]
            CEXUserStream["UserStreamTrackerDataSource<br/>(Authenticated WS)"]
            CEXWebFactory["WebAssistantsFactory<br/>(Throttled REST/WS)"]
        end
        
        CEXConnector --> CEXAuth
        CEXConnector --> CEXOrderBook
        CEXConnector --> CEXUserStream
        CEXConnector --> CEXWebFactory
        
        CEXWebFactory --> ExchangeAPI["Exchange REST API"]
        CEXOrderBook --> ExchangeWS["Public WebSocket"]
        CEXUserStream --> ExchangeWS
    end
    
    subgraph "DEX_Path_-_Gateway_Mediated"
        GatewayConnector["GatewayBase Implementation"]
        GatewayClient["GatewayHttpClient"]
        
        GatewayConnector --> GatewayClient
        GatewayClient --> GatewayService["Gateway Service<br/>(External HTTP service)"]
        GatewayService --> Blockchain["Blockchain Networks<br/>(Ethereum, Solana, etc.)"]
    end
    
    Strategy --> CEXConnector
    Strategy --> GatewayConnector
```

**Sources:** [hummingbot/connector/exchange_py_base.py:69-84](), [hummingbot/connector/exchange/ascend_ex/ascend_ex_exchange.py:159-175]()

---

## Connector Class Hierarchy

The connector system is organized in a class hierarchy that provides increasingly specialized functionality for different market types.

**Title: Connector Class Hierarchy (ExchangePyBase to Derivatives)**

```mermaid
graph TB
    ConnectorBase["ConnectorBase"]
    ExchangeBase["ExchangeBase"]
    ExchangePyBase["ExchangePyBase"]
    PerpetualDerivativePyBase["PerpetualDerivativePyBase"]

    AscendExExchange["AscendExExchange<br/>(exchange/ascend_ex/)"]
    OkxExchange["OkxExchange<br/>(exchange/okx/)"]
    
    BinancePerp["BinancePerpetualDerivative<br/>(derivative/binance_perpetual/)"]
    OkxPerp["OkxPerpetualDerivative<br/>(derivative/okx_perpetual/)"]

    ConnectorBase --> ExchangeBase
    ExchangeBase --> ExchangePyBase
    ExchangePyBase --> AscendExExchange
    ExchangePyBase --> OkxExchange
    ExchangePyBase --> PerpetualDerivativePyBase
    PerpetualDerivativePyBase --> BinancePerp
    PerpetualDerivativePyBase --> OkxPerp
```

### ExchangePyBase — Shared CEX Framework
`ExchangePyBase` ([hummingbot/connector/exchange_py_base.py:37-44]()) is the primary base class for centralized exchange connectors. It provides:

| Feature | Code Entity |
| :--- | :--- |
| **Order Tracking** | `ClientOrderTracker` manages `InFlightOrder` states [hummingbot/connector/exchange_py_base.py:83-83]() |
| **Time Sync** | `TimeSynchronizer` handles exchange-client clock drift [hummingbot/connector/exchange_py_base.py:63-63]() |
| **Rate Limiting** | `AsyncThrottler` enforces `rate_limits_rules` [hummingbot/connector/exchange_py_base.py:64-66]() |
| **Web Connectivity** | `WebAssistantsFactory` builds REST and WS assistants [hummingbot/connector/exchange_py_base.py:71-71]() |
| **Data Sources** | `OrderBookTrackerDataSource` and `UserStreamTrackerDataSource` [hummingbot/connector/exchange_py_base.py:74-81]() |

**Sources:** [hummingbot/connector/exchange_py_base.py:37-84]()

---

## Order Lifecycle Overview

The order lifecycle is managed through `InFlightOrder` objects and updated via `OrderUpdate` or `TradeUpdate` events received from the exchange.

**Title: Order Lifecycle Code Entities**

```mermaid
sequenceDiagram
    participant S as Strategy
    participant C as Connector (ExchangePyBase)
    participant T as ClientOrderTracker
    participant E as Exchange API

    S->>C: buy(amount, price, ...)
    C->>E: _place_order()
    C->>T: start_tracking_order(InFlightOrder)
    E-->>C: Order Confirmation (REST/WS)
    C->>T: process_order_update(OrderUpdate)
    T->>T: Update InFlightOrder.current_state
    Note over T: State: PENDING_CREATE -> OPEN
    E-->>C: Trade Fill (WS UserStream)
    C->>T: process_trade_update(TradeUpdate)
    T->>T: Update executed_amount_base
    Note over T: State: OPEN -> FILLED
    T-->>S: MarketEvent.BuyOrderCompleted
```

### Key Order Entities
*   **`InFlightOrder`**: The source of truth for an order's current state, including `executed_amount_base`, `executed_amount_quote`, and `order_fills` [hummingbot/core/data_type/in_flight_order.py:87-121]().
*   **`OrderUpdate`**: A `NamedTuple` containing state changes (e.g., `OrderState.OPEN`, `OrderState.FILLED`) [hummingbot/core/data_type/in_flight_order.py:35-41]().
*   **`TradeUpdate`**: A `NamedTuple` containing specific fill details like `fill_price`, `fill_base_amount`, and `fee` [hummingbot/core/data_type/in_flight_order.py:44-54]().
*   **`ClientOrderTracker`**: Orchestrates updates and maintains the `active_orders` and `cached_orders` maps [hummingbot/connector/client_order_tracker.py:45-63]().

**Sources:** [hummingbot/core/data_type/in_flight_order.py:21-54](), [hummingbot/connector/client_order_tracker.py:32-63]()

---

## Real-Time Data Feeds

Connectors maintain two primary data streams to ensure the strategy has a real-time view of the market and account.

### Order Book Streams (Public)
`OrderBookTrackerDataSource` implementations handle public market data by fetching snapshots via REST and subscribing to WebSocket diff/depth channels for incremental updates.
*   **Snapshot**: Fetches the full order book to initialize state.
*   **Diff Streams**: Applies incremental updates to the local order book.
*   **Trade Streams**: Tracks public trade events for the latest market price.

### User Account Streams (Private)
`UserStreamTrackerDataSource` implementations handle authenticated private data:
*   **Authentication**: Uses `AuthBase` (e.g., `OkxAuth`, `AscendExAuth`) to sign WebSocket subscription requests [hummingbot/connector/exchange/okx/okx_exchange.py:51-56]().
*   **Events**: Listens for execution reports, balance updates, and position changes.
*   **Normalization**: Translates exchange-specific JSON payloads into unified `OrderUpdate` and `TradeUpdate` objects [hummingbot/core/data_type/in_flight_order.py:61-74]().

**Sources:** [hummingbot/connector/exchange/okx/okx_exchange.py:132-142](), [hummingbot/connector/exchange/ascend_ex/ascend_ex_exchange.py:162-175]()

---

## Connector Configuration

Each connector requires a specific set of credentials and parameters defined in its constructor.

| Connector | Key Parameters | Path |
| :--- | :--- | :--- |
| **AscendEx** | `api_key`, `secret_key`, `group_id` | [hummingbot/connector/exchange/ascend_ex/ascend_ex_exchange.py:41-60]() |
| **OKX** | `api_key`, `secret_key`, `passphrase` | [hummingbot/connector/exchange/okx/okx_exchange.py:29-48]() |

**Sources:** [hummingbot/connector/exchange/ascend_ex/ascend_ex_exchange.py:41-60](), [hummingbot/connector/exchange/okx/okx_exchange.py:29-48]()

---

