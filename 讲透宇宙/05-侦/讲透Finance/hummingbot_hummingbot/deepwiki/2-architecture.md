<!-- source: DeepWiki mcp.deepwiki.com · repo hummingbot/hummingbot · page 2 Architecture · fetched 2026-11-12 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/client/command/__init__.py](hummingbot/client/command/__init__.py)
- [hummingbot/client/command/balance_command.py](hummingbot/client/command/balance_command.py)
- [hummingbot/client/command/config_command.py](hummingbot/client/command/config_command.py)
- [hummingbot/client/command/connect_command.py](hummingbot/client/command/connect_command.py)
- [hummingbot/client/command/create_command.py](hummingbot/client/command/create_command.py)
- [hummingbot/client/command/exit_command.py](hummingbot/client/command/exit_command.py)
- [hummingbot/client/command/gateway_api_manager.py](hummingbot/client/command/gateway_api_manager.py)
- [hummingbot/client/command/gateway_command.py](hummingbot/client/command/gateway_command.py)
- [hummingbot/client/command/import_command.py](hummingbot/client/command/import_command.py)
- [hummingbot/client/command/lphistory_command.py](hummingbot/client/command/lphistory_command.py)
- [hummingbot/client/command/mqtt_command.py](hummingbot/client/command/mqtt_command.py)
- [hummingbot/client/command/start_command.py](hummingbot/client/command/start_command.py)
- [hummingbot/client/command/status_command.py](hummingbot/client/command/status_command.py)
- [hummingbot/client/command/stop_command.py](hummingbot/client/command/stop_command.py)
- [hummingbot/client/config/config_helpers.py](hummingbot/client/config/config_helpers.py)
- [hummingbot/client/config/global_config_map.py](hummingbot/client/config/global_config_map.py)
- [hummingbot/client/config/security.py](hummingbot/client/config/security.py)
- [hummingbot/client/hummingbot_application.py](hummingbot/client/hummingbot_application.py)
- [hummingbot/client/settings.py](hummingbot/client/settings.py)
- [hummingbot/client/ui/completer.py](hummingbot/client/ui/completer.py)
- [hummingbot/client/ui/parser.py](hummingbot/client/ui/parser.py)
- [hummingbot/connector/__init__.py](hummingbot/connector/__init__.py)
- [hummingbot/connector/connector_base.pxd](hummingbot/connector/connector_base.pxd)
- [hummingbot/connector/connector_base.pyx](hummingbot/connector/connector_base.pyx)
- [hummingbot/connector/exchange_base.pxd](hummingbot/connector/exchange_base.pxd)
- [hummingbot/connector/exchange_base.pyx](hummingbot/connector/exchange_base.pyx)
- [hummingbot/connector/markets_recorder.py](hummingbot/connector/markets_recorder.py)
- [hummingbot/core/connector_manager.py](hummingbot/core/connector_manager.py)
- [hummingbot/core/event/events.py](hummingbot/core/event/events.py)
- [hummingbot/core/gateway/__init__.py](hummingbot/core/gateway/__init__.py)
- [hummingbot/core/gateway/gateway_http_client.py](hummingbot/core/gateway/gateway_http_client.py)
- [hummingbot/core/trading_core.py](hummingbot/core/trading_core.py)
- [hummingbot/core/utils/async_call_scheduler.py](hummingbot/core/utils/async_call_scheduler.py)
- [hummingbot/core/utils/gateway_config_utils.py](hummingbot/core/utils/gateway_config_utils.py)
- [hummingbot/core/utils/trading_pair_fetcher.py](hummingbot/core/utils/trading_pair_fetcher.py)
- [hummingbot/model/__init__.py](hummingbot/model/__init__.py)
- [hummingbot/model/range_position_collected_fees.py](hummingbot/model/range_position_collected_fees.py)
- [hummingbot/model/range_position_update.py](hummingbot/model/range_position_update.py)
- [hummingbot/remote_iface/messages.py](hummingbot/remote_iface/messages.py)
- [hummingbot/remote_iface/mqtt.py](hummingbot/remote_iface/mqtt.py)
- [hummingbot/user/user_balances.py](hummingbot/user/user_balances.py)
- [test/hummingbot/client/command/test_mqtt_command.py](test/hummingbot/client/command/test_mqtt_command.py)
- [test/hummingbot/client/config/test_security.py](test/hummingbot/client/config/test_security.py)
- [test/hummingbot/core/test_connector_manager.py](test/hummingbot/core/test_connector_manager.py)
- [test/hummingbot/core/test_trading_core.py](test/hummingbot/core/test_trading_core.py)
- [test/hummingbot/remote_iface/test_mqtt.py](test/hummingbot/remote_iface/test_mqtt.py)
- [test/mock/mock_mqtt_server.py](test/mock/mock_mqtt_server.py)

</details>



This document provides a high-level overview of Hummingbot's layered architecture. The system is organized into five distinct layers, each with specific responsibilities. This modular design enables clear separation of concerns and independent evolution of components.

For detailed information on specific subsystems:
- **Application Framework** ([Application Framework](#2.1)): `HummingbotApplication`, `TradingCore`, and runtime orchestration.
- **Event System** ([Event System](#2.2)): Event-driven messaging between components using the `PubSub` mechanism.
- **Configuration System** ([Configuration System](#2.3)): Settings management, encryption via `Security`, and Pydantic-based validation.
- **Strategy Framework** ([Strategy Framework](#2.4)): V1 `StrategyBase`, `OrderTracker`, and the tick-based execution model.
- **Strategy V2 Framework** ([Strategy V2 Framework](#2.5)): V2 `StrategyV2Base`, `ControllerBase`, and `Executor` orchestration.
- **Remote Interface (MQTT)** ([Remote Interface (MQTT)](#2.6)): External control bridge via `MQTTGateway`.

---

## Five-Layer Architecture

Hummingbot follows a layered architecture where each layer has well-defined responsibilities and interacts primarily with adjacent layers.

**Diagram: Hummingbot's Five-Layer Architecture**

```mermaid
graph TB
    subgraph Layer1["Layer 1: Build & Deployment"]
        setup["setup.py<br/>Cython compilation"]
        conda["Conda environment<br/>environment.yml"]
        docker["Docker images<br/>Dockerfile"]
    end
    
    subgraph Layer2["Layer 2: Application Entry & CLI"]
        entry["bin/hummingbot.py<br/>bin/hummingbot_quickstart.py"]
        app["HummingbotApplication<br/>hummingbot_application.py"]
        core["TradingCore<br/>trading_core.py"]
        cli["HummingbotCLI<br/>hummingbot_cli.py"]
        parser["ThrowingArgumentParser<br/>parser.py"]
        commands["Command classes<br/>client/command/*.py"]
    end
    
    subgraph Layer3["Layer 3: Strategy Framework"]
        stratbase["StrategyBase / StrategyV2Base"]
        ordertrack["OrderTracker / ClientOrderTracker"]
        concrete["Concrete strategies & Controllers"]
    end
    
    subgraph Layer4["Layer 4: Connector Layer"]
        connbase["ConnectorBase / ExchangePyBase"]
        cex["CEX Connectors<br/>Binance, OKX, Bybit"]
        gateway["Gateway Connectors<br/>Uniswap, Jupiter, PancakeSwap"]
        dex["Direct DEX Connectors<br/>XrplExchange, Hyperliquid"]
    end
    
    subgraph Layer5["Layer 5: Market Data & Execution"]
        data["Market data feeds<br/>OrderBookTracker<br/>CandlesFeed"]
        exec["Trade execution<br/>Order placement<br/>Fill processing"]
    end
    
    setup --> conda
    conda --> docker
    docker --> entry
    entry --> app
    app --> core
    app --> cli
    cli --> parser
    parser --> commands
    commands --> stratbase
    stratbase --> ordertrack
    stratbase --> concrete
    concrete --> connbase
    connbase --> cex
    connbase --> gateway
    connbase --> dex
    cex --> data
    gateway --> data
    dex --> data
    data --> exec
```

**Sources:** [hummingbot/client/hummingbot_application.py:39-106](), [hummingbot/core/trading_core.py:1-50](), [hummingbot/client/ui/parser.py:11-40]()

### Layer 1: Build & Deployment
The build layer handles packaging, compilation, and deployment:
- **Cython compilation**: Performance-critical `.pyx` files are compiled to C extensions to minimize latency in the trading loop.
- **Docker images**: Multi-stage builds provide a consistent environment for both local development and cloud deployment.

### Layer 2: Application Entry & CLI
The application layer provides user interfaces and orchestration:
- **`HummingbotApplication`**: The main singleton that manages the UI, configuration loading, and the `TradingCore` instance [hummingbot/client/hummingbot_application.py:39-57]().
- **`TradingCore`**: A non-UI component that manages the lifecycle of strategies, connectors, and the execution clock [hummingbot/core/trading_core.py:28-60]().
- **`HummingbotCLI`**: Terminal UI built with `prompt_toolkit`, handling user input and log display [hummingbot/client/ui/hummingbot_cli.py:1-105]().
- **`ThrowingArgumentParser`**: A specialized `argparse` implementation used to route CLI commands to their respective handlers [hummingbot/client/ui/parser.py:11-40]().

### Layer 3: Strategy Framework
The strategy layer implements trading logic. Hummingbot supports two frameworks:
- **V1 (Legacy)**: Uses `StrategyBase` (Cython) for high-performance, tick-based logic.
- **V2 (Modern)**: Uses `StrategyV2Base` and a controller-executor pattern for more modular and backtestable logic [hummingbot/client/ui/completer.py:31-31]().

### Layer 4: Connector Layer
The connector layer abstracts exchange and blockchain interactions:
- **`ExchangeBase`**: The base class for exchange connectors, providing standardized methods for order management and balance tracking [hummingbot/client/hummingbot_application.py:27-27]().
- **Gateway**: A middleware service that bridges Hummingbot to decentralized exchanges (DEXs) via a REST API [hummingbot/core/gateway/gateway_http_client.py:63-97]().

### Layer 5: Market Data & Execution
- **`RateOracle`**: Aggregates prices from multiple sources for cross-asset valuation [hummingbot/client/command/start_command.py:71-77]().
- **`CandlesFeed`**: Provides historical and real-time OHLCV data for technical analysis.

---

## Central Orchestrator: HummingbotApplication

`HummingbotApplication` uses the mixin pattern, inheriting from modular command classes to provide CLI functionality while delegating heavy lifting to `TradingCore`.

**Diagram: HummingbotApplication Component Structure**

```mermaid
graph TB
    HBApp["HummingbotApplication<br/>hummingbot_application.py"]
    
    subgraph Commands["Command Mixins (Multiple Inheritance)"]
        balance["BalanceCommand"]
        config["ConfigCommand"]
        connect["ConnectCommand"]
        start["StartCommand"]
        gateway["GatewayCommand"]
    end
    
    subgraph CoreComponents["Core Instance Variables"]
        trading["self.trading_core<br/>TradingCore"]
        clientcfg["self.client_config_map<br/>ClientConfigAdapter"]
        cli["self.app<br/>HummingbotCLI"]
        parser["self.parser<br/>ThrowingArgumentParser"]
        mqtt["self._mqtt<br/>MQTTGateway"]
    end
    
    HBApp --> balance
    HBApp --> config
    HBApp --> connect
    HBApp --> start
    HBApp --> gateway
    
    HBApp --> trading
    HBApp --> clientcfg
    HBApp --> cli
    HBApp --> parser
    HBApp --> mqtt
```

**Sources:** [hummingbot/client/hummingbot_application.py:39-106](), [hummingbot/client/command/gateway_command.py:36-68](), [hummingbot/client/command/start_command.py:20-50]()

### Key Responsibilities

| Responsibility | Implementation | Code Reference |
|---------------|----------------|----------------|
| **Initialization** | Creates UI components, loads configuration | [hummingbot/client/hummingbot_application.py:59-106]() |
| **Command routing** | Parses commands and delegates to handlers | [hummingbot/client/hummingbot_application.py:164-209]() |
| **Mode support** | Interactive CLI and headless MQTT modes | [hummingbot/client/hummingbot_application.py:63-94]() |
| **Gateway Management**| Orchestrates SSL certs and DEX connectivity | [hummingbot/client/command/gateway_command.py:105-133]() |

---

## Connector Discovery and Registry

The `AllConnectorSettings` class provides a dynamic registry of all available connectors by scanning the codebase at runtime.

**Diagram: Connector Discovery and Metadata Extraction**

```mermaid
graph LR
    scan["AllConnectorSettings.get_connector_settings()"]
    
    subgraph Discovery["Directory Scanning"]
        scandir["scandir('hummingbot/connector/')"]
        typedirs["Find: exchange, derivative, gateway dirs"]
    end
    
    subgraph Metadata["Metadata Extraction"]
        setting["ConnectorSetting NamedTuple"]
        clob["uses_clob_connector()"]
        gw["uses_gateway_generic_connector()"]
    end
    
    scan --> scandir
    scandir --> typedirs
    typedirs --> setting
    setting --> clob
    setting --> gw
```

**Sources:** [hummingbot/client/settings.py:73-127](), [hummingbot/client/settings.py:147-175]()

### ConnectorSetting Structure

Each connector is represented by a `ConnectorSetting` named tuple [hummingbot/client/settings.py:73-88]():

| Field | Purpose |
|-------|---------|
| `name` | Connector identifier (e.g., "binance", "uniswap_ethereum_mainnet") |
| `type` | `ConnectorType` enum (CLOB_SPOT, CLOB_PERP, GATEWAY_DEX) [hummingbot/client/settings.py:57-68]() |
| `trade_fee_schema` | Default fee structure for the exchange |
| `config_keys` | Configuration model (API keys, etc.) |
| `module_path()` | Returns the full Python module path for dynamic import [hummingbot/client/settings.py:109-113]() |

---

## Data Flow: Market Events

Hummingbot uses an event-driven architecture to communicate between the Connector layer and the Strategy layer.

**Diagram: Market Event Propagation**

```mermaid
sequenceDiagram
    participant Exchange as "External Exchange"
    participant DS as "OrderBookDataSource"
    participant Conn as "ExchangeBase / Connector"
    participant Strategy as "StrategyBase"
    
    Exchange->>DS: WebSocket Payload (Trade/Order Update)
    DS->>Conn: OrderUpdate / TradeUpdate
    Conn->>Conn: Update ClientOrderTracker
    Conn->>Strategy: Trigger MarketEvent (OrderFilled, OrderCancelled)
    Strategy->>Strategy: Logic execution (e.g., re-hedge)
```

**Sources:** [hummingbot/core/event/events.py:13-33](), [hummingbot/client/hummingbot_application.py:27-27](), [hummingbot/remote_iface/mqtt.py:28-30]()

### Core Market Events
Common events defined in `MarketEvent` enum:
- `OrderFilled`: Triggered when an order is partially or fully executed.
- `OrderCancelled`: Triggered when an order is successfully removed from the exchange.
- `BuyOrderCreated` / `SellOrderCreated`: Triggered when a new order is placed.

---

## Supporting Systems

### TradingPairFetcher
The `TradingPairFetcher` singleton automatically discovers trading pairs from all connected exchanges to enable CLI auto-completion [hummingbot/core/utils/trading_pair_fetcher.py:12-33]().

### Configuration Adapters
Hummingbot uses a `ClientConfigAdapter` to provide a unified interface for accessing settings, whether they are global client configurations or strategy-specific parameters [hummingbot/client/config/config_helpers.py:58-85]().

### Gateway Interface
The `GatewayHttpClient` handles communication with the external Gateway service, managing token approvals, balances, and DEX-specific operations via mTLS [hummingbot/core/gateway/gateway_http_client.py:63-140]().

---

## Summary

Hummingbot's architecture is designed for **high-frequency execution** and **multi-exchange connectivity**. By decoupling the trading logic (Strategies) from the execution interface (Connectors) and the user interface (CLI), the system allows developers to build complex trading bots that can be deployed across dozens of centralized and decentralized platforms with minimal code changes.

---

