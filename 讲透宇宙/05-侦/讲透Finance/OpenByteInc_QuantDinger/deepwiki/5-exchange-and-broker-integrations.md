<!-- source: DeepWiki mcp.deepwiki.com · repo OpenByteInc/QuantDinger · page 5 Exchange and Broker Integrations · fetched 2026-11-12 -->

# Exchange and Broker Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend_api_python/app/data_sources/rate_limiter.py](backend_api_python/app/data_sources/rate_limiter.py)
- [backend_api_python/app/data_sources/tencent.py](backend_api_python/app/data_sources/tencent.py)
- [backend_api_python/app/routes/credentials.py](backend_api_python/app/routes/credentials.py)
- [backend_api_python/app/services/live_trading/base.py](backend_api_python/app/services/live_trading/base.py)
- [backend_api_python/app/services/live_trading/binance.py](backend_api_python/app/services/live_trading/binance.py)
- [backend_api_python/app/services/live_trading/binance_spot.py](backend_api_python/app/services/live_trading/binance_spot.py)
- [backend_api_python/app/services/live_trading/bitget.py](backend_api_python/app/services/live_trading/bitget.py)
- [backend_api_python/app/services/live_trading/bitget_spot.py](backend_api_python/app/services/live_trading/bitget_spot.py)
- [backend_api_python/app/services/live_trading/bybit.py](backend_api_python/app/services/live_trading/bybit.py)
- [backend_api_python/app/services/live_trading/execution.py](backend_api_python/app/services/live_trading/execution.py)
- [backend_api_python/app/services/live_trading/factory.py](backend_api_python/app/services/live_trading/factory.py)
- [backend_api_python/app/services/live_trading/okx.py](backend_api_python/app/services/live_trading/okx.py)
- [backend_api_python/app/services/live_trading/symbols.py](backend_api_python/app/services/live_trading/symbols.py)
- [backend_api_python/app/services/portfolio_monitor.py](backend_api_python/app/services/portfolio_monitor.py)
- [backend_api_python/tests/test_bitget_spot_sizing.py](backend_api_python/tests/test_bitget_spot_sizing.py)
- [backend_api_python/tests/test_exchange_fee_rate_params.py](backend_api_python/tests/test_exchange_fee_rate_params.py)
- [backend_api_python/tests/test_okx_fee_rate.py](backend_api_python/tests/test_okx_fee_rate.py)

</details>



QuantDinger provides a unified live trading adapter layer that abstracts the complexities of different exchange and broker APIs. This layer is responsible for normalizing order placement, position queries, and fill reconciliation across a variety of crypto exchanges and traditional financial brokers.

## Live Trading Adapter Architecture

The integration layer is built around a factory pattern that instantiates specialized clients based on user credentials. These clients inherit from a common base and implement a standardized interface to ensure that the strategy engine can interact with any supported venue without platform-specific logic.

### Base Interface and REST Client
The `BaseRestClient` provides the foundational logic for all direct exchange connections, handling low-level concerns such as SSL verification, timeout management, and file descriptor exhaustion guards.

*   **Standardized Results**: Adapters return `LiveOrderResult` objects containing normalized fields like `filled` quantity and `avg_price` [backend_api_python/app/services/live_trading/base.py:89-95]().
*   **Resource Protection**: The system includes specific checks for file descriptor exhaustion to prevent cascading failures during high-frequency trading [backend_api_python/app/services/live_trading/base.py:102-108]().
*   **Security**: All clients ensure that sensitive headers are Latin-1 compatible to prevent crashes in the underlying HTTP libraries [backend_api_python/app/services/live_trading/base.py:154-163]().

### Client Factory and Environment Management
The `create_client` factory is the entry point for generating trading adapters. It handles the mapping between internal exchange IDs and their respective implementation classes [backend_api_python/app/services/live_trading/factory.py:212-250]().

*   **Environment Detection**: The system distinguishes between `live`, `demo` (paper trading), and `testnet` environments based on the provided configuration [backend_api_python/app/services/live_trading/factory.py:80-123]().
*   **Market Scope**: Supports filtering by `spot`, `swap` (perpetual futures), or `both` [backend_api_python/app/services/live_trading/factory.py:125-132]().

### Logic Flow: Strategy to Exchange
The following diagram illustrates how a generic order intent from a strategy is processed through the factory and normalized by the specific adapter.

**Order Execution Flow**
```mermaid
graph TD
    subgraph "Strategy Space"
        A["OrderIntent"] --> B["PendingOrderWorker"]
    end

    subgraph "Adapter Layer"
        B --> C["factory.create_client()"]
        C --> D["BaseRestClient Implementation"]
        D --> E["_dec_str() / _floor_to_step()"]
    end

    subgraph "Exchange Space"
        E --> F["Binance / OKX / IBKR API"]
    end

    style D stroke-width:2px
    style C stroke-width:2px
```
**Sources:** [backend_api_python/app/services/live_trading/factory.py:212-220](), [backend_api_python/app/services/live_trading/base.py:111-120]()

## Normalization and Precision Handling

A critical role of the adapters is normalizing quantities and prices to meet strict exchange requirements (e.g., `LOT_SIZE` or `PRICE_FILTER`).

*   **Precision Control**: Each adapter implements `_dec_str` to convert Python `Decimal` objects into strings with the exact precision required by the exchange, avoiding scientific notation that many APIs reject [backend_api_python/app/services/live_trading/binance.py:61-105]().
*   **Step Size Rounding**: The `_floor_to_step` utility ensures that order quantities are rounded down to the nearest valid increment allowed by the exchange [backend_api_python/app/services/live_trading/okx.py:172-180]().
*   **Symbol Normalization**: Adapters use a centralized `symbols.py` utility to convert internal symbol formats (e.g., `BTC/USDT:USDT`) into exchange-specific strings like `BTCUSDT` or `BTC-USDT-SWAP` [backend_api_python/tests/test_exchange_fee_rate_params.py:24-35]().

## Supported Integrations

QuantDinger categorizes its integrations into Crypto Exchanges and Traditional Brokers.

### Crypto Exchange Adapters
These adapters connect directly to REST and WebSocket APIs for high-speed execution and real-time data.
*   **Binance**: Supports both Spot and USDT-M Futures [backend_api_python/app/services/live_trading/binance.py:24-30]().
*   **OKX**: Specialized for perpetual swap orders with support for simulated trading modes [backend_api_python/app/services/live_trading/okx.py:25-56]().
*   **Bitget**: Separate implementations for Spot and "Mix" (Futures) contracts [backend_api_python/app/services/live_trading/bitget.py:26-38]().
*   **Bybit**: V5 API implementation for unified account support [backend_api_python/app/services/live_trading/bybit.py:27-41]().

For implementation details on order placement and fee handling for these venues, see [Crypto Exchange Adapters](#5.1).

### Stock and Futures Broker Adapters
Traditional brokerages often require specialized session management and different order types (e.g., fractional shares or bracket orders).
*   **Interactive Brokers (IBKR)**: Managed via `ib_insync` with support for TWS/Gateway socket connections.
*   **Alpaca**: REST-based integration for US equities and crypto with native paper trading support.

For details on broker session management and asset-specific quirks, see [Stock and Futures Broker Adapters](#5.2).

## Entity Mapping

The following diagram maps the logical concepts used in the documentation to the specific Python classes and files in the codebase.

**Code Entity Map**
```mermaid
classDiagram
    class "BaseRestClient" {
        <<File: base.py>>
        _request()
        _now_ms()
    }
    class "BinanceFuturesClient" {
        <<File: binance.py>>
        place_order()
        get_position()
    }
    class "OkxClient" {
        <<File: okx.py>>
        set_leverage()
        _dec_str()
    }
    class "factory.py" {
        create_client()
        exchange_trading_environment()
    }

    "BaseRestClient" <|-- "BinanceFuturesClient"
    "BaseRestClient" <|-- "OkxClient"
    "factory.py" ..> "BaseRestClient" : creates
```
**Sources:** [backend_api_python/app/services/live_trading/base.py:111-115](), [backend_api_python/app/services/live_trading/factory.py:212-215](), [backend_api_python/app/services/live_trading/binance.py:24-27](), [backend_api_python/app/services/live_trading/okx.py:25-27]()

---

**Sources:**
- `BaseRestClient` and `LiveOrderResult`: [backend_api_python/app/services/live_trading/base.py:89-120]()
- Factory Logic: [backend_api_python/app/services/live_trading/factory.py:1-250]()
- Precision Logic: [backend_api_python/app/services/live_trading/binance.py:61-105]()
- Fee Rate Normalization: [backend_api_python/tests/test_exchange_fee_rate_params.py:1-126]()

---

