<!-- source: DeepWiki mcp.deepwiki.com · repo Drakkar-Software/OctoBot · page 3 Exchange Integration · fetched 2026-11-12 -->

# Exchange Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extra_requirements.txt](extra_requirements.txt)
- [packages/tentacles/Trading/Exchange/hollaex_autofilled/hollaex_autofilled_exchange.py](packages/tentacles/Trading/Exchange/hollaex_autofilled/hollaex_autofilled_exchange.py)
- [packages/trading/octobot_trading/enums.py](packages/trading/octobot_trading/enums.py)
- [packages/trading/octobot_trading/exchanges/__init__.py](packages/trading/octobot_trading/exchanges/__init__.py)
- [packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_client_util.py](packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_client_util.py)
- [packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_connector.py](packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_connector.py)
- [packages/trading/octobot_trading/exchanges/exchange_builder.py](packages/trading/octobot_trading/exchanges/exchange_builder.py)
- [packages/trading/octobot_trading/exchanges/exchange_factory.py](packages/trading/octobot_trading/exchanges/exchange_factory.py)
- [packages/trading/octobot_trading/exchanges/exchange_manager.py](packages/trading/octobot_trading/exchanges/exchange_manager.py)
- [packages/trading/octobot_trading/exchanges/types/rest_exchange.py](packages/trading/octobot_trading/exchanges/types/rest_exchange.py)
- [packages/trading/octobot_trading/exchanges/util/__init__.py](packages/trading/octobot_trading/exchanges/util/__init__.py)
- [packages/trading/octobot_trading/exchanges/util/exchange_util.py](packages/trading/octobot_trading/exchanges/util/exchange_util.py)
- [packages/trading/octobot_trading/modes/modes_util.py](packages/trading/octobot_trading/modes/modes_util.py)
- [packages/trading/octobot_trading/modes/script_keywords/basic_keywords/price.py](packages/trading/octobot_trading/modes/script_keywords/basic_keywords/price.py)
- [packages/trading/octobot_trading/personal_data/orders/types/limit/limit_order.py](packages/trading/octobot_trading/personal_data/orders/types/limit/limit_order.py)
- [packages/trading/requirements.txt](packages/trading/requirements.txt)
- [packages/trading/tests/exchanges/connectors/ccxt/test_ccxt_connector.py](packages/trading/tests/exchanges/connectors/ccxt/test_ccxt_connector.py)
- [packages/trading/tests/exchanges/implementations/test_default_rest_exchange.py](packages/trading/tests/exchanges/implementations/test_default_rest_exchange.py)
- [packages/trading/tests/exchanges/util/test_exchange_util.py](packages/trading/tests/exchanges/util/test_exchange_util.py)
- [packages/trading/tests_additional/real_exchanges/real_exchange_tester.py](packages/trading/tests_additional/real_exchanges/real_exchange_tester.py)

</details>



The **Exchange Integration** system is the foundation of OctoBot's trading capabilities. It provides a unified interface for interacting with various cryptocurrency exchanges, abstracting away the complexities of different API implementations (REST and WebSocket) and providing a consistent data model for the rest of the bot.

This system relies heavily on the [CCXT library](https://github.com/ccxt/ccxt) (specifically `octobot-ccxt`) for broad exchange support while offering a sophisticated simulation layer for risk-free testing and backtesting [packages/trading/requirements.txt:4-4]().

### Architecture Overview

The exchange integration is structured into several layers to ensure flexibility and maintainability:
1.  **Exchange Manager**: The high-level orchestrator that manages the lifecycle of exchange connections, storage, and associated traders [packages/trading/octobot_trading/exchanges/exchange_manager.py:39-96]().
2.  **Abstraction Layer**: Defines the standard interface for all exchange operations via `AbstractExchange` and `RestExchange` [packages/trading/octobot_trading/exchanges/types/rest_exchange.py:60-90]().
3.  **Connector Layer**: Implements the actual communication, primarily through the `CCXTConnector` which utilizes `ccxt.async_support` [packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_connector.py:20-61]().
4.  **Simulation Layer**: Provides a virtual exchange environment for paper trading and backtesting via `TraderSimulator` and `ExchangeSimulator` [packages/trading/octobot_trading/exchanges/__init__.py:120-135]().

#### Code Entity Mapping
The following diagram maps the logical components of the exchange system to their primary code entities.

**Exchange System Entity Map**
```mermaid
graph TD
    subgraph "ExchangeManagement"
        EM["ExchangeManager [octobot_trading/exchanges/exchange_manager.py]"]
        EXS["Exchanges [octobot_trading/exchanges/exchanges.py]"]
        EF["ExchangeFactory [octobot_trading/exchanges/exchange_factory.py]"]
    end

    subgraph "AbstractionAndConnectors"
        AE["AbstractExchange [octobot_trading/exchanges/abstract_exchange.py]"]
        RE["RestExchange [octobot_trading/exchanges/types/rest_exchange.py]"]
        CC["CCXTConnector [octobot_trading/exchanges/connectors/ccxt/ccxt_connector.py]"]
        CA["CCXTAdapter [octobot_trading/exchanges/connectors/ccxt/ccxt_adapter.py]"]
    end

    subgraph "DataAndPortfolio"
        EPD["ExchangePersonalData [octobot_trading/personal_data/exchange_personal_data.py]"]
        ESD["ExchangeSymbolsData [octobot_trading/exchange_data/exchange_symbols_data.py]"]
        SM["StorageManager [octobot_trading/storage/storage_manager.py]"]
    end

    EM --> EF
    EF --> RE
    RE -- "inherits" --> AE
    RE --> CC
    CC --> CA
    EM --> EPD
    EM --> ESD
    EM --> SM
```
**Sources:** [packages/trading/octobot_trading/exchanges/exchange_manager.py:39-96](), [packages/trading/octobot_trading/exchanges/types/rest_exchange.py:60-107](), [packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_connector.py:54-71](), [packages/trading/octobot_trading/exchanges/exchange_factory.py:50-57]()

---

### Exchange Abstraction & CCXT Connector
OctoBot uses a multi-level inheritance pattern to handle exchange diversity. The `ExchangeManager` initializes the exchange instances and manages their configuration, including proxy settings and market filters [packages/trading/octobot_trading/exchanges/exchange_manager.py:67-91]().

The `CCXTConnector` acts as the bridge to the CCXT library. It is responsible for:
*   **Initialization**: Loading markets, symbols, and timeframes while handling sandbox modes [packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_connector.py:98-111]().
*   **Client Creation**: Utilizing `ccxt.async_support.Exchange` to instantiate async CCXT clients [packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_connector.py:20-69](). The `ccxt_client_util.create_client` function handles the creation of authenticated or unauthenticated CCXT clients, applying proxy settings and credentials [packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_client_util.py:50-113]().
*   **Authentication**: Handling API keys and ensuring successful market fetches before allowing trading operations [packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_connector.py:113-130]().
*   **Data Adaptation**: Using `CCXTAdapter` to convert raw CCXT responses into OctoBot's internal formats [packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_connector.py:70-71]().

For details, see [Exchange Abstraction & CCXT Connector](#3.1).

---

### Exchange WebSocket Feeds & Real-Time Data
OctoBot supports real-time market data through WebSocket connections. The `WebSocketExchange` and `CCXTWebsocketConnector` enable the bot to receive live updates for tickers, order books, and trades [packages/trading/octobot_trading/exchanges/__init__.py:125-144]().

*   **Lifecycle**: The `ExchangeManager` manages the starting and stopping of WebSocket tasks [packages/trading/octobot_trading/exchanges/exchange_manager.py:109-122]().
*   **Feed Management**: Channels are managed through a factory that determines if data should be fetched via REST polling or WebSocket streams [packages/trading/octobot_trading/exchanges/exchange_websocket_factory.py:106-112]().

For details, see [Exchange WebSocket Feeds & Real-Time Data](#3.2).

---

### Exchange Simulator & Paper Trading
The simulation system allows OctoBot to operate without real funds. It is used in both **Paper Trading** (real-time simulation) and **Backtesting** (historical simulation).

**Data Flow in Simulation Mode**
```mermaid
graph LR
    subgraph "SimulatedEnvironment"
        TS["TraderSimulator [octobot_trading/exchanges/traders/trader_simulator.py]"]
        ES["ExchangeSimulator [octobot_trading/exchanges/implementations/exchange_simulator.py]"]
        ESC["ExchangeSimulatorConnector [octobot_trading/exchanges/connectors/exchange_simulator_connector.py]"]
    end
    
    subgraph "LogicComponents"
        OM["OrdersManager [octobot_trading/personal_data/orders/orders_manager.py]"]
        PM["PortfolioManager [octobot_trading/personal_data/portfolio/portfolio_manager.py]"]
    end

    ES --> ESC
    TS --> OM
    OM --> PM
    TS -- "Updates Portfolio" --> ES
```

*   **TraderSimulator**: Mirrors the behavior of a real trader, managing a virtual portfolio and simulating order fills [packages/trading/octobot_trading/exchanges/__init__.py:123-124]().
*   **ExchangeSimulator**: Replaces real exchange connectors with simulated ones that replay historical data or use live prices without API execution [packages/trading/octobot_trading/exchanges/implementations/__init__.py:133-134]().

For details, see [Exchange Simulator & Paper Trading](#3.3).

---

### Supported Exchanges & Testing
OctoBot supports a wide range of exchanges through specific "Tentacles" that can override default behavior.

| Exchange | Implementation Type | Key Features |
| :--- | :--- | :--- |
| **Binance** | `RestExchange` | Full spot and futures support via CCXT [packages/trading/tests/exchanges/connectors/ccxt/test_ccxt_connector.py:48-50]() |
| **Bybit** | `RestExchange` | Integrated with unified account support [packages/trading/octobot_trading/exchanges/exchange_manager.py:59-61]() |
| **Autofilled** | `MockedAutoFillRestExchange` | Support for dynamically discovered exchanges via specific tentacles [packages/trading/tests/exchanges/util/test_exchange_util.py:30-30]() |

To ensure reliability, OctoBot uses the `RealExchangeTester` framework. This allows developers to verify order placement, market status fetching, and ticker accuracy against live exchange APIs [packages/trading/tests_additional/real_exchanges/real_exchange_tester.py:161-187](). The `TickerRequiredExpectations` dataclass defines expected data completeness for tickers, ensuring consistent data quality across exchanges [packages/trading/tests_additional/real_exchanges/real_exchange_tester.py:46-61]().

For details, see [Supported Exchanges & Testing](#3.4).

**Sources:** [packages/trading/octobot_trading/exchanges/exchange_manager.py:39-122](), [packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_connector.py:54-130](), [packages/trading/octobot_trading/exchanges/types/rest_exchange.py:60-107](), [packages/trading/tests_additional/real_exchanges/real_exchange_tester.py:161-187](), [packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_client_util.py:50-113](), [packages/trading/tests_additional/real_exchanges/real_exchange_tester.py:46-61]()

---

