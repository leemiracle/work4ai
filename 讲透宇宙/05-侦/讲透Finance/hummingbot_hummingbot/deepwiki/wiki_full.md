# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.dockerignore](.dockerignore)
- [.github/actions/install_env_and_hb/action.yml](.github/actions/install_env_and_hb/action.yml)
- [.github/workflows/workflow.yml](.github/workflows/workflow.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [clean](clean)
- [conf/.gitignore](conf/.gitignore)
- [conf/__init__.py](conf/__init__.py)
- [conf/connectors/__init__.py](conf/connectors/__init__.py)
- [conf/strategies/__init__.py](conf/strategies/__init__.py)
- [docker-compose.yml](docker-compose.yml)
- [hummingbot/VERSION](hummingbot/VERSION)
- [hummingbot/client/command/__init__.py](hummingbot/client/command/__init__.py)
- [hummingbot/client/command/balance_command.py](hummingbot/client/command/balance_command.py)
- [hummingbot/client/command/config_command.py](hummingbot/client/command/config_command.py)
- [hummingbot/client/command/connect_command.py](hummingbot/client/command/connect_command.py)
- [hummingbot/client/command/create_command.py](hummingbot/client/command/create_command.py)
- [hummingbot/client/command/exit_command.py](hummingbot/client/command/exit_command.py)
- [hummingbot/client/command/gateway_api_manager.py](hummingbot/client/command/gateway_api_manager.py)
- [hummingbot/client/command/gateway_command.py](hummingbot/client/command/gateway_command.py)
- [hummingbot/client/command/import_command.py](hummingbot/client/command/import_command.py)
- [hummingbot/client/command/start_command.py](hummingbot/client/command/start_command.py)
- [hummingbot/client/command/status_command.py](hummingbot/client/command/status_command.py)
- [hummingbot/client/command/stop_command.py](hummingbot/client/command/stop_command.py)
- [hummingbot/client/config/config_crypt.py](hummingbot/client/config/config_crypt.py)
- [hummingbot/client/config/config_helpers.py](hummingbot/client/config/config_helpers.py)
- [hummingbot/client/config/config_validators.py](hummingbot/client/config/config_validators.py)
- [hummingbot/client/config/fee_overrides_config_map.py](hummingbot/client/config/fee_overrides_config_map.py)
- [hummingbot/client/config/global_config_map.py](hummingbot/client/config/global_config_map.py)
- [hummingbot/client/config/security.py](hummingbot/client/config/security.py)
- [hummingbot/client/hummingbot_application.py](hummingbot/client/hummingbot_application.py)
- [hummingbot/client/platform.py](hummingbot/client/platform.py)
- [hummingbot/client/settings.py](hummingbot/client/settings.py)
- [hummingbot/client/ui/completer.py](hummingbot/client/ui/completer.py)
- [hummingbot/client/ui/parser.py](hummingbot/client/ui/parser.py)
- [hummingbot/core/gateway/__init__.py](hummingbot/core/gateway/__init__.py)
- [hummingbot/core/gateway/gateway_http_client.py](hummingbot/core/gateway/gateway_http_client.py)
- [hummingbot/core/utils/async_call_scheduler.py](hummingbot/core/utils/async_call_scheduler.py)
- [hummingbot/core/utils/estimate_fee.py](hummingbot/core/utils/estimate_fee.py)
- [hummingbot/core/utils/gateway_config_utils.py](hummingbot/core/utils/gateway_config_utils.py)
- [hummingbot/core/utils/trading_pair_fetcher.py](hummingbot/core/utils/trading_pair_fetcher.py)
- [hummingbot/templates/conf_fee_overrides_TEMPLATE.yml](hummingbot/templates/conf_fee_overrides_TEMPLATE.yml)
- [hummingbot/user/user_balances.py](hummingbot/user/user_balances.py)
- [install](install)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [setup/environment.yml](setup/environment.yml)
- [setup/environment_dydx.yml](setup/environment_dydx.yml)
- [setup/pip_packages.txt](setup/pip_packages.txt)
- [start](start)
- [test/hummingbot/client/config/test_security.py](test/hummingbot/client/config/test_security.py)
- [uninstall](uninstall)

</details>



This page introduces the Hummingbot repository: what it is, what problems it solves, and how its major subsystems fit together. It is intentionally high-level. For definitions of core vocabulary used throughout this wiki, see [Key Concepts](#1.1). For a deeper technical treatment of how subsystems interact at runtime, see [Architecture](#2).

---

## What is Hummingbot?

Hummingbot (current version: `2.15.0` per [hummingbot/VERSION:1]()) is an open-source Python/Cython framework for building and operating automated cryptocurrency trading bots. It runs as an interactive terminal application or in headless mode, connecting to centralized and decentralized exchanges to execute configurable trading strategies.

The codebase is licensed under Apache 2.0. Package metadata, Cython compilation settings, and third-party dependencies are all declared in [setup.py:151-171]().

**Core capabilities:**

| Capability | Description |
|---|---|
| Exchange connectivity | Standardized REST + WebSocket connectors for 40+ CEX and DEX venues |
| Strategy execution | Tick-based engine running market making, arbitrage, and liquidity strategies |
| DeFi / AMM support | Gateway middleware service for on-chain AMM and CLMM protocol interaction |
| Terminal UI | Interactive CLI built with `prompt_toolkit`; also supports headless / MQTT remote control |
| Paper trading | Simulated exchange connector for testing strategies without real funds |

Sources: [hummingbot/VERSION:1](), [setup.py:151-171](), [README.md:9-11]()

---

## Primary Use Cases

| Use Case | Built-in Strategy | Exchange Type |
|---|---|---|
| Single-exchange market making | `pure_market_making`, `avellaneda_market_making` | CLOB CEX / DEX |
| Cross-exchange market making | `cross_exchange_market_making` | CLOB CEX pair |
| Perpetual futures market making | `perpetual_market_making` | Derivative CEX |
| AMM/CLOB arbitrage | `amm_arb` | AMM DEX + CLOB |
| Concentrated liquidity provision | V2 controllers (e.g., `market_making_dman`) | AMM DEX via Gateway |

Sources: [README.md:111-131](), [hummingbot/client/ui/parser.py:72-76](), [hummingbot/client/settings.py:57-68]()

---

## Repository Layout

| Path | Contents |
|---|---|
| `hummingbot/client/` | `HummingbotApplication`, CLI, configuration, all command handlers |
| `hummingbot/core/` | Event system, core data types, Gateway HTTP client, utilities |
| `hummingbot/connector/` | All exchange connector implementations |
| `hummingbot/strategy/` | V1 built-in strategy classes |
| `hummingbot/strategy_v2/` | V2 framework: executors, orchestrator, controller base |
| `scripts/` | User-written V1 strategy scripts (`.py`) |
| `controllers/` | User-written V2 controller scripts |
| `conf/` | Runtime YAML config files (connectors, strategies, client) |
| `bin/` | Application entry points (`hummingbot_quickstart.py`) |
| `setup/` | Conda environment files (`environment.yml`) |

Sources: [setup.py:27-35](), [hummingbot/client/settings.py:30-45](), [hummingbot/client/hummingbot_application.py:9-34]()

---

## Subsystem Architecture

The diagram below maps Hummingbot's major runtime subsystems to their primary implementing code entities.

**Figure 1: Hummingbot Runtime Subsystem Map**

```mermaid
graph TD
    Entry["bin/hummingbot_quickstart.py\nmain()"] --> App

    App["HummingbotApplication\nclient/hummingbot_application.py"] --> Core["TradingCore\ncore/trading_core.py"]
    App --> CFG["Configuration\nClientConfigMap\nclient/config/client_config_map.py"]
    App --> UI["Terminal UI\nHummingbotCLI\nclient/ui/hummingbot_cli.py"]
    App --> MQTT["Remote Interface\nMQTTGateway\nremote_iface/mqtt/"]

    Core --> CM["ConnectorManager"]
    Core --> SL["Strategy Layer"]
    Core --> EVT["Event Bus\nEventListener / MarketEvent\ncore/event/"]

    CM --> CEXConn["CEX Connectors\nExchangePyBase subclasses\nconnector/exchange/"]
    CM --> PerpConn["Perpetual Connectors\nPerpetualDerivativePyBase subclasses\nconnector/derivative/"]
    CM --> GWConn["Gateway Connectors\nGatewayBase / GatewaySwap / GatewayLp\nconnector/gateway/"]

    GWConn --> GWClient["GatewayHttpClient\ncore/gateway/gateway_http_client.py"]
    GWClient --> GWService["Gateway Service\n(separate process / container)"]

    SL --> V1["V1 Strategies\nStrategyBase / StrategyPyBase\nhummingbot/strategy/"]
    SL --> V2["V2 Framework\nStrategyV2Base / ExecutorOrchestrator\nhummingbot/strategy_v2/"]
    V2 --> Ctrl["ControllerBase\nstrategy_v2/controllers/"]
    V2 --> Exec["Executors\nPositionExecutor / ArbitrageExecutor / ...\nstrategy_v2/executors/"]
```

Sources: [hummingbot/client/hummingbot_application.py:39-105](), [hummingbot/client/hummingbot_application.py:68-69](), [hummingbot/client/command/start_command.py:118-129]()

---

## Connector Types

Hummingbot classifies exchange connectors into three major categories. Each category has distinct connection mechanisms and base classes.

**Figure 2: Connector Type Hierarchy**

```mermaid
graph TD
    Root["Exchange Connectors\nconnector/"] --> CLOBCEX["CLOB CEX\nExchangePyBase\nconnector/exchange/"]
    Root --> CLOBDEX["CLOB DEX\nExchangePyBase subclasses\n(on-chain order books)"]
    Root --> AMMDEX["AMM DEX\nGatewayBase subclasses\nconnector/gateway/"]

    CLOBCEX --> Spot["Spot\ne.g. binance, okx, gate_io"]
    CLOBCEX --> Perp["Perpetual\nPerpetualDerivativePyBase\ne.g. binance_perpetual, bybit_perpetual"]

    CLOBDEX --> SpotDEX["Spot DEX\ne.g. hyperliquid, xrpl, dexalot"]
    CLOBDEX --> PerpDEX["Perpetual DEX\ne.g. dydx_v4_perpetual, injective_v2_perpetual"]

    AMMDEX --> Router["Router\ne.g. uniswap, jupiter, 0x"]
    AMMDEX --> AMM["AMM\ne.g. balancer, curve, pancakeswap"]
    AMMDEX --> CLMM["CLMM\ne.g. uniswap (v3), meteora, raydium"]
```

| Category | Connection Method | Auth |
|---|---|---|
| CLOB CEX | REST + WebSocket via `aiohttp` | API key + secret |
| CLOB DEX | REST + WebSocket (on-chain) | Wallet private key |
| AMM DEX | HTTP to `GatewayHttpClient` → Gateway process | Wallet via Gateway |

Sources: [README.md:115-131](), [hummingbot/client/settings.py:57-68](), [hummingbot/client/settings.py:101-128]()

---

## Strategy Framework: V1 vs V2

Hummingbot has two coexisting strategy frameworks. For details, see [Key Concepts](#1.1).

| Dimension | V1 | V2 |
|---|---|---|
| Base class | `StrategyBase` (Cython `.pyx`) + `StrategyPyBase` (Python) | `StrategyV2Base` (Python) |
| Configuration | Per-strategy YAML in `conf/strategies/` | `StrategyV2ConfigBase` in `conf/scripts/` |
| Execution model | Single strategy ticks directly against connectors | Strategy delegates to `ExecutorOrchestrator` → typed Executors |
| Composability | Monolithic strategy class | Multiple `ControllerBase` instances each managing their own Executors |
| Script location | `hummingbot/strategy/` (built-in) or `scripts/` (user) | `controllers/` (user) or `hummingbot/strategy_v2/controllers/` |

Sources: [hummingbot/client/command/start_command.py:121-129](), [hummingbot/client/settings.py:35-44](), [hummingbot/client/ui/parser.py:48-51]()

---

## Application Entry Points

There are two main ways to launch Hummingbot:

**Interactive (UI) mode** — the default when running from source or Docker:
```bash
python bin/hummingbot_quickstart.py
```
This starts the `prompt_toolkit`-based terminal UI [hummingbot/client/ui/hummingbot_cli.py:99-105](). The `HummingbotApplication` initializes UI components and starts the CLI loop [hummingbot/client/hummingbot_application.py:95-105]().

**Headless mode** — for automated/server deployments:
```bash
python bin/hummingbot_quickstart.py --headless --v2 conf_my_strategy.yml
```
Headless mode skips the terminal UI and runs the strategy directly [hummingbot/client/hummingbot_application.py:83-90](). It is typically used with MQTT autostart for remote control [hummingbot/client/hummingbot_application.py:92-93]().

**Figure 3: Application Launch Paths**

```mermaid
flowchart TD
    Start["start (bash script)"] --> QS["bin/hummingbot_quickstart.py\nmain()"]
    Docker["Docker CMD"] --> QS
    Makefile["make run"] --> QS

    QS --> AppInit["HummingbotApplication(headless_mode)"]
    AppInit --> |"headless=True"| HL["Headless Mode\nNo UI components\nMQTT/Notifiers only"]
    AppInit --> |"headless=False"| UI["UI Mode\nHummingbotCLI\nTerminal Panels"]

    AppInit --> Core["TradingCore Initialization"]
    Core --> StartCmd["StartCommand.start()"]
```

Sources: [hummingbot/client/hummingbot_application.py:59-93](), [hummingbot/client/hummingbot_application.py:155-163](), [setup.py:167-169]()

---

## Gateway: DeFi Middleware

Gateway is a separate process that Hummingbot communicates with over mTLS-encrypted HTTP [hummingbot/core/gateway/gateway_http_client.py:110-128](). It provides blockchain wallet management, swap execution, and liquidity pool operations for AMM DEX protocols.

From within Hummingbot, all Gateway interaction goes through the `GatewayHttpClient` singleton [hummingbot/core/gateway/gateway_http_client.py:79-82](). Gateway connectors in `hummingbot/connector/gateway/` translate strategy calls into API requests [hummingbot/client/settings.py:103-105]().

Sources: [hummingbot/client/command/gateway_command.py:18-21](), [hummingbot/client/command/gateway_command.py:135-154](), [hummingbot/core/gateway/gateway_http_client.py:63-140]()

---

## Deployment Options

| Method | Command | Notes |
|---|---|---|
| Docker (recommended) | `make setup && make deploy` | Uses `docker-compose.yml`, mounts `conf/`, `logs/`, `data/`, `scripts/` |
| Docker + Gateway | `make setup` (answer `y`), then `make deploy` | Starts both `hummingbot` and `gateway` containers |
| Source install | `make install && make run` | Requires Conda; compiles Cython extensions via `setup.py build_ext` |

Sources: [README.md:44-49](), [README.md:64-76](), [setup/environment.yml:1-18]()

---

## Key Technology Choices

| Concern | Technology | Where |
|---|---|---|
| Core performance | Cython (`.pyx` compiled to C++) | `hummingbot/core/`, `hummingbot/strategy/` |
| Async I/O | `asyncio` + `aiohttp` | Throughout connectors and application |
| Terminal UI | `prompt_toolkit` | `hummingbot/client/ui/` |
| Configuration | `pydantic` v2 + `ruamel.yaml` | `hummingbot/client/config/` |
| Data persistence | `SQLAlchemy` (SQLite by default) | `hummingbot/model/` |
| Remote control | MQTT via `aiomqtt` | `hummingbot/remote_iface/mqtt/` |

Sources: [setup.py:7-9](), [setup.py:43-88](), [setup/environment.yml:20-63]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/connector/__init__.py](hummingbot/connector/__init__.py)
- [hummingbot/connector/client_order_tracker.py](hummingbot/connector/client_order_tracker.py)
- [hummingbot/connector/connector_base.pxd](hummingbot/connector/connector_base.pxd)
- [hummingbot/connector/connector_base.pyx](hummingbot/connector/connector_base.pyx)
- [hummingbot/connector/exchange/ascend_ex/ascend_ex_exchange.py](hummingbot/connector/exchange/ascend_ex/ascend_ex_exchange.py)
- [hummingbot/connector/exchange/paper_trade/__init__.py](hummingbot/connector/exchange/paper_trade/__init__.py)
- [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pxd](hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pxd)
- [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx](hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx)
- [hummingbot/connector/exchange_base.pxd](hummingbot/connector/exchange_base.pxd)
- [hummingbot/connector/exchange_base.pyx](hummingbot/connector/exchange_base.pyx)
- [hummingbot/connector/in_flight_order_base.pyx](hummingbot/connector/in_flight_order_base.pyx)
- [hummingbot/connector/markets_recorder.py](hummingbot/connector/markets_recorder.py)
- [hummingbot/core/data_type/in_flight_order.py](hummingbot/core/data_type/in_flight_order.py)
- [hummingbot/core/event/events.py](hummingbot/core/event/events.py)
- [hummingbot/model/__init__.py](hummingbot/model/__init__.py)
- [hummingbot/model/range_position_collected_fees.py](hummingbot/model/range_position_collected_fees.py)
- [hummingbot/model/range_position_update.py](hummingbot/model/range_position_update.py)
- [hummingbot/strategy/order_tracker.pxd](hummingbot/strategy/order_tracker.pxd)
- [hummingbot/strategy/order_tracker.pyx](hummingbot/strategy/order_tracker.pyx)
- [hummingbot/strategy/perpetual_market_making/perpetual_market_making.py](hummingbot/strategy/perpetual_market_making/perpetual_market_making.py)
- [hummingbot/strategy/strategy_base.pxd](hummingbot/strategy/strategy_base.pxd)
- [hummingbot/strategy/strategy_base.pyx](hummingbot/strategy/strategy_base.pyx)
- [hummingbot/strategy/strategy_py_base.pyx](hummingbot/strategy/strategy_py_base.pyx)
- [test/hummingbot/connector/exchange/ascend_ex/test_ascend_ex_exchange.py](test/hummingbot/connector/exchange/ascend_ex/test_ascend_ex_exchange.py)
- [test/hummingbot/connector/test_client_order_tracker.py](test/hummingbot/connector/test_client_order_tracker.py)
- [test/hummingbot/core/data_type/test_in_flight_order.py](test/hummingbot/core/data_type/test_in_flight_order.py)
- [test/hummingbot/strategy/perpetual_market_making/test_perpetual_market_making.py](test/hummingbot/strategy/perpetual_market_making/test_perpetual_market_making.py)
- [test/hummingbot/strategy/test_order_tracker.py](test/hummingbot/strategy/test_order_tracker.py)

</details>



This page defines the core vocabulary and abstractions used throughout the Hummingbot codebase. It is the primary reference for understanding what each term means and which code entity implements it.

---

## Strategies

A **strategy** is the central decision-making unit of a running bot. It receives market data via connectors, computes desired order placement, and issues buy/sell orders on one or more exchanges.

There are two generations of strategy framework:

| Generation | Base Class | Location | Config Style |
|---|---|---|---|
| V1 | `StrategyBase` (Cython) | `hummingbot/strategy/strategy_base.pyx` | `ConfigVar` dict or Pydantic `BaseStrategyConfigMap` |
| V2 | `StrategyV2Base` (Python) | `hummingbot/strategy/strategy_v2_base.py` | `StrategyV2ConfigBase` (Pydantic) |

Strategies live under `hummingbot/strategy/` (V1) and `scripts/` (V2). The framework uses a tick-based execution model where the `Clock` calls the `c_tick()` or `tick()` method of the strategy at regular intervals.

**Strategy V1** implementations like `PerpetualMarketMaking` [hummingbot/strategy/perpetual_market_making/perpetual_market_making.py:46-70]() often use `OrderTracker` [hummingbot/strategy/order_tracker.pyx:15-25]() to monitor their own orders specifically, distinct from the connector's internal tracking.

*Sources: [hummingbot/strategy/strategy_base.pyx:105-150](), [hummingbot/strategy/order_tracker.pyx:15-25](), [hummingbot/strategy/perpetual_market_making/perpetual_market_making.py:46-70]()*

---

## Connectors

A **connector** is an abstraction over an exchange or trading venue. It exposes a uniform interface for placing orders, querying balances, subscribing to order book data, and streaming user events.

### Connector Type Hierarchy

```mermaid
classDiagram
    class "NetworkIterator" {
        +tick()
    }
    class "ConnectorBase" {
        +MARKET_EVENTS
        +get_all_balances()
        +buy()
        +sell()
        +cancel()
    }
    class "ExchangeBase" {
        +order_book_tracker
        +get_order_book()
        +get_price()
    }
    class "ExchangePyBase" {
        +in_flight_orders
        +trading_rules
        +_order_tracker: ClientOrderTracker
        +tick()
    }
    class "PerpetualDerivativePyBase" {
        +position_mode
        +get_funding_info()
    }
    class "PaperTradeExchange" {
        +match_trade_to_limit_orders()
    }
    "NetworkIterator" <|-- "ConnectorBase"
    "ConnectorBase" <|-- "ExchangeBase"
    "ExchangeBase" <|-- "ExchangePyBase"
    "ExchangePyBase" <|-- "PerpetualDerivativePyBase"
    "ExchangeBase" <|-- "PaperTradeExchange"
```

*Sources: [hummingbot/connector/connector_base.pyx:21-38](), [hummingbot/connector/exchange/ascend_ex/ascend_ex_exchange.py:31-35](), [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx:143-163]()*

### Implementation Details
Most modern connectors inherit from `ExchangePyBase`. For example, `AscendExExchange` implements exchange-specific logic for REST and WebSocket interactions [hummingbot/connector/exchange/ascend_ex/ascend_ex_exchange.py:31-63]() while delegating order tracking to `ClientOrderTracker` [hummingbot/connector/client_order_tracker.py:45-63]().

---

## Markets

In Hummingbot's vocabulary, a **market** is a running connector instance attached to a specific exchange. Strategies interact with these via `MarketTradingPairTuple` [hummingbot/strategy/strategy_base.pyx:11-12]().

- **Active Markets**: The set of connectors the strategy is currently monitoring [hummingbot/strategy/strategy_base.pyx:157-158]().
- **Paper Trading**: The `PaperTradeExchange` class [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx:143-180]() allows simulating a market by matching orders against local `OrderBook` data rather than sending them to a real exchange.

*Sources: [hummingbot/strategy/strategy_base.pyx:157-158](), [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx:143-180]()*

---

## Trading Pairs

A **trading pair** is a string in the format `BASE-QUOTE`, such as `ETH-USDT`.

- **Canonical Format**: Connectors translate between exchange-specific symbols (e.g., `ETH/USDT` on AscendEx) and the Hummingbot internal format [hummingbot/connector/exchange/ascend_ex/ascend_ex_exchange.py:125-131]().
- **Trading Rules**: The `TradingRule` class stores constraints like `min_order_size`, `min_price_increment`, and `min_notional_size` [hummingbot/connector/exchange/ascend_ex/ascend_ex_exchange.py:19-20]().

*Sources: [hummingbot/connector/exchange/ascend_ex/ascend_ex_exchange.py:125-131](), [hummingbot/connector/exchange/ascend_ex/ascend_ex_exchange.py:19-20]()*

---

## Orders and In-Flight Orders

Hummingbot distinguishes between order snapshots and live tracking objects.

### Data Types
- `LimitOrder`: A snapshot of a limit order [hummingbot/core/data_type/limit_order.py]().
- `InFlightOrder`: The primary mutable object used by connectors to track orders until they reach a terminal state [hummingbot/core/data_type/in_flight_order.py:87-115]().

### Order Lifecycle
`OrderState` [hummingbot/core/data_type/in_flight_order.py:21-32]() defines the progression:
1. `PENDING_CREATE`: Order sent to exchange.
2. `OPEN` or `CREATED`: Order acknowledged by exchange.
3. `PARTIALLY_FILLED` / `FILLED`: Execution occurs.
4. `CANCELED` / `FAILED` / `COMPLETED`: Terminal states.

### ClientOrderTracker
The `ClientOrderTracker` [hummingbot/connector/client_order_tracker.py:32-64]() is responsible for:
- Maintaining the `active_orders` map [hummingbot/connector/client_order_tracker.py:65-70]().
- Handling `lost_orders` that are no longer returned by exchange APIs [hummingbot/connector/client_order_tracker.py:129-133]().
- Caching terminal orders for a short period (`CACHED_ORDER_TTL`) to allow late trade updates to process [hummingbot/connector/client_order_tracker.py:35-36]().

*Sources: [hummingbot/core/data_type/in_flight_order.py:21-32](), [hummingbot/connector/client_order_tracker.py:32-70](), [hummingbot/connector/client_order_tracker.py:129-133]()*

---

## Events

Hummingbot uses an event-driven architecture to notify components of state changes.

### Market Events
The `MarketEvent` enum [hummingbot/core/event/events.py:13-33]() defines events such as:
- `OrderFilled` (107)
- `OrderCancelled` (106)
- `BuyOrderCreated` (200)

### MarketsRecorder
The `MarketsRecorder` [hummingbot/connector/markets_recorder.py:51-76]() subscribes to these events across all active markets to persist data into the bot's SQLite database. It maps events like `MarketEvent.OrderFilled` to internal handlers like `_did_fill_order()` [hummingbot/connector/markets_recorder.py:109]().

```mermaid
flowchart LR
    subgraph "Connector"
        E["MarketEvent.OrderFilled"]
    end
    subgraph "MarketsRecorder"
        H["_did_fill_order()"]
        DB[("SQL DB: trade_fill table")]
    end
    subgraph "Strategy"
        SH["c_did_fill_order()"]
    end
    E --> H
    E --> SH
    H --> DB
```

*Sources: [hummingbot/core/event/events.py:13-33](), [hummingbot/connector/markets_recorder.py:97-118]()*

---

## V1 vs V2 Strategy Distinction

| Aspect | Strategy V1 | Strategy V2 |
|---|---|---|
| Implementation | Cython (`.pyx`) | Python (`.py`) |
| Base Class | `StrategyBase` [hummingbot/strategy/strategy_base.pyx:105]() | `StrategyV2Base` |
| Tracking | `OrderTracker` [hummingbot/strategy/order_tracker.pyx:15]() | `ExecutorOrchestrator` |
| Architecture | Monolithic tick logic | Controller-Executor pattern |

V2 strategies use `ExecutorInfo` [hummingbot/connector/markets_recorder.py:48]() and specialized models like `Executors` [hummingbot/connector/markets_recorder.py:37]() to manage complex trade lifecycles (e.g., DCA, Triple-Barrier) which are persisted by `MarketsRecorder`.

*Sources: [hummingbot/strategy/strategy_base.pyx:105-120](), [hummingbot/connector/markets_recorder.py:36-49]()*

---

## Summary Concept Map

**Relationship between Code Entities:**

```mermaid
flowchart TD
    subgraph "Core System"
        CLK["Clock"]
        TC["TradingCore"]
    end
    subgraph "Connector"
        EX["AscendExExchange"]
        COT["ClientOrderTracker"]
        IFO["InFlightOrder"]
    end
    subgraph "Data Persistence"
        MR["MarketsRecorder"]
        SQL["SQLConnectionManager"]
    end
    CLK -->|"c_tick()"| TC
    TC -->|"tick()"| EX
    EX --> COT
    COT -->|"manages"| IFO
    EX -->|"triggers events"| MR
    MR --> SQL
```

*Sources: [hummingbot/connector/exchange/ascend_ex/ascend_ex_exchange.py:31-63](), [hummingbot/connector/client_order_tracker.py:45-57](), [hummingbot/connector/markets_recorder.py:71-85]()*

---

# Page: Architecture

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

# Page: Application Framework

# Application Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/hummingbot.py](bin/hummingbot.py)
- [bin/hummingbot_quickstart.py](bin/hummingbot_quickstart.py)
- [hummingbot/__init__.py](hummingbot/__init__.py)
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
- [hummingbot/connector/connector_metrics_collector.py](hummingbot/connector/connector_metrics_collector.py)
- [hummingbot/core/connector_manager.py](hummingbot/core/connector_manager.py)
- [hummingbot/core/gateway/__init__.py](hummingbot/core/gateway/__init__.py)
- [hummingbot/core/gateway/gateway_http_client.py](hummingbot/core/gateway/gateway_http_client.py)
- [hummingbot/core/trading_core.py](hummingbot/core/trading_core.py)
- [hummingbot/core/utils/async_call_scheduler.py](hummingbot/core/utils/async_call_scheduler.py)
- [hummingbot/core/utils/gateway_config_utils.py](hummingbot/core/utils/gateway_config_utils.py)
- [hummingbot/core/utils/trading_pair_fetcher.py](hummingbot/core/utils/trading_pair_fetcher.py)
- [hummingbot/logger/log_server_client.py](hummingbot/logger/log_server_client.py)
- [hummingbot/remote_iface/messages.py](hummingbot/remote_iface/messages.py)
- [hummingbot/remote_iface/mqtt.py](hummingbot/remote_iface/mqtt.py)
- [hummingbot/templates/hummingbot_logs_TEMPLATE.yml](hummingbot/templates/hummingbot_logs_TEMPLATE.yml)
- [hummingbot/user/user_balances.py](hummingbot/user/user_balances.py)
- [test/hummingbot/client/command/test_mqtt_command.py](test/hummingbot/client/command/test_mqtt_command.py)
- [test/hummingbot/client/config/test_security.py](test/hummingbot/client/config/test_security.py)
- [test/hummingbot/connector/test_connector_metrics_collector.py](test/hummingbot/connector/test_connector_metrics_collector.py)
- [test/hummingbot/core/test_connector_manager.py](test/hummingbot/core/test_connector_manager.py)
- [test/hummingbot/core/test_trading_core.py](test/hummingbot/core/test_trading_core.py)
- [test/hummingbot/remote_iface/test_mqtt.py](test/hummingbot/remote_iface/test_mqtt.py)
- [test/mock/mock_mqtt_server.py](test/mock/mock_mqtt_server.py)

</details>



This page documents the top-level application framework: the `HummingbotApplication` singleton, the `TradingCore` engine it delegates to, the `ConnectorManager` that tracks active connectors, and the command dispatch loop that ties them together.

For details on the terminal UI layout and `HummingbotCLI`, see [6.1](). For the event system that connectors and strategies publish to, see [2.2](). For strategy loading specifics (V1 and V2), see [6.2]().

---

## Component Overview

Hummingbot's runtime is divided into two layers:

| Layer | Class | File | Responsibility |
|---|---|---|---|
| Application shell | `HummingbotApplication` | `hummingbot/client/hummingbot_application.py` | Singleton entry point; owns UI, MQTT, and command dispatch |
| Trading engine | `TradingCore` | `hummingbot/core/trading_core.py` | Owns Clock, connectors, strategy lifecycle, DB session |
| Connector registry | `ConnectorManager` | `hummingbot/core/connector_manager.py` | Tracks active `ConnectorBase` instances |

`HummingbotApplication` is the *facade*: user commands land here, and it delegates all trading-related state to `TradingCore`. This separation means headless mode (no UI) can run with the same `TradingCore` code path [hummingbot/client/hummingbot_application.py:59-94]().

**Component ownership diagram**

```mermaid
graph TD
  HB["HummingbotApplication\nhummingbot_application.py"]
  TC["TradingCore\ntrading_core.py"]
  CM["ConnectorManager\nconnector_manager.py"]
  CLK["Clock\nhummingbot/core/clock.py"]
  MR["MarketsRecorder\nhummingbot/connector/markets_recorder.py"]
  GW["GatewayMonitor\nhummingbot/core/gateway/"]
  MQTT["MQTTGateway\nhummingbot/remote_iface/mqtt.py"]
  CLI["HummingbotCLI\nhummingbot/client/ui/hummingbot_cli.py"]
  PARSER["ThrowingArgumentParser\nhummingbot/client/ui/parser.py"]
  STRAT["StrategyBase / StrategyV2Base"]

  HB --> TC
  HB --> MQTT
  HB --> CLI
  HB --> PARSER
  TC --> CM
  TC --> CLK
  TC --> MR
  TC --> GW
  TC --> STRAT
  CM --> Connectors["ConnectorBase instances"]
```

Sources: [hummingbot/client/hummingbot_application.py:39-95](), [hummingbot/core/trading_core.py:28-30](), [hummingbot/core/connector_manager.py:1-30]()

---

## HummingbotApplication

### Singleton Pattern

`HummingbotApplication` is a process-wide singleton accessed through the `main_application()` classmethod [hummingbot/client/hummingbot_application.py:53-57]().

```python
# Always access the shared instance this way:
HummingbotApplication.main_application(client_config_map, headless_mode)
```

The class stores the singleton in the class-level `_main_app` attribute [hummingbot/client/hummingbot_application.py:44]().

### Multiple Inheritance from Command Mixins

`HummingbotApplication` inherits from every command class simultaneously using a glob import pattern [hummingbot/client/hummingbot_application.py:39]():

```python
class HummingbotApplication(*commands):
```

The `commands` tuple is the `__all__` list from `hummingbot/client/command/__init__.py`. Each command class contributes methods directly to `HummingbotApplication`. They often use `# type: HummingbotApplication` annotations inside their methods to access the full application surface [hummingbot/client/command/start_command.py:50]().

| Command mixin | File | Key methods |
|---|---|---|
| `BalanceCommand` | `balance_command.py` | `balance()`, `show_balances()` |
| `ConfigCommand` | `config_command.py` | `config()`, `list_configs()` |
| `ConnectCommand` | `connect_command.py` | `connect()`, `connect_exchange()` |
| `CreateCommand` | `create_command.py` | `create()`, `prompt_for_configuration()` |
| `ExitCommand` | `exit_command.py` | `exit()` |
| `GatewayCommand` | `gateway_command.py` | `gateway_status()`, `gateway_connect()` |
| `HistoryCommand` | `history_command.py` | `history()` |
| `ImportCommand` | `import_command.py` | `import_command()`, `import_config_file()` |
| `MQTTCommand` | `mqtt_command.py` | `mqtt_start()`, `mqtt_stop()`, `mqtt_restart()` |
| `StartCommand` | `start_command.py` | `start()`, `start_check()` |
| `StopCommand` | `stop_command.py` | `stop()`, `stop_loop()` |
| `StatusCommand` | `status_command.py` | `status()`, `status_check_all()` |

Sources: [hummingbot/client/command/__init__.py:1-20](), [hummingbot/client/hummingbot_application.py:9-39]()

### Initialization Sequence

**Class diagram of __init__**

```mermaid
sequenceDiagram
  participant caller as "Caller (bin/hummingbot_quickstart.py)"
  participant HB as "HummingbotApplication.__init__"
  participant TC as "TradingCore.__init__"
  participant CLI as "HummingbotCLI.__init__"
  participant MQTT as "MQTTGateway.__init__"

  caller->>HB: "main_application(client_config_map)"
  HB->>HB: "load_client_config_map_from_file()"
  HB->>TC: "TradingCore(client_config_map)"
  TC-->>HB: "self.trading_core"
  alt "not headless_mode"
    HB->>HB: "_init_ui_components()"
    HB->>CLI: "HummingbotCLI(..., input_handler=_handle_command)"
    HB->>HB: "load_parser(self, command_tabs)"
    HB->>HB: "TradingPairFetcher.get_instance()"
  end
  alt "mqtt_autostart == True"
    HB->>MQTT: "mqtt_start()"
  end
```

Sources: [hummingbot/client/hummingbot_application.py:59-94](), [bin/hummingbot_quickstart.py:110]()

### Key Properties

Many properties on `HummingbotApplication` are thin delegators to `TradingCore` [hummingbot/client/hummingbot_application.py:116-153]():

```python
@property
def markets(self) -> Dict[str, ExchangeBase]:
    return self.trading_core.markets

@property
def strategy_name(self) -> str:
    return self.trading_core.strategy_name
```

This delegation pattern keeps the application shell free of trading state.

---

## TradingCore

`TradingCore` (`hummingbot/core/trading_core.py`) owns all runtime trading state. It is instantiated once by `HummingbotApplication.__init__` [hummingbot/client/hummingbot_application.py:69]() and holds:

| Attribute | Type | Purpose |
|---|---|---|
| `markets` | `Dict[str, ExchangeBase]` | Active connector instances (via `ConnectorManager`) |
| `strategy` | `StrategyBase \| StrategyV2Base` | Currently running strategy object |
| `strategy_name` | `str` | Name of the loaded strategy module |
| `strategy_file_name` | `str` | Config file used to load the strategy |
| `clock` | `Clock` | Tick-based scheduler |
| `markets_recorder` | `MarketsRecorder` | Persists order and trade events to DB |
| `gateway_monitor` | `GatewayMonitor` | Polls the Gateway HTTP service for liveness |
| `connector_manager` | `ConnectorManager` | Tracks connector lifecycle |
| `strategy_task` | `asyncio.Task` | The running coroutine of the clock loop |
| `notifiers` | `List[NotifierBase]` | Registered notification handlers |

### Strategy Lifecycle in TradingCore

```mermaid
stateDiagram-v2
  [*] --> Idle
  Idle --> Loading: "start_strategy() called"
  Loading --> Running: "Clock started, strategy_task created"
  Running --> Stopping: "stop_strategy() called"
  Stopping --> Idle: "strategy_task cancelled, connectors stopped"
```

The `start_strategy()` method in `TradingCore`:
1. Determines whether the strategy is a V2 script or a V1 strategy.
2. Imports and instantiates the strategy class.
3. Adds connectors to the `Clock`.
4. Adds the strategy to the `Clock`.
5. Starts `MarketsRecorder`.
6. Schedules the `_run_clock()` coroutine as `strategy_task`.

Sources: [hummingbot/core/trading_core.py:1-50](), [hummingbot/client/command/start_command.py:125-129]()

---

## ConnectorManager

`ConnectorManager` (`hummingbot/core/connector_manager.py`) is a lightweight registry for `ConnectorBase` instances that are active during a strategy run.

Its primary interface:

| Method | Description |
|---|---|
| `add_connector(name, connector)` | Register a new connector instance |
| `remove_connector(name)` | Deregister and stop a connector |
| `connectors` | `Dict[str, ConnectorBase]` property |

`TradingCore.markets` is backed by `ConnectorManager.connectors` and is how strategies and command handlers look up exchange objects [hummingbot/client/hummingbot_application.py:136-138]().

Sources: [hummingbot/core/connector_manager.py:1-30](), [hummingbot/client/hummingbot_application.py:136-138]()

---

## Command Dispatch Loop

User input arrives at `HummingbotCLI` and is forwarded to `HummingbotApplication._handle_command()` via the `input_handler` callback set at init time [hummingbot/client/hummingbot_application.py:101]().

**Dispatch flow**

```mermaid
flowchart TD
  input["Raw user input string"]
  strip["raw_command.strip()"]
  split["command_split = raw_command.split()"]
  placeholder{"placeholder_mode?"}
  empty{"len == 0?"}
  help{"'-h' or '--help' in args?"}
  parse["self.parser.parse_args(args=command_split)"]
  hasfunc{"hasattr(args, 'func')?"}
  tabcmd["app.handle_tab_command()"]
  call["f(**kwargs)  # command method"]
  helpcmd["self.help(raw_command)"]
  error["notify(str(e))"]

  input --> strip --> split --> placeholder
  placeholder -->|"True"| done["no-op"]
  placeholder -->|"False"| empty
  empty -->|"True"| done
  empty -->|"False"| help
  help -->|"Yes"| helpcmd
  help -->|"No"| parse
  parse -->|"ArgumentParserError"| error
  parse --> hasfunc
  hasfunc -->|"No"| tabcmd
  hasfunc -->|"Yes"| call
```

The `ThrowingArgumentParser` [hummingbot/client/ui/parser.py:11-13]() overrides `error()` to raise `ArgumentParserError` instead of calling `sys.exit()`. This keeps the process alive when invalid input is given.

Each registered subcommand sets a `func` default via `set_defaults(func=hummingbot.<method>)`. For example:

```python
start_parser.set_defaults(func=hummingbot.start)
stop_parser.set_defaults(func=hummingbot.stop)
```

When `parse_args()` succeeds, `args.func` points directly to the bound command method [hummingbot/client/ui/parser.py:40-225]().

Sources: [hummingbot/client/hummingbot_application.py:164-209](), [hummingbot/client/ui/parser.py:11-38]()

### Registered Commands

The full set of commands registered in `load_parser()` [hummingbot/client/ui/parser.py:40-225]():

| CLI command | `set_defaults` target | Key arguments |
|---|---|---|
| `connect` | `hummingbot.connect` | `option` |
| `create` | `hummingbot.create` | `--v2-config`, `--controller-config` |
| `import` | `hummingbot.import_command` | `file_name` |
| `start` | `hummingbot.start` | `--v2` |
| `stop` | `hummingbot.stop` | — |
| `status` | `hummingbot.status` | `--live` |
| `config` | `hummingbot.config` | `key`, `value` |
| `balance` | `hummingbot.balance` | `option`, `args` |
| `history` | `hummingbot.history` | `--days`, `--verbose`, `--precision` |
| `gateway <sub>` | `hummingbot.gateway_*` | varies per subcommand |
| `mqtt start/stop/restart` | `hummingbot.mqtt_*` | — |
| `exit` | `hummingbot.exit` | `--force` |

Sources: [hummingbot/client/ui/parser.py:40-225]()

---

## Application Launch Paths

There are two top-level entry points. Both converge on the same `HummingbotApplication` instance.

```mermaid
flowchart TD
  start["start (bash script)"]
  hb["bin/hummingbot.py  main()"]
  qs["bin/hummingbot_quickstart.py  quick_start()"]
  login["Security.login()"]
  mainas["main_async(client_config_map)"]
  qs_async["quick_start(args, secrets_manager)"]
  hbapp["HummingbotApplication.main_application()"]
  ui["hb.run()  -> HummingbotCLI.run()"]
  headless["hb.run()  -> run_headless()"]
  uil["UIStartListener  -> hb.start()"]

  start --> qs
  hb --> login --> mainas --> hbapp --> ui --> uil
  qs --> login --> qs_async --> hbapp
  qs_async -->|"args.headless"| headless
  qs_async -->|"not headless"| ui
```

| Entry point | Mode | Key detail |
|---|---|---|
| `bin/hummingbot.py` | Interactive UI | Creates `UIStartListener` to auto-start after UI loads [bin/hummingbot.py:15](). |
| `bin/hummingbot_quickstart.py` | Interactive UI or headless | Reads `--config-file-name`, `--v2`, `--headless` args [bin/hummingbot_quickstart.py:40-63](). |

### Headless Mode

When `--headless` is passed, `HummingbotApplication` is constructed with `headless_mode=True` [bin/hummingbot_quickstart.py:110](). In this mode:

- `_init_ui_components()` is skipped: no `HummingbotCLI`, no `ThrowingArgumentParser` [hummingbot/client/hummingbot_application.py:83-90]().
- `app` and `parser` are set to `None`.
- `run()` calls `run_headless()`, which blocks in a `while True: await asyncio.sleep(1)` loop [hummingbot/client/hummingbot_application.py:236-250]().
- MQTT is **required** — `run_headless()` raises `RuntimeError` if `mqtt_autostart` is `False` [hummingbot/client/hummingbot_application.py:241-244]().
- Strategies can still be loaded and run via `TradingCore.start_strategy()` [bin/hummingbot_quickstart.py:167-171]().

Sources: [hummingbot/client/hummingbot_application.py:211-250](), [bin/hummingbot_quickstart.py:86-122](), [bin/hummingbot.py:15-102]()

---

## Strategy Start Sequence

The `start` command triggers `StartCommand.start_check()`, which performs validation before delegating to `TradingCore` [hummingbot/client/command/start_command.py:59-153]():

```mermaid
sequenceDiagram
  participant user as "User / MQTT"
  participant SC as "StartCommand.start_check()"
  participant TC as "TradingCore.start_strategy()"
  participant CLK as "Clock"
  participant MR as "MarketsRecorder"

  user->>SC: "start --v2 my_config.yml"
  SC->>SC: "oracle rate check (if required)"
  SC->>SC: "gateway readiness check (if gateway connector)"
  SC->>SC: "status_check_all()"
  SC->>TC: "start_strategy(strategy_name, strategy_config, file_name)"
  TC->>TC: "import strategy module"
  TC->>TC: "instantiate connectors via ConnectorManager"
  TC->>CLK: "add connectors + strategy"
  TC->>MR: "start MarketsRecorder"
  TC->>TC: "schedule _run_clock() as strategy_task"
  TC-->>SC: "success=True"
  SC->>SC: "mqtt.patch_loggers() + start_market_events_fw()"
```

Sources: [hummingbot/client/command/start_command.py:59-153](), [hummingbot/core/trading_core.py:1-50]()

---

## MQTT Bridge Integration

The optional `MQTTGateway` (`hummingbot/remote_iface/mqtt.py`) is initialized in `HummingbotApplication.__init__` if `client_config_map.mqtt_bridge.mqtt_autostart` is `True` [hummingbot/client/hummingbot_application.py:92-93](). It exposes RPC endpoints that map to command methods [hummingbot/remote_iface/mqtt.py:104-143]():

| MQTT topic suffix | Handler in `MQTTCommands` | Calls |
|---|---|---|
| `/start` | `_on_cmd_start` | `hb_app.start_check()` |
| `/stop` | `_on_cmd_stop` | `hb_app.stop_loop()` |
| `/config` | `_on_cmd_config` | `hb_app.config()` |
| `/import` | `_on_cmd_import` | `hb_app.import_command()` |
| `/status` | `_on_cmd_status` | `hb_app.status()` |
| `/history` | `_on_cmd_history` | `hb_app.history()` |
| `/balance/limit` | `_on_cmd_balance_limit` | `hb_app.balance()` |
| `/balance/paper` | `_on_cmd_balance_paper` | `hb_app.balance()` |

All MQTT command handlers use `call_sync()` (a thread-safe bridge to the asyncio event loop) so that blocking MQTT callbacks can safely schedule work on `hb_app.ev_loop` [hummingbot/remote_iface/mqtt.py:166-175]().

Sources: [hummingbot/remote_iface/mqtt.py:104-182](), [hummingbot/client/hummingbot_application.py:77-93]()

---

## notify() and Output Routing

`HummingbotApplication.notify()` is the single method all commands use to produce output [hummingbot/client/hummingbot_application.py:155](). It fans out to:

1. In UI mode: `self.app.log(msg)` — prints to the output pane [hummingbot/client/hummingbot_application.py:160]().
2. In headless mode: `self.logger().info(msg)` — logs to file [hummingbot/client/hummingbot_application.py:158]().
3. Always: each `NotifierBase` in `self.trading_core.notifiers` [hummingbot/client/hummingbot_application.py:161-162]().

Sources: [hummingbot/client/hummingbot_application.py:155-162]()

---

## Configuration at Startup

`HummingbotApplication` loads configuration via `load_client_config_map_from_file()`, which reads `conf/conf_client.yml` [hummingbot/client/settings.py:33]() and returns a `ClientConfigAdapter` wrapping a `ClientConfigMap` Pydantic model [hummingbot/client/hummingbot_application.py:60-62]().

The `ClientConfigMap` contains nested sub-models relevant to the application framework:

| Sub-model | Config key | Purpose |
|---|---|---|
| `MQTTBridgeConfigMap` | `mqtt_bridge` | MQTT host, port, autostart |
| `GatewayConfigMap` | `gateway` | Gateway host and port |
| `PaperTradeConfigMap` | `paper_trade` | Simulated exchange settings |

Sources: [hummingbot/client/config/client_config_map.py:1-100](), [hummingbot/client/hummingbot_application.py:59-69]()

---

# Page: Event System

# Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/connector/__init__.py](hummingbot/connector/__init__.py)
- [hummingbot/connector/connector_base.pxd](hummingbot/connector/connector_base.pxd)
- [hummingbot/connector/connector_base.pyx](hummingbot/connector/connector_base.pyx)
- [hummingbot/connector/exchange_base.pxd](hummingbot/connector/exchange_base.pxd)
- [hummingbot/connector/exchange_base.pyx](hummingbot/connector/exchange_base.pyx)
- [hummingbot/connector/markets_recorder.py](hummingbot/connector/markets_recorder.py)
- [hummingbot/core/event/event_forwarder.py](hummingbot/core/event/event_forwarder.py)
- [hummingbot/core/event/event_listener.pyx](hummingbot/core/event/event_listener.pyx)
- [hummingbot/core/event/events.py](hummingbot/core/event/events.py)
- [hummingbot/model/__init__.py](hummingbot/model/__init__.py)
- [hummingbot/model/db_migration/__init__.py](hummingbot/model/db_migration/__init__.py)
- [hummingbot/model/db_migration/base_transformation.py](hummingbot/model/db_migration/base_transformation.py)
- [hummingbot/model/db_migration/migrator.py](hummingbot/model/db_migration/migrator.py)
- [hummingbot/model/db_migration/transformations.py](hummingbot/model/db_migration/transformations.py)
- [hummingbot/model/market_state.py](hummingbot/model/market_state.py)
- [hummingbot/model/metadata.py](hummingbot/model/metadata.py)
- [hummingbot/model/order.py](hummingbot/model/order.py)
- [hummingbot/model/order_status.py](hummingbot/model/order_status.py)
- [hummingbot/model/range_position_collected_fees.py](hummingbot/model/range_position_collected_fees.py)
- [hummingbot/model/range_position_update.py](hummingbot/model/range_position_update.py)
- [hummingbot/model/sql_connection_manager.py](hummingbot/model/sql_connection_manager.py)
- [hummingbot/model/trade_fill.py](hummingbot/model/trade_fill.py)
- [test/hummingbot/model/db_migration/test_transformations.py](test/hummingbot/model/db_migration/test_transformations.py)

</details>



The Event System in Hummingbot is a high-performance, asynchronous pub/sub architecture designed to facilitate communication between the core components, connectors, and strategies. It allows the system to react to market changes, order updates, and internal state transitions in real-time without tight coupling between modules.

## Overview of Event-Driven Architecture

Hummingbot uses a centralized event bus mechanism where objects can emit events and other objects (listeners) can subscribe to them. This is primarily implemented through the `PubSub` class (inherited by major components) and specific `Event` classes.

### Event Flow Logic

1.  **Event Definition**: Events are defined using `Enum` classes, primarily `MarketEvent` for trading-related actions [hummingbot/core/event/events.py:13-32]().
2.  **Event Data**: When an event is fired, it is accompanied by a data object (often a `dataclass` or `NamedTuple`) containing relevant metadata like timestamps, amounts, and IDs [hummingbot/core/event/events.py:82-103]().
3.  **Registration**: Strategies and internal services register `EventListener` objects to specific event tags on a `ConnectorBase` or other event sources [hummingbot/connector/connector_base.pyx:45-47]().
4.  **Firing**: When a connector receives a WebSocket update from an exchange, it processes the data and calls `c_trigger_event()` to notify all subscribers.

### Code-to-System Mapping

The following diagram bridges the natural language concepts to the specific classes and enums used in the codebase.

**Event System Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["MarketAction"]
        B["DataPayload"]
        C["PersistentStorage"]
    end

    subgraph "CodeEntitySpace"
        A --> D["MarketEvent_Enum"]
        B --> E["OrderFilledEvent_NamedTuple"]
        B --> F["BuyOrderCreatedEvent_dataclass"]
        C --> G["MarketsRecorder_Class"]
        C --> H["SQLConnectionManager_Class"]
    end

    D ---|triggers| E
    D ---|triggers| F
    G ---|listens_to| D
    G ---|writes_to| H
```
Sources: [hummingbot/core/event/events.py:13-32](), [hummingbot/connector/markets_recorder.py:51-54](), [hummingbot/model/sql_connection_manager.py:25-28]()

## Key Event Types

Events are categorized by their source and purpose. The most critical category is `MarketEvent`, which covers the lifecycle of orders and market data.

### MarketEvent Enum
The `MarketEvent` enum defines the integer tags used for pub/sub routing:

| Event Tag | Class Name | Description |
| :--- | :--- | :--- |
| `BuyOrderCreated` | `BuyOrderCreatedEvent` | Fired when a buy order is successfully placed on the exchange [hummingbot/core/event/events.py:220-231](). |
| `OrderFilled` | `OrderFilledEvent` | Fired when an order is partially or fully executed [hummingbot/core/event/events.py:158-171](). |
| `OrderCancelled` | `OrderCancelledEvent` | Fired when an order is successfully cancelled [hummingbot/core/event/events.py:107-111](). |
| `OrderFailure` | `MarketOrderFailureEvent` | Fired when an order placement fails [hummingbot/core/event/events.py:74-80](). |
| `FundingPaymentCompleted`| `FundingPaymentCompletedEvent`| Fired for perpetual market funding payments [hummingbot/core/event/events.py:140-146](). |
| `RangePositionLiquidityAdded` | `RangePositionLiquidityAddedEvent` | Fired when liquidity is added to a range (AMM V3) [hummingbot/core/event/events.py:248-265](). |

Sources: [hummingbot/core/event/events.py:13-32](), [hummingbot/core/event/events.py:248-265]()

## PubSub Mechanism and Registration

The `ConnectorBase` class serves as a primary event source. It maintains a list of standard market events and initializes internal reporters and loggers.

### Registration in Connectors
Connectors automatically register internal listeners during initialization to track state and report events:
- `_event_reporter`: For reporting events to the UI/logs [hummingbot/connector/connector_base.pyx:43]().
- `_event_logger`: For keeping an in-memory history of events [hummingbot/connector/connector_base.pyx:44]().

### Event Forwarding
The `SourceInfoEventForwarder` is used to wrap callback functions, allowing the listener to receive information about the source of the event along with the event data [hummingbot/connector/markets_recorder.py:97-104]().

**Event Dispatch Sequence**
```mermaid
sequenceDiagram
    participant E as "ExchangeAPI"
    participant C as "ConnectorBase"
    participant F as "SourceInfoEventForwarder"
    participant M as "MarketsRecorder"
    participant D as "SQLite_DB"

    E->>C: "WebSocket Order Update"
    C->>C: "Process Update"
    C->>F: "c_trigger_event(MarketEvent.OrderFilled, data)"
    F->>M: "_did_fill_order(event_source, event_tag, data)"
    M->>D: "session.add(TradeFill)"
    M->>D: "session.commit()"
```
Sources: [hummingbot/connector/connector_base.pyx:21-47](), [hummingbot/connector/markets_recorder.py:97-118]()

## MarketsRecorder and Persistence

`MarketsRecorder` is the component responsible for listening to all market events across all active connectors and persisting them to a local SQLite database managed by `SQLConnectionManager` [hummingbot/connector/markets_recorder.py:72-81]().

### Core Functions
- **Initialization**: It registers forwarders for events like `BuyOrderCreated`, `OrderFilled`, and `OrderCancelled` [hummingbot/connector/markets_recorder.py:106-118]().
- **Data Conversion**: It translates event data classes (e.g., `OrderFilledEvent`) into SQLAlchemy models (e.g., `TradeFill`) [hummingbot/connector/markets_recorder.py:28-46]().
- **Market Data Recording**: It optionally records periodic snapshots of mid-prices, best bids, and asks into the `MarketData` table [hummingbot/connector/markets_recorder.py:124-138]().

### Database Models
The event system interacts with several SQLAlchemy models defined in `hummingbot/model/`:
- `Order`: Stores the initial state and metadata of an order [hummingbot/model/order.py:11-39]().
- `TradeFill`: Stores execution details for every fill event, including `price`, `amount`, and `trade_fee` [hummingbot/model/trade_fill.py:14-43]().
- `RangePositionUpdate`: Tracks Liquidity Provider (LP) events for AMM/CLMM connectors, storing `lower_price`, `upper_price`, and `position_address` [hummingbot/model/range_position_update.py:7-41]().

Sources: [hummingbot/connector/markets_recorder.py:51-119](), [hummingbot/model/sql_connection_manager.py:71-77](), [hummingbot/model/trade_fill.py:14-43](), [hummingbot/model/range_position_update.py:7-41]()

## Event Data Flow Example: Order Filling

When an order is filled on an exchange, the following data flow occurs:

1.  **Connector Update**: The exchange-specific connector (e.g., `BinanceExchange`) receives a trade execution message.
2.  **Event Creation**: The connector creates an `OrderFilledEvent` object [hummingbot/core/event/events.py:158]().
3.  **Trigger**: The connector calls `c_trigger_event(MarketEvent.OrderFilled, order_filled_event)` [hummingbot/connector/connector_base.pyx:16]().
4.  **Strategy Reaction**: Any strategy (e.g., `PureMarketMaking`) listening to this event receives the data to update its internal `OrderTracker`.
5.  **Persistence**: `MarketsRecorder` receives the event via its `_fill_order_forwarder` [hummingbot/connector/markets_recorder.py:98]() and creates a `TradeFill` record in the database [hummingbot/model/trade_fill.py:14]().

Sources: [hummingbot/core/event/events.py:158-171](), [hummingbot/connector/markets_recorder.py:98-109](), [hummingbot/model/trade_fill.py:14-43]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.dockerignore](.dockerignore)
- [.github/actions/install_env_and_hb/action.yml](.github/actions/install_env_and_hb/action.yml)
- [.github/workflows/workflow.yml](.github/workflows/workflow.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [conf/.gitignore](conf/.gitignore)
- [conf/__init__.py](conf/__init__.py)
- [conf/connectors/__init__.py](conf/connectors/__init__.py)
- [conf/strategies/__init__.py](conf/strategies/__init__.py)
- [docker-compose.yml](docker-compose.yml)
- [hummingbot/client/command/__init__.py](hummingbot/client/command/__init__.py)
- [hummingbot/client/command/balance_command.py](hummingbot/client/command/balance_command.py)
- [hummingbot/client/command/config_command.py](hummingbot/client/command/config_command.py)
- [hummingbot/client/command/connect_command.py](hummingbot/client/command/connect_command.py)
- [hummingbot/client/command/create_command.py](hummingbot/client/command/create_command.py)
- [hummingbot/client/command/exit_command.py](hummingbot/client/command/exit_command.py)
- [hummingbot/client/command/gateway_api_manager.py](hummingbot/client/command/gateway_api_manager.py)
- [hummingbot/client/command/gateway_command.py](hummingbot/client/command/gateway_command.py)
- [hummingbot/client/command/import_command.py](hummingbot/client/command/import_command.py)
- [hummingbot/client/command/start_command.py](hummingbot/client/command/start_command.py)
- [hummingbot/client/command/status_command.py](hummingbot/client/command/status_command.py)
- [hummingbot/client/command/stop_command.py](hummingbot/client/command/stop_command.py)
- [hummingbot/client/config/client_config_map.py](hummingbot/client/config/client_config_map.py)
- [hummingbot/client/config/conf_migration.py](hummingbot/client/config/conf_migration.py)
- [hummingbot/client/config/config_crypt.py](hummingbot/client/config/config_crypt.py)
- [hummingbot/client/config/config_helpers.py](hummingbot/client/config/config_helpers.py)
- [hummingbot/client/config/config_validators.py](hummingbot/client/config/config_validators.py)
- [hummingbot/client/config/fee_overrides_config_map.py](hummingbot/client/config/fee_overrides_config_map.py)
- [hummingbot/client/config/global_config_map.py](hummingbot/client/config/global_config_map.py)
- [hummingbot/client/config/security.py](hummingbot/client/config/security.py)
- [hummingbot/client/hummingbot_application.py](hummingbot/client/hummingbot_application.py)
- [hummingbot/client/settings.py](hummingbot/client/settings.py)
- [hummingbot/client/ui/__init__.py](hummingbot/client/ui/__init__.py)
- [hummingbot/client/ui/completer.py](hummingbot/client/ui/completer.py)
- [hummingbot/client/ui/parser.py](hummingbot/client/ui/parser.py)
- [hummingbot/core/gateway/__init__.py](hummingbot/core/gateway/__init__.py)
- [hummingbot/core/gateway/gateway_http_client.py](hummingbot/core/gateway/gateway_http_client.py)
- [hummingbot/core/rate_oracle/rate_oracle.py](hummingbot/core/rate_oracle/rate_oracle.py)
- [hummingbot/core/utils/__init__.py](hummingbot/core/utils/__init__.py)
- [hummingbot/core/utils/async_call_scheduler.py](hummingbot/core/utils/async_call_scheduler.py)
- [hummingbot/core/utils/estimate_fee.py](hummingbot/core/utils/estimate_fee.py)
- [hummingbot/core/utils/gateway_config_utils.py](hummingbot/core/utils/gateway_config_utils.py)
- [hummingbot/core/utils/trading_pair_fetcher.py](hummingbot/core/utils/trading_pair_fetcher.py)
- [hummingbot/templates/conf_fee_overrides_TEMPLATE.yml](hummingbot/templates/conf_fee_overrides_TEMPLATE.yml)
- [hummingbot/user/user_balances.py](hummingbot/user/user_balances.py)
- [test/hummingbot/client/config/test_security.py](test/hummingbot/client/config/test_security.py)
- [test/hummingbot/client/ui/test_login_prompt.py](test/hummingbot/client/ui/test_login_prompt.py)
- [test/hummingbot/core/rate_oracle/test_rate_oracle.py](test/hummingbot/core/rate_oracle/test_rate_oracle.py)
- [test/hummingbot/core/test_network_base.py](test/hummingbot/core/test_network_base.py)
- [test/hummingbot/core/utils/test_map_df_to_str.py](test/hummingbot/core/utils/test_map_df_to_str.py)
- [test/hummingbot/strategy/__init__.py](test/hummingbot/strategy/__init__.py)

</details>



## Purpose and Scope

The Configuration System manages all configurable parameters in Hummingbot, including global client settings, strategy-specific parameters, connector credentials, and fee overrides. It provides a Pydantic-based validation framework with YAML persistence, encrypted storage for sensitive data via the `Security` module, and interactive prompts for user input.

This system ensures that trading strategies and exchange connectors receive validated, secure data at runtime while allowing users to manage complex configurations through the terminal interface.

---

## Configuration Architecture Overview

The configuration system consists of three primary types of configuration, each managed through a unified Pydantic-based interface and wrapped by an adapter for CLI interaction.

Title: Configuration System Architecture
```mermaid
graph TB
    subgraph "Configuration Models"
        CLIENT["ClientConfigMap<br/>(Global Settings)"]
        STRATEGY["Strategy ConfigMaps<br/>(Per-Strategy Parameters)"]
        CONNECTOR["Connector ConfigMaps<br/>(API Keys/Credentials)"]
    end
    
    subgraph "Adapter Layer"
        ADAPTER["ClientConfigAdapter<br/>(Pydantic Wrapper)"]
        TRAVERSAL["traverse()<br/>config_paths()"]
    end
    
    subgraph "File System"
        CLIENT_YML["conf/conf_client.yml"]
        STRAT_YML["conf/strategies/*.yml"]
        CONN_YML["conf/connectors/*.yml"]
        TEMPLATES["templates/*TEMPLATE.yml"]
    end
    
    subgraph "Security Layer"
        SECURITY["Security (Singleton)"]
        ENCRYPT["encrypt_secret_value()<br/>decrypt_secret_value()"]
    end
    
    subgraph "Core Application"
        HBAPP["HummingbotApplication"]
        COMMANDS["Config Commands<br/>(create, import, config)"]
    end
    
    CLIENT --> ADAPTER
    STRATEGY --> ADAPTER
    CONNECTOR --> ADAPTER
    
    ADAPTER --> TRAVERSAL
    
    CLIENT_YML -.loads.- CLIENT
    STRAT_YML -.loads.- STRATEGY
    CONN_YML -.loads.- CONNECTOR
    TEMPLATES -.creates.- STRAT_YML
    
    ADAPTER --> SECURITY
    SECURITY --> ENCRYPT
    
    HBAPP --> ADAPTER
    COMMANDS --> ADAPTER
```
**Sources**: [hummingbot/client/config/config_helpers.py:58-136](), [hummingbot/client/config/client_config_map.py:44-110](), [hummingbot/client/config/security.py:1-40](), [hummingbot/client/settings.py:32-38]()

---

## Configuration Types

### ClientConfigMap (Global Configuration)

The `ClientConfigMap` defines global application settings that apply across all strategies and sessions. It is a Pydantic model defined in `hummingbot/client/config/client_config_map.py`.

| Configuration Group | Key Parameters | Purpose |
|---------------------|----------------|---------|
| **Kill Switch** | `kill_switch_mode`, `kill_switch_rate` | Automatic bot shutdown on profit/loss threshold. |
| **MQTT Bridge** | `mqtt_host`, `mqtt_port`, `mqtt_autostart` | Remote control and monitoring settings. |
| **Gateway** | `gateway_api_host`, `gateway_api_port` | Connection settings for the Gateway DEX middleware. |
| **Rate Oracle** | `rate_oracle_source` | Global price conversion source (e.g., Binance, CoinGecko). |
| **UI Colors** | `top_pane`, `output_pane`, etc. | Terminal color customization for the CLI. |
| **Market Data** | `market_data_collection_enabled` | Background OHLCV and order book data collection. |

**Sources**: [hummingbot/client/config/client_config_map.py:44-108](), [hummingbot/client/config/client_config_map.py:111-183](), [hummingbot/client/command/config_command.py:49-88]()

### Strategy and Connector Configuration

Strategy and Connector configurations extend `BaseClientModel` or `BaseConnectorConfigMap`. 

*   **Strategy Config**: Each strategy (V1 or V2) has a specific map. V2 strategies utilize `StrategyV2ConfigBase`.
*   **Connector Config**: Stores exchange-specific credentials. Fields are often marked as `is_secure=True` to trigger encryption.
*   **Field Metadata**: Fields use `json_schema_extra` to define interactive prompts used by the `HummingbotCLI`.

```python
# Example of Field Metadata
mqtt_host: str = Field(
    default="localhost",
    json_schema_extra={"prompt": lambda cm: "Set the MQTT hostname to connect to (e.g. localhost)"}
)
```

**Sources**: [hummingbot/client/config/client_config_map.py:45-48](), [hummingbot/client/config/config_helpers.py:156-165](), [hummingbot/client/settings.py:73-88]()

---

## ClientConfigAdapter System

The `ClientConfigAdapter` is a wrapper around Pydantic models that provides an interface for the Hummingbot CLI to traverse, validate, and prompt for configuration values.

Title: ClientConfigAdapter Entity Relationship
```mermaid
graph TB
    subgraph "Adapter Interface [ClientConfigAdapter]"
        ADAPTER["ClientConfigAdapter"]
        TRAVERSE["traverse()<br/>→ Generator[ConfigTraversalItem]"]
        PATHS["config_paths()<br/>→ Generator[str]"]
        PROMPT["get_client_prompt(attr)<br/>→ Optional[str]"]
    end
    
    subgraph "Data Entity [ConfigTraversalItem]"
        ITEM["ConfigTraversalItem"]
        DEPTH["depth: int"]
        CPATH["config_path: str"]
        CVALUE["value: Any"]
        PVALUE["printable_value: str"]
        CFD["client_field_data: ClientFieldData"]
    end
    
    ADAPTER --> TRAVERSE
    TRAVERSE --> ITEM
    ITEM --> DEPTH
    ITEM --> CPATH
    ITEM --> CVALUE
    ITEM --> PVALUE
    ITEM --> CFD
```

**Key Behaviors**:
*   **Traversal**: The `traverse()` method recursively yields `ConfigTraversalItem` objects, allowing the CLI to render nested configurations in tables. [hummingbot/client/config/config_helpers.py:104-136]()
*   **Validation**: When a value is set via the adapter, it triggers the underlying Pydantic model's validation. [hummingbot/client/config/config_helpers.py:68-76]()
*   **Printable Values**: Secure fields (like API keys) are masked during traversal by checking `is_secure()`. [hummingbot/client/config/config_helpers.py:151-154]()

**Sources**: [hummingbot/client/config/config_helpers.py:58-94](), [hummingbot/client/config/config_helpers.py:46-56]()

---

## Security and Encryption

The `Security` module manages the lifecycle of sensitive data. It uses a singleton pattern to ensure API keys are decrypted only after a successful user login and are stored securely in memory.

Title: Security Decryption Flow
```mermaid
sequenceDiagram
    participant User
    participant CLI as HummingbotCLI
    participant Sec as Security (Singleton)
    participant SM as BaseSecretsManager
    participant File as conf/connectors/*.yml

    User->>CLI: Enter Password
    CLI->>Sec: login(password)
    Sec->>SM: initialize(password)
    Sec->>File: Load encrypted YAMLs
    Sec->>Sec: decrypt_all_secure_data()
    Sec-->>CLI: Decryption Complete
```

**Key Implementation Details**:
*   **Wait Mechanism**: Connectors call `wait_til_decryption_done()` to ensure they don't attempt to use API keys before the user has logged in. [hummingbot/client/config/security.py:70-73]()
*   **Decryption**: `decrypt_secret_value()` handles the conversion of encrypted strings back to plaintext using the derived key from the user's password. [hummingbot/client/config/security.py:112-120]()
*   **API Key Access**: The `api_keys()` method provides a decrypted dictionary of credentials for a specific connector. [hummingbot/client/config/security.py:122-132]()

**Sources**: [hummingbot/client/config/security.py:1-150](), [hummingbot/client/command/gateway_command.py:14]()

---

## Loading, Saving, and Fee Overrides

### Configuration Persistence
Hummingbot uses `ruamel.yaml` to preserve formatting and comments in configuration files.

*   **Loading**: `load_client_config_map_from_file()` reads `conf/conf_client.yml` to initialize the global state. [hummingbot/client/config/config_helpers.py:648-658]()
*   **Saving**: `save_to_yml()` serializes a `ClientConfigAdapter` back to disk, ensuring that fields marked as `is_secure` are encrypted before writing. [hummingbot/client/config/config_helpers.py:709-758]()

### Fee Overrides
Users can manually specify trading fees that override the default values fetched from exchanges.

*   **Path**: `conf/conf_fee_overrides.yml` [hummingbot/client/settings.py:34]()
*   **Map**: `fee_overrides_config_map` stores these manual settings. [hummingbot/client/config/fee_overrides_config_map.py:26]()
*   **Template**: A template is provided in `hummingbot/templates/conf_fee_overrides_TEMPLATE.yml` to guide users. [hummingbot/client/settings.py:31]()

**Sources**: [hummingbot/client/config/config_helpers.py:26](), [hummingbot/client/settings.py:33-35](), [hummingbot/client/hummingbot_application.py:11-17]()

---

## Configuration Commands Reference

The configuration system is controlled via several CLI commands:

| Command | Handler | Purpose |
|---------|---------|---------|
| `config` | `ConfigCommand.config()` | View or modify global and strategy parameters. [hummingbot/client/command/config_command.py:99-111]() |
| `connect` | `ConnectCommand.connect()` | Interactively set up exchange API keys. [hummingbot/client/ui/parser.py:44-46]() |
| `gateway config` | `GatewayCommand.gateway_config()` | Manage settings for the Gateway DEX bridge. [hummingbot/client/command/gateway_command.py:129-132]() |
| `import` | `ImportCommand.import_command()` | Load an existing strategy configuration file. [hummingbot/client/ui/parser.py:53-55]() |

**Sources**: [hummingbot/client/command/config_command.py:98-151](), [hummingbot/client/command/gateway_command.py:46-68](), [hummingbot/client/hummingbot_application.py:164-175]()

---

# Page: Strategy Framework

# Strategy Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/client/config/config_data_types.py](hummingbot/client/config/config_data_types.py)
- [hummingbot/client/config/strategy_config_data_types.py](hummingbot/client/config/strategy_config_data_types.py)
- [hummingbot/connector/exchange/paper_trade/__init__.py](hummingbot/connector/exchange/paper_trade/__init__.py)
- [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pxd](hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pxd)
- [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx](hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx)
- [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making_config_map_pydantic.py](hummingbot/strategy/avellaneda_market_making/avellaneda_market_making_config_map_pydantic.py)
- [hummingbot/strategy/cross_exchange_market_making/cross_exchange_market_making.py](hummingbot/strategy/cross_exchange_market_making/cross_exchange_market_making.py)
- [hummingbot/strategy/cross_exchange_market_making/cross_exchange_market_making_config_map_pydantic.py](hummingbot/strategy/cross_exchange_market_making/cross_exchange_market_making_config_map_pydantic.py)
- [hummingbot/strategy/cross_exchange_market_making/start.py](hummingbot/strategy/cross_exchange_market_making/start.py)
- [hummingbot/strategy/order_tracker.pxd](hummingbot/strategy/order_tracker.pxd)
- [hummingbot/strategy/order_tracker.pyx](hummingbot/strategy/order_tracker.pyx)
- [hummingbot/strategy/perpetual_market_making/perpetual_market_making.py](hummingbot/strategy/perpetual_market_making/perpetual_market_making.py)
- [hummingbot/strategy/strategy_base.pxd](hummingbot/strategy/strategy_base.pxd)
- [hummingbot/strategy/strategy_base.pyx](hummingbot/strategy/strategy_base.pyx)
- [hummingbot/strategy/strategy_py_base.pyx](hummingbot/strategy/strategy_py_base.pyx)
- [test/hummingbot/client/config/test_strategy_config_data_types.py](test/hummingbot/client/config/test_strategy_config_data_types.py)
- [test/hummingbot/strategy/avellaneda_market_making/test_avellaneda_market_making_config_map_pydantic.py](test/hummingbot/strategy/avellaneda_market_making/test_avellaneda_market_making_config_map_pydantic.py)
- [test/hummingbot/strategy/cross_exchange_market_making/test_cross_exchange_market_making_config_map_pydantic.py](test/hummingbot/strategy/cross_exchange_market_making/test_cross_exchange_market_making_config_map_pydantic.py)
- [test/hummingbot/strategy/perpetual_market_making/test_perpetual_market_making.py](test/hummingbot/strategy/perpetual_market_making/test_perpetual_market_making.py)
- [test/hummingbot/strategy/test_order_tracker.py](test/hummingbot/strategy/test_order_tracker.py)

</details>



This page documents the **V1 strategy framework**: the base classes, lifecycle hooks, order tracking, and tick-driven execution model used by all V1 built-in strategies. It covers `StrategyBase`, `StrategyPyBase`, and `OrderTracker` — the machinery that every V1 strategy is built on top of.

For the newer controller-based framework, see the V2 Strategy Framework [2.5](). For the specific built-in strategies that extend this framework, see the Trading Strategies section [3]().

---

## Overview

V1 strategies are classes (often written in Cython for performance) that inherit from `StrategyBase`. The framework provides:

- A **tick-based execution loop** driven by the application `Clock`.
- **Automatic event listener registration** on every connector attached to a strategy.
- An **`OrderTracker`** that maintains the in-memory state of all tracked limit and market orders.
- A two-tier class design: a Cython base (`StrategyBase`) for performance-critical dispatch, and a Python bridge (`StrategyPyBase`) so pure-Python strategies can override behavior without touching Cython.

---

## Class Hierarchy

**Strategy Framework Class Hierarchy**

```mermaid
classDiagram
    class TimeIterator {
        +c_start(clock, timestamp)
        +c_tick(timestamp)
        +c_stop(clock)
    }
    class StrategyBase {
        +_sb_markets: set
        +_sb_order_tracker: OrderTracker
        +init_params()
        +format_status()
        +c_add_markets(markets)
        +c_remove_markets(markets)
        +buy_with_specific_market()
        +sell_with_specific_market()
        +c_cancel_order()
    }
    class StrategyPyBase {
        +start(clock, timestamp)
        +stop(clock)
        +tick(timestamp)
        +did_create_buy_order()
        +did_create_sell_order()
        +did_fill_order()
        +did_cancel_order()
        +did_complete_buy_order()
        +did_complete_sell_order()
    }
    class OrderTracker {
        +_tracked_limit_orders: dict
        +_tracked_market_orders: dict
        +_in_flight_cancels: OrderedDict
        +_in_flight_pending_created: set
        +c_start_tracking_limit_order()
        +c_stop_tracking_limit_order()
        +c_check_and_track_cancel()
    }
    class CrossExchangeMarketMakingStrategy {
        +init_params()
        +format_status()
    }
    class PerpetualMarketMakingStrategy {
        +init_params()
        +format_status()
        +tick(timestamp)
    }
    TimeIterator <|-- StrategyBase
    TimeIterator <|-- OrderTracker
    StrategyBase <|-- StrategyPyBase
    StrategyPyBase <|-- CrossExchangeMarketMakingStrategy
    StrategyPyBase <|-- PerpetualMarketMakingStrategy
```

Sources: [hummingbot/strategy/strategy_base.pyx:105-146](), [hummingbot/strategy/strategy_py_base.pyx:21-44](), [hummingbot/strategy/order_tracker.pyx:22-39](), [hummingbot/strategy/cross_exchange_market_making/cross_exchange_market_making.py:55-86](), [hummingbot/strategy/perpetual_market_making/perpetual_market_making.py:39-82]()

---

## StrategyBase

`StrategyBase` is defined in [hummingbot/strategy/strategy_base.pyx:105-146]() and declared in [hummingbot/strategy/strategy_base.pxd:8-69](). It extends `TimeIterator`, the Cython base class that the `Clock` drives each second.

### Key Fields

| Field | Type | Purpose |
|---|---|---|
| `_sb_markets` | `set` | All connectors registered with this strategy |
| `_sb_order_tracker` | `OrderTracker` | Tracks all in-flight limit and market orders |
| `_sb_delegate_lock` | `bool` | Prevents re-entrant event dispatch |

### The `init_params` Pattern

Because `StrategyBase` is a Cython extension type, constructor parameters are not introspectable in the same way as pure Python classes. All V1 strategies follow a two-step initialization:

```python
strategy = CrossExchangeMarketMakingStrategy()   # Cython/Python __init__
strategy.init_params(                            # all real params here
    config_map=...,
    market_pairs=...,
    ...
)
```

`StrategyBase.init_params` raises `NotImplementedError`; each concrete strategy must override it. The purpose is to make parameters discoverable via Python introspection.

Sources: [hummingbot/strategy/strategy_base.pyx:148-154](), [hummingbot/strategy/cross_exchange_market_making/cross_exchange_market_making.py:80-138]()

---

## Event Listener Registration

When a connector is added to a strategy via `c_add_markets`, `StrategyBase` automatically registers one Cython `EventListener` per market event type on the connector. The listeners call `c_did_*` methods on the strategy.

**Event Listener Registration Flow**

```mermaid
sequenceDiagram
    participant "Strategy.c_add_markets" as AddMarkets
    participant "ConnectorBase.c_add_listener" as AddListener
    participant "BuyOrderCreatedListener" as Listener
    participant "StrategyBase.c_did_create_buy_order" as Handler

    AddMarkets->>AddListener: "BUY_ORDER_CREATED_EVENT_TAG"
    AddMarkets->>AddListener: "SELL_ORDER_CREATED_EVENT_TAG"
    AddMarkets->>AddListener: "ORDER_FILLED_EVENT_TAG"
    AddMarkets->>AddListener: "ORDER_FAILURE_EVENT_TAG"
    AddMarkets->>AddListener: "ORDER_CANCELED_EVENT_TAG"
    AddMarkets->>AddListener: "ORDER_EXPIRED_EVENT_TAG"
    AddMarkets->>AddListener: "BUY_ORDER_COMPLETED_EVENT_TAG"
    AddMarkets->>AddListener: "SELL_ORDER_COMPLETED_EVENT_TAG"
    AddMarkets->>AddListener: "FUNDING_PAYMENT_COMPLETED_EVENT_TAG"

    Listener->>Handler: "c_call(event_object)"
    Handler->>Handler: "strategy reacts to event"
```

Sources: [hummingbot/strategy/strategy_base.pyx:128-143](), [hummingbot/strategy/strategy_base.pyx:295-315]()

### Event Tag Constants

`StrategyBase` exposes the relevant `MarketEvent` and `AccountEvent` integer values as class-level constants so the Cython dispatch layer does not need to reference the Python enum at runtime:

| Constant | Value Source |
|---|---|
| `BUY_ORDER_COMPLETED_EVENT_TAG` | `MarketEvent.BuyOrderCompleted.value` |
| `SELL_ORDER_COMPLETED_EVENT_TAG` | `MarketEvent.SellOrderCompleted.value` |
| `ORDER_FILLED_EVENT_TAG` | `MarketEvent.OrderFilled.value` |
| `ORDER_CANCELED_EVENT_TAG` | `MarketEvent.OrderCancelled.value` |
| `ORDER_EXPIRED_EVENT_TAG` | `MarketEvent.OrderExpired.value` |
| `ORDER_FAILURE_EVENT_TAG` | `MarketEvent.OrderFailure.value` |
| `BUY_ORDER_CREATED_EVENT_TAG` | `MarketEvent.BuyOrderCreated.value` |
| `SELL_ORDER_CREATED_EVENT_TAG` | `MarketEvent.SellOrderCreated.value` |

Sources: [hummingbot/strategy/strategy_base.pyx:106-119]()

### Event Hook Methods

`StrategyBase` defines `cdef` (Cython-only) hook methods with empty default implementations. Concrete Cython strategies override the `c_did_*` versions directly:

| Cython hook | Triggered by |
|---|---|
| `c_did_create_buy_order` | `BuyOrderCreatedEvent` |
| `c_did_create_sell_order` | `SellOrderCreatedEvent` |
| `c_did_fill_order` | `OrderFilledEvent` |
| `c_did_fail_order` | `MarketOrderFailureEvent` |
| `c_did_cancel_order` | `OrderCancelledEvent` |
| `c_did_expire_order` | `OrderExpiredEvent` |
| `c_did_complete_buy_order` | `BuyOrderCompletedEvent` |
| `c_did_complete_sell_order` | `SellOrderCompletedEvent` |

Each `c_did_complete_*` and `c_did_fail_order` / `c_did_cancel_order` hook also has a corresponding `c_did_*_tracker` variant that automatically updates the `OrderTracker`.

Sources: [hummingbot/strategy/strategy_base.pyx:34-102](), [hummingbot/strategy/strategy_base.pyx:367-462]()

---

## StrategyPyBase

`StrategyPyBase` ([hummingbot/strategy/strategy_py_base.pyx:21-129]()) is a thin Cython subclass of `StrategyBase` that bridges the Cython event dispatch layer to normal Python method overrides.

It overrides every `cdef c_did_*` method and delegates to a Python `def did_*` method. It also exposes Python-callable `start`, `stop`, and `tick` hooks:

```
c_start  →  StrategyBase.c_start  +  self.start(clock, timestamp)
c_stop   →  StrategyBase.c_stop   +  self.stop(clock)
c_tick   →  StrategyBase.c_tick   +  self.tick(timestamp)
```

`tick(timestamp)` raises `NotImplementedError` by default; subclasses must implement it.

**StrategyPyBase Hook Bridge**

```mermaid
flowchart LR
    subgraph "Cython Layer (StrategyBase)"
        C1["c_did_create_buy_order"]
        C2["c_did_fill_order"]
        C3["c_did_cancel_order"]
        C4["c_did_complete_buy_order"]
        C5["c_tick"]
    end
    subgraph "Python Layer (StrategyPyBase)"
        P1["did_create_buy_order()"]
        P2["did_fill_order()"]
        P3["did_cancel_order()"]
        P4["did_complete_buy_order()"]
        P5["tick(timestamp)"]
    end
    subgraph "Concrete Python Strategy"
        U1["override did_fill_order()"]
        U2["override tick()"]
    end
    C1 --> P1
    C2 --> P2
    C3 --> P3
    C4 --> P4
    C5 --> P5
    P2 --> U1
    P5 --> U2
```

Sources: [hummingbot/strategy/strategy_py_base.pyx:21-129]()

Strategies like `CrossExchangeMarketMakingStrategy` and `PerpetualMarketMakingStrategy` extend `StrategyPyBase` rather than `StrategyBase` directly.

---

## OrderTracker

`OrderTracker` ([hummingbot/strategy/order_tracker.pyx:22-39]()) is a `TimeIterator` that maintains the authoritative in-process record of every order placed by a strategy.

### Data Structures

| Field | Type | Contents |
|---|---|---|
| `_tracked_limit_orders` | `dict` | Active limit orders by market pair |
| `_tracked_market_orders` | `dict` | Active market orders by market pair |
| `_shadow_tracked_limit_orders` | `dict` | Mirrors active orders; retained for `SHADOW_MAKER_ORDER_KEEP_ALIVE_DURATION` (180 s) after removal |
| `_in_flight_cancels` | `OrderedDict` | Order IDs for which a cancel was submitted; expires after `CANCEL_EXPIRY_DURATION` (60 s) |
| `_in_flight_pending_created` | `set` | Order IDs submitted but not yet acknowledged |

Sources: [hummingbot/strategy/order_tracker.pyx:25-38]()

### Order State Transitions

**OrderTracker State Machine**

```mermaid
stateDiagram-v2
    [*] --> "PendingCreate": "c_add_create_order_pending()"
    "PendingCreate" --> "TrackedActive": "c_start_tracking_limit_order()"
    "TrackedActive" --> "InFlightCancel": "c_check_and_track_cancel()"
    "TrackedActive" --> "Removed": "c_stop_tracking_limit_order()"
    "InFlightCancel" --> "Removed": "c_did_cancel_order_tracker()"
    "Removed" --> "ShadowTracked": "shadow GC delayed 180s"
    "ShadowTracked" --> [*]: "c_check_and_cleanup_shadow_records()"
```

Sources: [hummingbot/strategy/order_tracker.pyx:148-290](), [hummingbot/strategy/order_tracker.pxd:7-34]()

### Key Methods

| Method | Description |
|---|---|
| `c_start_tracking_limit_order` | Adds to `_tracked_limit_orders` and `_shadow_tracked_limit_orders` |
| `c_stop_tracking_limit_order` | Removes from active; schedules shadow GC |
| `c_check_and_track_cancel` | Returns `True` and records cancel if no duplicate in flight |
| `c_has_in_flight_cancel` | Returns `True` if cancel is pending and not yet expired |

Sources: [hummingbot/strategy/order_tracker.pyx:148-290]()

---

## Tick-Based Execution Model

The application `Clock` calls `c_tick(timestamp)` on every registered `TimeIterator` once per second. For strategies, this is where the core logic resides.

**Tick Execution Call Chain**

```mermaid
sequenceDiagram
    participant "Clock" as CLK
    participant "StrategyPyBase.c_tick" as SPB
    participant "StrategyBase.c_tick" as SB
    participant "OrderTracker.c_tick" as OT
    participant "ConcreteStrategy.tick" as STRAT

    CLK->>SPB: "c_tick(timestamp)"
    SPB->>SB: "StrategyBase.c_tick(timestamp)"
    SB->>OT: "_sb_order_tracker.c_tick(timestamp)"
    OT-->>SB: "cleanup shadow records"
    SB-->>SPB: "return"
    SPB->>STRAT: "tick(timestamp)"
    STRAT->>STRAT: "strategy logic execution"
```

Sources: [hummingbot/strategy/strategy_py_base.pyx:39-41](), [hummingbot/strategy/strategy_base.pyx:282-293](), [hummingbot/strategy/order_tracker.pyx:126-129]()

---

## Configuration Integration

V1 strategies often use Pydantic models for configuration, such as `AvellanedaMarketMakingConfigMap` or `CrossExchangeMarketMakingConfigMap`.

**Config to Strategy Association**

```mermaid
classDiagram
    class BaseTradingStrategyConfigMap {
        +exchange: str
        +market: str
    }
    class AvellanedaMarketMakingConfigMap {
        +order_amount: Decimal
        +risk_factor: Decimal
        +execution_timeframe_mode: Union
    }
    BaseTradingStrategyConfigMap <|-- AvellanedaMarketMakingConfigMap
```

Sources: [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making_config_map_pydantic.py:156-188](), [hummingbot/strategy/cross_exchange_market_making/cross_exchange_market_making_config_map_pydantic.py:223-230]()

The `start.py` module in each strategy directory bridges these configurations to the strategy instance. For example, `hummingbot/strategy/cross_exchange_market_making/start.py` extracts values from the config map to initialize the `CrossExchangeMarketMakingStrategy`.

Sources: [hummingbot/strategy/cross_exchange_market_making/start.py:12-77]()

---

## MarketTradingPairTuple

Strategies reference connectors through `MarketTradingPairTuple` ([hummingbot/strategy/market_trading_pair_tuple.py]()), a named tuple of `(market, trading_pair, base_asset, quote_asset)`. It is the primary key used by `OrderTracker` to bucket orders and serves as the unit passed to order placement methods.

Sources: [hummingbot/strategy/market_trading_pair_tuple.py:1-11](), [hummingbot/strategy/cross_exchange_market_making/start.py:54-57]()

---

# Page: Strategy V2 Framework

# Strategy V2 Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/strategy/strategy_v2_base.py](hummingbot/strategy/strategy_v2_base.py)
- [hummingbot/strategy_v2/__init__.py](hummingbot/strategy_v2/__init__.py)
- [hummingbot/strategy_v2/controllers/controller_base.py](hummingbot/strategy_v2/controllers/controller_base.py)
- [hummingbot/strategy_v2/controllers/directional_trading_controller_base.py](hummingbot/strategy_v2/controllers/directional_trading_controller_base.py)
- [hummingbot/strategy_v2/controllers/market_making_controller_base.py](hummingbot/strategy_v2/controllers/market_making_controller_base.py)
- [hummingbot/strategy_v2/executors/arbitrage_executor/arbitrage_executor.py](hummingbot/strategy_v2/executors/arbitrage_executor/arbitrage_executor.py)
- [hummingbot/strategy_v2/executors/arbitrage_executor/data_types.py](hummingbot/strategy_v2/executors/arbitrage_executor/data_types.py)
- [hummingbot/strategy_v2/executors/data_types.py](hummingbot/strategy_v2/executors/data_types.py)
- [hummingbot/strategy_v2/executors/dca_executor/data_types.py](hummingbot/strategy_v2/executors/dca_executor/data_types.py)
- [hummingbot/strategy_v2/executors/dca_executor/dca_executor.py](hummingbot/strategy_v2/executors/dca_executor/dca_executor.py)
- [hummingbot/strategy_v2/executors/executor_base.py](hummingbot/strategy_v2/executors/executor_base.py)
- [hummingbot/strategy_v2/executors/executor_orchestrator.py](hummingbot/strategy_v2/executors/executor_orchestrator.py)
- [hummingbot/strategy_v2/executors/grid_executor/__init__.py](hummingbot/strategy_v2/executors/grid_executor/__init__.py)
- [hummingbot/strategy_v2/executors/grid_executor/data_types.py](hummingbot/strategy_v2/executors/grid_executor/data_types.py)
- [hummingbot/strategy_v2/executors/grid_executor/grid_executor.py](hummingbot/strategy_v2/executors/grid_executor/grid_executor.py)
- [hummingbot/strategy_v2/executors/order_executor/__init__.py](hummingbot/strategy_v2/executors/order_executor/__init__.py)
- [hummingbot/strategy_v2/executors/order_executor/data_types.py](hummingbot/strategy_v2/executors/order_executor/data_types.py)
- [hummingbot/strategy_v2/executors/order_executor/order_executor.py](hummingbot/strategy_v2/executors/order_executor/order_executor.py)
- [hummingbot/strategy_v2/executors/position_executor/data_types.py](hummingbot/strategy_v2/executors/position_executor/data_types.py)
- [hummingbot/strategy_v2/executors/position_executor/position_executor.py](hummingbot/strategy_v2/executors/position_executor/position_executor.py)
- [hummingbot/strategy_v2/executors/twap_executor/data_types.py](hummingbot/strategy_v2/executors/twap_executor/data_types.py)
- [hummingbot/strategy_v2/executors/twap_executor/twap_executor.py](hummingbot/strategy_v2/executors/twap_executor/twap_executor.py)
- [hummingbot/strategy_v2/executors/xemm_executor/data_types.py](hummingbot/strategy_v2/executors/xemm_executor/data_types.py)
- [hummingbot/strategy_v2/executors/xemm_executor/xemm_executor.py](hummingbot/strategy_v2/executors/xemm_executor/xemm_executor.py)
- [hummingbot/strategy_v2/models/executor_actions.py](hummingbot/strategy_v2/models/executor_actions.py)
- [hummingbot/strategy_v2/models/executors.py](hummingbot/strategy_v2/models/executors.py)
- [hummingbot/strategy_v2/models/executors_info.py](hummingbot/strategy_v2/models/executors_info.py)
- [hummingbot/strategy_v2/utils/common.py](hummingbot/strategy_v2/utils/common.py)
- [scripts/v2_with_controllers.py](scripts/v2_with_controllers.py)
- [test/hummingbot/connector/test_markets_recorder.py](test/hummingbot/connector/test_markets_recorder.py)
- [test/hummingbot/strategy/test_strategy_v2_base.py](test/hummingbot/strategy/test_strategy_v2_base.py)
- [test/hummingbot/strategy_v2/controllers/test_controller_base.py](test/hummingbot/strategy_v2/controllers/test_controller_base.py)
- [test/hummingbot/strategy_v2/controllers/test_directional_trading_controller_base.py](test/hummingbot/strategy_v2/controllers/test_directional_trading_controller_base.py)
- [test/hummingbot/strategy_v2/controllers/test_market_making_controller_base.py](test/hummingbot/strategy_v2/controllers/test_market_making_controller_base.py)
- [test/hummingbot/strategy_v2/executors/order_executor/__init__.py](test/hummingbot/strategy_v2/executors/order_executor/__init__.py)
- [test/hummingbot/strategy_v2/executors/order_executor/test_order_executor.py](test/hummingbot/strategy_v2/executors/order_executor/test_order_executor.py)
- [test/hummingbot/strategy_v2/executors/test_executor_orchestrator.py](test/hummingbot/strategy_v2/executors/test_executor_orchestrator.py)

</details>



## Purpose and Scope

This page documents the V2 strategy framework: `StrategyV2Base`, `StrategyV2ConfigBase`, the `ControllerBase`/`ControllerConfigBase` hierarchy, `ExecutorOrchestrator`, all built-in executor types, and the controller–executor action queue pattern that connects them.

For the V1 strategy framework (`StrategyBase` in Cython, `StrategyPyBase` hooks), see [2.4](). For the application startup sequence that loads and starts a V2 strategy, see [6.2](). For Gateway connectors used by `LPExecutor` and `ArbitrageExecutor`, see [5.2]().

---

## Architecture Overview

The V2 framework organizes trading logic into three layers:

| Layer | Class | Role |
|-------|-------|------|
| Strategy | `StrategyV2Base` | Clock-driven entry point; owns controllers and the orchestrator |
| Controller | `ControllerBase` | Async analysis loop; emits typed executor actions |
| Executor | `ExecutorBase` subclasses | Manages a single atomic trading operation to completion |

**High-Level Component Diagram**

```mermaid
graph TD
    Clock["Clock (tick)"] --> SV2B["StrategyV2Base"]
    SV2B -->|"creates"| MDP["MarketDataProvider"]
    SV2B -->|"creates"| EO["ExecutorOrchestrator"]
    SV2B -->|"creates 1..n"| CB["ControllerBase"]
    CB -->|"reads"| MDP
    CB -->|"put(List[ExecutorAction])"| AQ["actions_queue (asyncio.Queue)"]
    AQ -->|"listen_to_executor_actions task"| SV2B
    SV2B -->|"execute_actions"| EO
    SV2B -->|"on_tick: store_actions_proposal"| EO
    EO -->|"creates / stops / stores"| EX["ExecutorBase subclasses"]
    EX -->|"get_price, get_candles_df"| MDP
    MR["MarketsRecorder"] <-->|"persist/load executors + positions"| EO
```

Sources: [hummingbot/strategy/strategy_v2_base.py:256-290](), [hummingbot/strategy_v2/executors/executor_orchestrator.py:153-172](), [hummingbot/strategy_v2/controllers/controller_base.py:195-270]()

---

## Class Hierarchy

**Inheritance Tree**

```mermaid
graph TD
    StrategyPyBase["StrategyPyBase"] --> StrategyV2Base["StrategyV2Base"]
    BaseClientModel["BaseClientModel"] --> StrategyV2ConfigBase["StrategyV2ConfigBase"]
    BaseClientModel --> ControllerConfigBase["ControllerConfigBase"]
    ControllerConfigBase --> MarketMakingControllerConfigBase["MarketMakingControllerConfigBase"]
    ControllerConfigBase --> DirectionalTradingControllerConfigBase["DirectionalTradingControllerConfigBase"]
    RunnableBase["RunnableBase"] --> ControllerBase["ControllerBase"]
    RunnableBase --> ExecutorBase["ExecutorBase"]
    ControllerBase --> MarketMakingControllerBase["MarketMakingControllerBase"]
    ControllerBase --> DirectionalTradingControllerBase["DirectionalTradingControllerBase"]
    ExecutorBase --> PositionExecutor["PositionExecutor"]
    ExecutorBase --> DCAExecutor["DCAExecutor"]
    ExecutorBase --> GridExecutor["GridExecutor"]
    ExecutorBase --> ArbitrageExecutor["ArbitrageExecutor"]
    ExecutorBase --> TWAPExecutor["TWAPExecutor"]
    ExecutorBase --> XEMMExecutor["XEMMExecutor"]
    ExecutorBase --> OrderExecutor["OrderExecutor"]
    ExecutorBase --> LPExecutor["LPExecutor"]
```

Sources: [hummingbot/strategy/strategy_v2_base.py:176](), [hummingbot/strategy_v2/controllers/controller_base.py:58-127](), [hummingbot/strategy_v2/controllers/market_making_controller_base.py:17-212](), [hummingbot/strategy_v2/controllers/directional_trading_controller_base.py:20]()

---

## Configuration

### StrategyV2ConfigBase

[hummingbot/strategy/strategy_v2_base.py:61-173]()

Every V2 script requires a config class extending `StrategyV2ConfigBase`. It declares which controller YAML files to load and provides static utilities for parsing common config string formats.

| Field | Type | Description |
|-------|------|-------------|
| `script_file_name` | `str` | Typically set to `os.path.basename(__file__)` in the subclass |
| `controllers_config` | `List[str]` | Paths to controller YAML files, relative to `CONTROLLERS_CONF_DIR_PATH` |

**Key methods:**

| Method | Description |
|--------|-------------|
| `load_controller_configs()` | Reads each YAML, dynamically imports `{CONTROLLERS_MODULE}.{controller_type}.{controller_name}`, finds the `ControllerConfigBase` subclass, and instantiates it [hummingbot/strategy/strategy_v2_base.py:98-124]() |
| `update_markets(markets)` | Hook for adding strategy-level markets; returns `markets` unchanged by default |
| `parse_markets_str(v)` | Static utility — parses `"binance.BTC-USDT,ETH-USDT:kucoin.BTC-USDT"` into `Dict[str, Set[str]]` [hummingbot/strategy/strategy_v2_base.py:127-138]() |
| `parse_candles_config_str(v)` | Static utility — parses `"binance.BTC-USDT.1m.100"` into `List[CandlesConfig]` [hummingbot/strategy/strategy_v2_base.py:141-168]() |

Each controller YAML file must contain `controller_type` and `controller_name` fields. The loader builds the Python module path as `controllers.<controller_type>.<controller_name>`.

### ControllerConfigBase

[hummingbot/strategy_v2/controllers/controller_base.py:58-124]()

Base Pydantic model for all controller configurations. Fields may be marked `"is_updatable": True` in `json_schema_extra` — these are updated at runtime by `update_config()` without restarting executors.

| Field | Type | Updatable | Description |
|-------|------|-----------|-------------|
| `id` | `str` | No | Unique controller identifier; auto-generated if blank |
| `controller_name` | `str` | No | Module name within the controller type directory |
| `controller_type` | `str` | No | Subdirectory: `generic`, `market_making`, or `directional_trading` |
| `total_amount_quote` | `Decimal` | Yes | Total capital allocation in quote asset |
| `manual_kill_switch` | `bool` | Yes | When `True`, triggers graceful controller stop in `V2WithControllers` |
| `initial_positions` | `List[InitialPositionConfig]` | No | Pre-existing positions to seed at startup |

**Key methods:**

| Method | Description |
|--------|-------------|
| `update_markets(markets: MarketDict)` | Subclasses override to declare required connector/trading-pair combinations |
| `get_controller_class()` | Dynamically imports the module and returns the `ControllerBase` subclass [hummingbot/strategy_v2/controllers/controller_base.py:111-124]() |
| `set_id(id_value)` | Generates a unique Base58 ID using `generate_unique_id()` if none is provided [hummingbot/strategy_v2/controllers/controller_base.py:102-109]() |

---

## Strategy Layer: StrategyV2Base

[hummingbot/strategy/strategy_v2_base.py:176-805]()

`StrategyV2Base` extends `StrategyPyBase`. V2 infrastructure is always initialized regardless of whether controllers are configured.

### Initialization

[hummingbot/strategy/strategy_v2_base.py:256-289]()

```python
# Always initialized:
self.market_data_provider = MarketDataProvider(connectors)
self.actions_queue = asyncio.Queue()
self.listen_to_executor_actions_task = asyncio.create_task(self.listen_to_executor_actions())
self.executor_orchestrator = ExecutorOrchestrator(strategy=self, ...)

# Only when config is StrategyV2ConfigBase:
self.controllers: Dict[str, ControllerBase] = {}  # populated via initialize_controllers()
```

The `ExecutorOrchestrator` import is lazy-loaded to avoid a circular import: `strategy_v2_base → executor_orchestrator → executors → strategy_v2_base` [hummingbot/strategy/strategy_v2_base.py:49-58]().

### Two Usage Modes

| Mode | Config Type | `on_tick()` Behavior |
|------|-------------|----------------------|
| **Simple script** | `None` or plain `BaseModel` | Subclass overrides `on_tick()` directly; uses executors and `market_data_provider` on demand |
| **Controller mode** | `StrategyV2ConfigBase` | Default `on_tick()` runs orchestration; controllers emit actions via `actions_queue` |

In simple mode, `if self.controllers:` evaluates to `False` and the orchestration loop is skipped entirely.

### Market Initialization

`init_markets(config)` is a **class method** called before `__init__` (during the `start` command):

[hummingbot/strategy/strategy_v2_base.py:213-230]()

1. Calls `controller_config.update_markets(markets)` for each controller config.
2. Calls `config.update_markets(markets)` for the strategy config.
3. Stores the merged result in class variable `StrategyV2Base.markets`.

### Tick Processing

[hummingbot/strategy/strategy_v2_base.py:295-322]()

```
tick(timestamp)
  └─ if not ready_to_trade: check connectors, return early
  └─ on_tick()
       └─ if self.controllers:
            update_executors_info()          ← pull get_all_reports() from ExecutorOrchestrator
            update_controllers_configs()     ← reload YAMLs every config_update_interval seconds
            if market_data_provider.ready and not _is_stop_triggered:
              determine_executor_actions()
                create_actions_proposal()    ← NotImplementedError; override in subclass
                stop_actions_proposal()      ← NotImplementedError; override in subclass
                store_actions_proposal()     ← built-in: flush done executors to DB if buffer exceeded
              executor_orchestrator.execute_action(action) for each action
```

**Class-level constants:**

| Constant | Default | Description |
|----------|---------|-------------|
| `closed_executors_buffer` | `100` | Max done executors held in memory before DB flush |
| `config_update_interval` | `10` | Seconds between YAML reload cycles |
| `max_executors_close_attempts` | `10` | Shutdown retry iterations (2 seconds each) |

### The listen_to_executor_actions Task

[hummingbot/strategy/strategy_v2_base.py:690-706]()

A long-running `asyncio.Task` that bridges controller actions to the orchestrator:

1. `await self.actions_queue.get()` — blocks until a controller puts a batch.
2. `self.executor_orchestrator.execute_actions(actions)` — creates/stops executors.
3. `self.update_executors_info()` — refreshes executor state from the orchestrator.
4. `controller.executors_update_event.set()` — signals the controller it may proceed.

---

## Controller Layer: ControllerBase

[hummingbot/strategy_v2/controllers/controller_base.py:127-end]()

`ControllerBase` extends `RunnableBase` and runs an async `control_loop()` independent of the clock tick rate.

### Control Loop

Each `control_loop()` iteration calls `control_task()`:

[hummingbot/strategy_v2/controllers/controller_base.py:259-270]()

```
control_task()
  └─ if market_data_provider.ready AND executors_update_event.is_set():
       await update_processed_data()        ← subclass hook: fetch prices, run indicators
       determine_executor_actions()         ← subclass hook: decide creates/stops
       if actions:
         await send_actions(actions)
           └─ await actions_queue.put(actions)
           └─ executors_update_event.clear()   ← back-pressure: wait for ack before next cycle
```

`executors_update_event` is an `asyncio.Event`. It is **cleared** when actions are put on the queue [hummingbot/strategy_v2/controllers/controller_base.py:330](), and **set** again by `listen_to_executor_actions()` after the strategy processes them [hummingbot/strategy/strategy_v2_base.py:705](). This prevents a controller from generating a second batch before the first is executed.

### State Available to Controllers

| Attribute | Type | Updated By |
|-----------|------|------------|
| `executors_info` | `List[ExecutorInfo]` | Strategy, after each action batch |
| `positions_held` | `List[PositionSummary]` | Strategy, after each action batch |
| `performance_report` | `PerformanceReport` | Strategy, after each action batch |
| `processed_data` | `Dict` | Controller, in `update_processed_data()` |
| `market_data_provider` | `MarketDataProvider` | Shared with strategy |

### Candles Initialization

Controllers override `get_candles_config()` to return a `List[CandlesConfig]`. When `controller.start()` is called, `initialize_candles()` registers each config with `market_data_provider.initialize_candles_feed()` [hummingbot/strategy_v2/controllers/controller_base.py:238-243](). Candle data is then accessible via `market_data_provider.get_candles_df(connector, trading_pair, interval)`.

### ExecutorFilter

[hummingbot/strategy_v2/controllers/controller_base.py:32-56]()

`ExecutorFilter` is a dataclass for composable executor queries. Multiple criteria are ANDed; list-valued criteria are ORed within themselves.

| Field | Type | Description |
|-------|------|-------------|
| `executor_ids` | `List[str]` | Specific IDs |
| `connector_names` | `List[str]` | Filter by connector |
| `trading_pairs` | `List[str]` | Filter by pair |
| `executor_types` | `List[str]` | E.g., `["PositionExecutor"]` |
| `statuses` | `List[RunnableStatus]` | RUNNING, SHUTTING_DOWN, TERMINATED |
| `sides` | `List[TradeType]` | BUY or SELL |
| `is_active` / `is_trading` | `bool` | Active or actively trading |
| `close_types` | `List[CloseType]` | Filter by close reason |
| `min/max_pnl_pct` | `Decimal` | PnL range |
| `min/max_timestamp` | `float` | Creation time range |
| `min/max_close_timestamp` | `float` | Close time range |

Used with: `filter_executors()`, `get_active_executors()`, `get_completed_executors()`, `get_executors_by_type()`, `get_executors_by_side()`.

### Built-in Controller Specializations

| Config | Controller | Key Behavior |
|--------|------------|--------------|
| `MarketMakingControllerConfigBase` | `MarketMakingControllerBase` | Places buy/sell orders at multiple spread levels; refreshes stale unfilled orders after `executor_refresh_time` seconds; exits via triple-barrier [hummingbot/strategy_v2/controllers/market_making_controller_base.py:17-370]() |
| `DirectionalTradingControllerConfigBase` | `DirectionalTradingControllerBase` | Subclasses override `get_signal()` returning `1` (buy), `-1` (sell), or `0` (flat); executes `PositionExecutor` per signal [hummingbot/strategy_v2/controllers/directional_trading_controller_base.py:20-end]() |

Sources: [hummingbot/strategy_v2/controllers/market_making_controller_base.py:17-370](), [hummingbot/strategy_v2/controllers/directional_trading_controller_base.py:20-end]()

---

## Action Queue Pattern

The `actions_queue` decouples controllers from executor management.

**Action Flow**

```mermaid
graph LR
    CB["ControllerBase.control_task"] -->|"await actions_queue.put(actions)"| AQ["actions_queue"]
    AQ -->|"await queue.get()"| LAT["listen_to_executor_actions (asyncio.Task)"]
    LAT -->|"execute_actions(actions)"| EO["ExecutorOrchestrator"]
    LAT -->|"executors_update_event.set()"| CB
    OT["StrategyV2Base.on_tick"] -->|"store_actions_proposal -> execute_action"| EO
    EO -->|"create / stop / store"| EX["ExecutorBase subclasses"]
```

**Action Types**

[hummingbot/strategy_v2/models/executor_actions.py]()

| Class | Key Fields | Effect |
|-------|-----------|--------|
| `CreateExecutorAction` | `controller_id`, `executor_config` | Instantiates and starts a new executor via `_executor_mapping` [hummingbot/strategy_v2/executors/executor_orchestrator.py:186-210]() |
| `StopExecutorAction` | `controller_id`, `executor_id`, `keep_position=False` | Calls `executor.early_stop(keep_position)` [hummingbot/strategy_v2/executors/executor_orchestrator.py:212-221]() |
| `StoreExecutorAction` | `controller_id`, `executor_id` | Persists a done executor to DB via `MarketsRecorder`; removes from active list [hummingbot/strategy_v2/executors/executor_orchestrator.py:223-241]() |

When `StopExecutorAction(keep_position=True)` is issued, the executor closes with `CloseType.POSITION_HOLD` rather than placing a market close order. The filled orders are then aggregated into `ExecutorOrchestrator.positions_held` for that controller [hummingbot/strategy_v2/executors/executor_orchestrator.py:219-221]().

Sources: [hummingbot/strategy/strategy_v2_base.py:690-724](), [hummingbot/strategy_v2/controllers/controller_base.py:259-270]()

---

## Executor Orchestrator

[hummingbot/strategy_v2/executors/executor_orchestrator.py:131-653]()

`ExecutorOrchestrator` is the runtime manager for all executor instances across all controllers.

### Executor Type Mapping

`_executor_mapping` maps the `type` discriminator string from `ExecutorConfigBase` to the executor class:

[hummingbot/strategy_v2/executors/executor_orchestrator.py:136-145]()

| Type String | Class | File |
|-------------|-------|------|
| `position_executor` | `PositionExecutor` | `executors/position_executor/position_executor.py` |
| `dca_executor` | `DCAExecutor` | `executors/dca_executor/dca_executor.py` |
| `grid_executor` | `GridExecutor` | `executors/grid_executor/grid_executor.py` |
| `arbitrage_executor` | `ArbitrageExecutor` | `executors/arbitrage_executor/arbitrage_executor.py` |
| `twap_executor` | `TWAPExecutor` | `executors/twap_executor/twap_executor.py` |
| `xemm_executor` | `XEMMExecutor` | `executors/xemm_executor/xemm_executor.py` |
| `order_executor` | `OrderExecutor` | `executors/order_executor/order_executor.py` |
| `lp_executor` | `LPExecutor` | `executors/lp_executor/lp_executor.py` |

### Internal State

| Attribute | Type | Description |
|-----------|------|-------------|
| `active_executors` | `Dict[str, List[ExecutorBase]]` | Live executor objects keyed by `controller_id` |
| `positions_held` | `Dict[str, List[PositionHold]]` | Net positions from `POSITION_HOLD` close type |
| `cached_performance` | `Dict[str, PerformanceReport]` | Accumulated PnL from DB-persisted executors |

### Reporting

`get_all_reports()` [hummingbot/strategy_v2/executors/executor_orchestrator.py:567-592]() returns a unified dict consumed by `update_executors_info()` on the strategy:

```python
{
    controller_id: {
        "executors": List[ExecutorInfo],
        "positions": List[PositionSummary],
        "performance": PerformanceReport,
    }
}
```

`generate_performance_report()` builds the `PerformanceReport` by combining realized PnL from closed executors, unrealized PnL from active executors, and metrics from current `PositionHold` objects [hummingbot/strategy_v2/executors/executor_orchestrator.py:594-635]().

### Position Holding

`PositionHold` [hummingbot/strategy_v2/executors/executor_orchestrator.py:35-128]() tracks the net position across multiple executors for a connector/trading pair. It accumulates buy and sell amounts from executor orders and computes a breakeven price and unrealized PnL against the current mid price [hummingbot/strategy_v2/executors/executor_orchestrator.py:87-128](). This supports strategies that maintain a running directional position across many successive executors without flattening to zero.

---

## Executor Types

### ExecutorConfigBase

[hummingbot/strategy_v2/executors/data_types.py:14-37]()

All executor configs extend `ExecutorConfigBase`:

| Field | Type | Description |
|-------|------|-------------|
| `id` | `str` | Auto-generated Base58-encoded SHA256 hash if not provided |
| `type` | `Literal[...]` | Discriminator; determines which class `_executor_mapping` selects |
| `timestamp` | `float` | Creation time; defaults to `time.time()` |
| `controller_id` | `str` | Owning controller; defaults to `"main"` |

### PositionExecutor

[hummingbot/strategy_v2/executors/position_executor/position_executor.py:26-end]()

The most commonly used executor. Manages an open/close cycle governed by the **triple barrier** — a set of configurable exit conditions defined in `TripleBarrierConfig`.

| `TripleBarrierConfig` Field | Description |
|-----------------------------|-------------|
| `stop_loss` | Fraction of entry value; close at loss threshold |
| `take_profit` | Fraction of entry value; close at profit target |
| `time_limit` | Seconds after creation; close regardless of PnL |
| `trailing_stop` | `TrailingStop(activation_price, trailing_delta)` — activates a trailing stop once profit exceeds `activation_price` |
| `open_order_type` | `LIMIT` or `MARKET` for entry |
| `take_profit_order_type` | `LIMIT` or `MARKET` for take-profit exit |
| `stop_loss_order_type` | Must be `MARKET` [hummingbot/strategy_v2/executors/position_executor/position_executor.py:45-49]() |
| `time_limit_order_type` | Must be `MARKET` [hummingbot/strategy_v2/executors/position_executor/position_executor.py:45-49]() |

`activation_bounds` on `PositionExecutorConfig` optionally delays entry order placement until market price is within a percentage band of the configured entry price.

**Triple Barrier State Machine**

```mermaid
graph TD
    ENTRY["Entry Order Placed (open_order_type)"] --> RUNNING["Position RUNNING"]
    RUNNING -->|"net_pnl_pct <= -stop_loss"| SL["CloseType.STOP_LOSS"]
    RUNNING -->|"net_pnl_pct >= take_profit"| TP["CloseType.TAKE_PROFIT"]
    RUNNING -->|"timestamp + time_limit reached"| TL["CloseType.TIME_LIMIT"]
    RUNNING -->|"trailing stop triggered"| TS["CloseType.TRAILING_STOP"]
    RUNNING -->|"early_stop(keep_position=False)"| ES["CloseType.EARLY_STOP"]
    RUNNING -->|"early_stop(keep_position=True)"| PH["CloseType.POSITION_HOLD"]
    SL --> DONE["TERMINATED"]
    TP --> DONE
    TL --> DONE
    TS --> DONE
    ES --> DONE
    PH --> DONE
```

Sources: [hummingbot/strategy_v2/executors/position_executor/position_executor.py:294-470]()

### Other Executor Types

| Executor | Config Class | Primary Use |
|----------|-------------|-------------|
| `DCAExecutor` | `DCAExecutorConfig` | Enters a series of orders at specified prices and amounts; dollar-cost-averages into a position |
| `GridExecutor` | `GridExecutorConfig` | Places a grid of buy/sell limit orders between `start_price` and `end_price` [hummingbot/strategy_v2/executors/grid_executor/grid_executor.py:28-145]() |
| `ArbitrageExecutor` | `ArbitrageExecutorConfig` | Simultaneously executes a buy on `buying_market` and sell on `selling_market` when spread exceeds `min_profitability` [hummingbot/strategy_v2/executors/arbitrage_executor/arbitrage_executor.py:18-122]() |
| `TWAPExecutor` | `TWAPExecutorConfig` | Splits a `total_amount_quote` order into equal slices, executed at `order_interval` over `total_duration` |
| `XEMMExecutor` | `XEMMExecutorConfig` | Cross-exchange market making: places a maker limit order; hedges on a taker exchange when filled |
| `OrderExecutor` | `OrderExecutorConfig` | Single order lifecycle; supports `LimitChaserConfig` to continuously update the price toward best bid/ask [hummingbot/strategy_v2/executors/order_executor/order_executor.py:26-143]() |
| `LPExecutor` | `LPExecutorConfig` | Manages a single CLMM liquidity position via Gateway |

---

## Data Models

### ExecutorInfo

[hummingbot/strategy_v2/models/executors_info.py:21-58]()

A serializable read-only snapshot of executor state. Controllers access executor state exclusively through `ExecutorInfo` objects.

| Field | Type | Description |
|-------|------|-------------|
| `id` | `str` | Executor ID |
| `timestamp` | `float` | Creation time |
| `type` | `str` | Type string matching `_executor_mapping` key |
| `status` | `RunnableStatus` | RUNNING, SHUTTING_DOWN, or TERMINATED |
| `config` | `AnyExecutorConfig` | Discriminated union on `type` field |
| `net_pnl_pct` | `Decimal` | Net PnL as a fraction of entry value |
| `net_pnl_quote` | `Decimal` | Net PnL in quote asset |
| `cum_fees_quote` | `Decimal` | Cumulative fees paid |
| `filled_amount_quote` | `Decimal` | Total filled volume in quote |
| `is_active` | `bool` | `True` if RUNNING or SHUTTING_DOWN |
| `is_trading` | `bool` | `True` if position is open with fill |
| `close_type` | `Optional[CloseType]` | Reason for closure |

### PerformanceReport

[hummingbot/strategy_v2/models/executors_info.py:61-71]()

Aggregated performance per controller, assembled by `ExecutorOrchestrator.generate_performance_report()`.

| Field | Description |
|-------|-------------|
| `realized_pnl_quote` | PnL from closed executors |
| `unrealized_pnl_quote` | PnL from active/open executors |
| `global_pnl_quote` | `realized + unrealized` |
| `global_pnl_pct` | `global_pnl_quote / volume_traded * 100` |
| `volume_traded` | Total filled volume in quote |
| `close_type_counts` | `Dict[CloseType, int]` breakdown of close reasons |

### CloseType and RunnableStatus

**`CloseType`** (from `hummingbot/strategy_v2/models/executors.py`):

| Value | Trigger |
|-------|---------|
| `STOP_LOSS` | Stop loss threshold crossed |
| `TAKE_PROFIT` | Take profit threshold reached |
| `TIME_LIMIT` | Time limit elapsed |
| `TRAILING_STOP` | Trailing stop triggered |
| `EARLY_STOP` | `early_stop(keep_position=False)` |
| `POSITION_HOLD` | `early_stop(keep_position=True)` — no close order placed |
| `FAILED` | Order placement failed after `max_retries` |
| `EXPIRED` | Executor started after its configured `time_limit` had already passed |

**`RunnableStatus`** (from `hummingbot/strategy_v2/models/base.py`):

| Value | Meaning |
|-------|---------|
| `RUNNING` | Active |
| `SHUTTING_DOWN` | Shutdown initiated; waiting for orders to settle |
| `TERMINATED` | Fully stopped |

---

## Full Strategy Lifecycle

**Startup → Tick → Shutdown**

```mermaid
sequenceDiagram
    participant App as "HummingbotApplication"
    participant SV2B as "StrategyV2Base"
    participant CB as "ControllerBase"
    participant EO as "ExecutorOrchestrator"
    participant Clock

    App->>SV2B: "init_markets(config) [class method]"
    App->>SV2B: "__init__(connectors, config)"
    SV2B->>SV2B: "initialize_controllers()"
    SV2B->>SV2B: "asyncio.create_task(listen_to_executor_actions)"
    App->>SV2B: "start(clock, timestamp)"
    SV2B->>SV2B: "apply_initial_setting() [leverage, position mode]"
    SV2B->>CB: "controller.start() for each"
    CB->>CB: "safe_ensure_future(control_loop())"

    loop "Every tick (default 1s)"
        Clock->>SV2B: "tick(timestamp)"
        SV2B->>EO: "get_all_reports()"
        EO-->>SV2B: "controller_reports"
        SV2B->>SV2B: "update_controllers_configs() [every 10s]"
        SV2B->>EO: "execute_action(StoreExecutorAction) [if buffer full]"
    end

    loop "Controller async loop (independent rate)"
        CB->>CB: "update_processed_data()"
        CB->>CB: "determine_executor_actions()"
        CB->>SV2B: "actions_queue.put(actions)"
        SV2B->>EO: "execute_actions(actions)"
        SV2B-->>CB: "executors_update_event.set()"
    end

    App->>SV2B: "on_stop()"
    SV2B->>CB: "controller.stop() for each"
    SV2B->>EO: "stop(max_executors_close_attempts)"
    SV2B->>EO: "store_all_executors()"
    SV2B->>EO: "store_all_positions()"
```

### Startup Detail

[hummingbot/strategy/strategy_v2_base.py:213-289]()

1. `init_markets(config)` — merges markets from all controller configs via their `update_markets()` hooks [hummingbot/strategy/strategy_v2_base.py:213-230]().
2. `__init__()` — creates infrastructure; calls `initialize_controllers()` which loads each controller config and instantiates the controller [hummingbot/strategy/strategy_v2_base.py:256-289]().
3. `start()` — calls `apply_initial_setting()`, then calls `controller.start()` for each controller [hummingbot/strategy/strategy_v2_base.py:365-373]().

### Shutdown Detail

[hummingbot/strategy/strategy_v2_base.py:324-341]()

1. `_is_stop_triggered = True` — immediately prevents new executor creation on the next tick.
2. `controller.stop()` for each controller — stops the control loop.
3. `listen_to_executor_actions_task.cancel()` — stops queue consumer.
4. `executor_orchestrator.stop(max_executors_close_attempts)` — calls `early_stop()` on all active executors.
5. `executor_orchestrator.store_all_positions()` — persists `PositionHold` objects to the DB [hummingbot/strategy_v2/executors/executor_orchestrator.py:284-290]().
6. `executor_orchestrator.store_all_executors()` — persists remaining active executors to the DB [hummingbot/strategy_v2/executors/executor_orchestrator.py:276-282]().

---

## Example: V2WithControllers Script

[scripts/v2_with_controllers.py:1-172]()

`V2WithControllers` is the standard reference script for running multiple controllers. It adds cross-cutting concerns on top of the base orchestration:

| Feature | Method | Description |
|---------|--------|-------------|
| Global drawdown guard | `check_max_global_drawdown()` | Stops strategy when total PnL drops by `max_global_drawdown_quote` from peak [scripts/v2_with_controllers.py:76-86]() |
| Per-controller drawdown | `check_max_controller_drawdown()` | Stops individual controller when its PnL drops `max_controller_drawdown_quote` from peak [scripts/v2_with_controllers.py:54-74]() |
| Manual kill switch | `check_manual_kill_switch()` | Reads `controller.config.manual_kill_switch`; stops or restarts controller [scripts/v2_with_controllers.py:104-118]() |
| MQTT reporting | `send_performance_report()` | Publishes per-controller performance dicts via `_pub` [scripts/v2_with_controllers.py:98-102]() |

`apply_initial_setting()` reads `connector_name`, `position_mode`, and `leverage` from each controller config and configures the connectors before trading begins [hummingbot/strategy/strategy_v2_base.py:375-392]().

Sources: [hummingbot/strategy/strategy_v2_base.py](), [hummingbot/strategy_v2/executors/executor_orchestrator.py](), [hummingbot/strategy_v2/controllers/controller_base.py](), [hummingbot/strategy_v2/executors/position_executor/position_executor.py](), [scripts/v2_with_controllers.py]()

---

# Page: Remote Interface (MQTT)

# Remote Interface (MQTT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/client/command/lphistory_command.py](hummingbot/client/command/lphistory_command.py)
- [hummingbot/client/command/mqtt_command.py](hummingbot/client/command/mqtt_command.py)
- [hummingbot/core/connector_manager.py](hummingbot/core/connector_manager.py)
- [hummingbot/core/trading_core.py](hummingbot/core/trading_core.py)
- [hummingbot/remote_iface/messages.py](hummingbot/remote_iface/messages.py)
- [hummingbot/remote_iface/mqtt.py](hummingbot/remote_iface/mqtt.py)
- [test/hummingbot/client/command/test_mqtt_command.py](test/hummingbot/client/command/test_mqtt_command.py)
- [test/hummingbot/core/test_connector_manager.py](test/hummingbot/core/test_connector_manager.py)
- [test/hummingbot/core/test_trading_core.py](test/hummingbot/core/test_trading_core.py)
- [test/hummingbot/remote_iface/test_mqtt.py](test/hummingbot/remote_iface/test_mqtt.py)
- [test/mock/mock_mqtt_server.py](test/mock/mock_mqtt_server.py)

</details>



This page documents the MQTT-based remote control bridge: how external systems can command, monitor, and integrate with a running Hummingbot instance over MQTT. This covers the bridge's internal architecture, topic layout, message types, RPC command handling, event forwarding, and the integration with the core application.

For information about the CLI commands that start and stop the MQTT bridge, see [User Interface](#6). For the application object that owns the bridge, see [Application Framework](#2.1). For the event types that are forwarded, see [Event System](#2.2).

---

## Overview

The MQTT remote interface allows external processes — dashboards, orchestration scripts, other bots — to interact with a running Hummingbot instance without access to its terminal. It is built using the `aiomqtt` library for asynchronous communication and `ujson` for high-performance serialization [hummingbot/remote_iface/mqtt.py:14-15]().

The main entry point is `MQTTGateway` [hummingbot/remote_iface/mqtt.py:650](). When started via `start()`, it initializes several subsystems:

| Subsystem | Class | Role |
|---|---|---|
| Command handlers | `MQTTCommands` | RPC endpoints for start, stop, config, etc. [hummingbot/remote_iface/mqtt.py:104]() |
| Market event forwarder | `MQTTMarketEventForwarder` | Publishes connector events to MQTT [hummingbot/remote_iface/mqtt.py:381]() |
| Notifier | `MQTTNotifier` | Publishes user-facing notifications [hummingbot/remote_iface/mqtt.py:534]() |
| Status updates | `MQTTStatusUpdates` | Publishes online/offline and status messages [hummingbot/remote_iface/mqtt.py:566]() |
| Log handler | `MQTTLogHandler` | Publishes Python log records to MQTT [hummingbot/remote_iface/mqtt.py:906]() |
| External events | `MQTTExternalEvents` | Receives inbound events from external systems [hummingbot/remote_iface/mqtt.py:945]() |

Sources: [hummingbot/remote_iface/mqtt.py:104-945]()

---

## Topic Layout

All topics share a common prefix defined by `TopicSpecs.PREFIX`: `{namespace}/{instance_id}` [hummingbot/remote_iface/mqtt.py:93]().

The default namespace is `hbot`, and `instance_id` comes from `ClientConfigMap.instance_id`. A bot with `instance_id = "bot1"` uses the prefix `hbot/bot1`.

**Topic map** (`TopicSpecs` and `CommandTopicSpecs`):

| Purpose | Suffix | Direction | Pattern |
|---|---|---|---|
| Start command | `/start` | Inbound RPC | Request/Response |
| Stop command | `/stop` | Inbound RPC | Request/Response |
| Config command | `/config` | Inbound RPC | Request/Response |
| Import command | `/import` | Inbound RPC | Request/Response |
| Status command | `/status` | Inbound RPC | Request/Response |
| History command | `/history` | Inbound RPC | Request/Response |
| Balance limit | `/balance/limit` | Inbound RPC | Request/Response |
| Balance paper | `/balance/paper` | Inbound RPC | Request/Response |
| Log records | `/log` | Outbound | Publish |
| Market events | `/events` | Outbound | Publish |
| Notifications | `/notify` | Outbound | Publish |
| Status updates | `/status_updates` | Outbound | Publish |
| Heartbeats | `/hb` | Outbound | Publish |
| External events | `/external/event/#` | Inbound | Wildcard Subscribe |

Sources: [hummingbot/remote_iface/mqtt.py:81-102]()

---

## Architecture Diagram

**Component relationships and topic routing in the MQTT bridge**

```mermaid
graph TD
    subgraph "External Systems"
        EXT["External Client"]
    end

    subgraph "MQTT Broker"
        BROKER["MQTT Broker"]
    end

    subgraph "MQTTGateway (Core Bridge)"
        GW["MQTTGateway\n.start() / .stop()"]
        CMD["MQTTCommands\n(RPC handlers)"]
        MEF["MQTTMarketEventForwarder\n(event pub)"]
        NOT["MQTTNotifier\n(notify pub)"]
        SU["MQTTStatusUpdates\n(status_updates pub)"]
        LH["MQTTLogHandler\n(log pub)"]
        EE["MQTTExternalEvents\n(psubscriber)"]
    end

    subgraph "HummingbotApplication"
        HBA["HummingbotApplication"]
        TRC["TradingCore"]
        MARKETS["ConnectorBase instances\n(markets)"]
    end

    EXT -- "RPC Request" --> BROKER
    BROKER -- "topic dispatch" --> CMD
    CMD -- "calls" --> HBA

    MEF -- "pub: /events" --> BROKER
    NOT -- "pub: /notify" --> BROKER
    SU -- "pub: /status_updates" --> BROKER
    LH -- "pub: /log" --> BROKER
    GW -- "pub: /hb (heartbeat)" --> BROKER

    BROKER -- "sub: /external/event/#" --> EE
    EE -- "callbacks" --> HBA

    HBA -- "owns" --> GW
    HBA -- "has" --> TRC
    TRC -- "manages" --> MARKETS
    
    GW -- "initializes" --> CMD
    GW -- "initializes" --> MEF
    GW -- "initializes" --> NOT
    GW -- "initializes" --> SU
    GW -- "initializes" --> LH
    GW -- "initializes" --> EE

    MARKETS -- "add_listener" --> MEF
```

Sources: [hummingbot/remote_iface/mqtt.py:650-848](), [hummingbot/core/trading_core.py:49-127]()

---

## Message Types

All message classes live in [hummingbot/remote_iface/messages.py](). They extend either `PubSubMessage` (fire-and-forget) or `RPCMessage` (request/response). These classes use Pydantic `BaseModel` to ensure schema validation [hummingbot/remote_iface/messages.py:11-33]().

### RPC Commands
Commands are handled by `MQTTCommands` which maps MQTT topics to `HummingbotApplication` methods:

*   **Start**: Triggers `hb_app.start()` with optional script and config [hummingbot/remote_iface/mqtt.py:150-183]().
*   **Stop**: Triggers `hb_app.stop()` [hummingbot/remote_iface/mqtt.py:185-207]().
*   **Config**: Allows getting or setting configuration variables via `ClientConfigAdapter` [hummingbot/remote_iface/mqtt.py:209-247]().
*   **Status**: Returns the current bot status string [hummingbot/remote_iface/mqtt.py:265-288]().
*   **History**: Retrieves trade history [hummingbot/remote_iface/mqtt.py:290-318]().

### Event Forwarding
`MQTTMarketEventForwarder` registers listeners for all major `MarketEvent` types (BuyOrderCreated, SellOrderCreated, OrderFilled, etc.) [hummingbot/remote_iface/mqtt.py:408-433](). When an event fires on a connector, it is serialized and published to the `{prefix}/events` topic [hummingbot/remote_iface/mqtt.py:461-477]().

### External Events
The `ExternalEventFactory` provides a mechanism for strategy developers to handle inbound MQTT messages as if they were internal Hummingbot events [hummingbot/remote_iface/mqtt.py:976](). External systems publish to `hbot/{id}/external/event/{event_type}`, and the factory dispatches these to any registered listeners in the bot [hummingbot/remote_iface/mqtt.py:1003-1008]().

---

## Data Flow: Remote Start Command

**Sequence diagram of an external RPC call to start the bot**

```mermaid
sequenceDiagram
    participant C as External Client
    participant B as MQTT Broker
    participant G as MQTTGateway
    participant CMD as MQTTCommands
    participant APP as HummingbotApplication

    C->>B: Publish to hbot/bot1/start (RPC Request)
    B->>G: Deliver message
    G->>CMD: _on_cmd_start(msg)
    CMD->>APP: start(script, conf, log_level)
    APP-->>CMD: (Success/Failure)
    CMD->>G: RPC Response
    G->>B: Publish response to reply topic
    B->>C: Deliver RPC Response
```

Sources: [hummingbot/remote_iface/mqtt.py:150-183](), [hummingbot/remote_iface/mqtt.py:793-815]()

---

## Implementation Details

### Serialization
Hummingbot uses a custom `mqtt_serialize` function [hummingbot/remote_iface/mqtt.py:76]() that ensures all data types (including `Decimal` and `datetime`) are converted to JSON-primitive values via `_make_primitive` [hummingbot/remote_iface/mqtt.py:53](). This maintains compatibility with external systems that may not support Python-specific types.

### Connection Management
`MQTTGateway` manages the `aiomqtt.Client` lifecycle [hummingbot/remote_iface/mqtt.py:721](). It includes an automatic reconnection loop with a configurable interval (defaulting to 10 seconds) [hummingbot/remote_iface/mqtt.py:666]().

### Log Patching
To capture logs and send them over MQTT, the bridge patches the `HummingbotLogger` by adding an `MQTTLogHandler` [hummingbot/remote_iface/mqtt.py:843](). This ensures that every log entry generated by the bot is also available as an MQTT message on the `/log` topic [hummingbot/remote_iface/mqtt.py:929-943]().

Sources: [hummingbot/remote_iface/mqtt.py:53-78](), [hummingbot/remote_iface/mqtt.py:721-760](), [hummingbot/remote_iface/mqtt.py:843-855]()

---

# Page: Trading Strategies

# Trading Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/connector/gateway/common_types.py](hummingbot/connector/gateway/common_types.py)
- [hummingbot/core/utils/fixed_rate_source.py](hummingbot/core/utils/fixed_rate_source.py)
- [hummingbot/strategy/__utils__/trailing_indicators/instant_volatility.py](hummingbot/strategy/__utils__/trailing_indicators/instant_volatility.py)
- [hummingbot/strategy/__utils__/trailing_indicators/trading_intensity.pxd](hummingbot/strategy/__utils__/trailing_indicators/trading_intensity.pxd)
- [hummingbot/strategy/__utils__/trailing_indicators/trading_intensity.pyx](hummingbot/strategy/__utils__/trailing_indicators/trading_intensity.pyx)
- [hummingbot/strategy/amm_arb/amm_arb.py](hummingbot/strategy/amm_arb/amm_arb.py)
- [hummingbot/strategy/amm_arb/amm_arb_config_map.py](hummingbot/strategy/amm_arb/amm_arb_config_map.py)
- [hummingbot/strategy/amm_arb/data_types.py](hummingbot/strategy/amm_arb/data_types.py)
- [hummingbot/strategy/amm_arb/start.py](hummingbot/strategy/amm_arb/start.py)
- [hummingbot/strategy/amm_arb/utils.py](hummingbot/strategy/amm_arb/utils.py)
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
- [hummingbot/templates/conf_amm_arb_strategy_TEMPLATE.yml](hummingbot/templates/conf_amm_arb_strategy_TEMPLATE.yml)
- [hummingbot/templates/conf_pure_market_making_strategy_TEMPLATE.yml](hummingbot/templates/conf_pure_market_making_strategy_TEMPLATE.yml)
- [test/hummingbot/client/config/test_config_validators.py](test/hummingbot/client/config/test_config_validators.py)
- [test/hummingbot/core/utils/test_fixed_rate_source.py](test/hummingbot/core/utils/test_fixed_rate_source.py)
- [test/hummingbot/strategy/amm_arb/test_data_types.py](test/hummingbot/strategy/amm_arb/test_data_types.py)
- [test/hummingbot/strategy/avellaneda_market_making/test_avellaneda_market_making.py](test/hummingbot/strategy/avellaneda_market_making/test_avellaneda_market_making.py)
- [test/hummingbot/strategy/pure_market_making/test_moving_price_band.py](test/hummingbot/strategy/pure_market_making/test_moving_price_band.py)
- [test/hummingbot/strategy/test_conditional_execution_state.py](test/hummingbot/strategy/test_conditional_execution_state.py)
- [test/hummingbot/strategy/test_hanging_orders_tracker.py](test/hummingbot/strategy/test_hanging_orders_tracker.py)
- [test/hummingbot/strategy/utils/trailing_indicators/test_trading_intensity.py](test/hummingbot/strategy/utils/trailing_indicators/test_trading_intensity.py)

</details>



This page introduces the built-in trading strategies included in Hummingbot, covering their categories, shared infrastructure, and high-level behavioral descriptions. It is scoped to the strategy layer — the code that decides *what* to trade and *when*.

For the V1 strategy execution framework (`StrategyBase`, `OrderTracker`, tick model), see [Strategy Framework](#2.4).
For the V2 controller-executor framework, see [Strategy V2 Framework](#2.5).
For the Gateway-based DeFi connectors used by AMM strategies, see [Gateway System](#5).
For individual strategy deep-dives, see the sibling pages: [Pure Market Making](#3.1), [Cross Exchange Market Making](#3.2), [Perpetual Market Making](#3.3), [Avellaneda Market Making](#3.4), [AMM Arbitrage](#3.5), [V2 Controllers and Scripts](#3.6), and [Additional Strategies](#3.7).

---

## Strategy Categories

Hummingbot ships with strategies that fall into three broad categories:

| Category | Strategies | Primary Connectors |
|---|---|---|
| Single-venue market making | Pure Market Making, Avellaneda Market Making, Perpetual Market Making | Spot or derivative exchange |
| Cross-venue market making | Cross Exchange Market Making | Two spot exchanges (maker + taker) |
| Arbitrage | AMM Arbitrage | CEX + AMM/DEX via Gateway |

All strategies in the repository live under `hummingbot/strategy/`. Each strategy subdirectory follows a consistent layout:

```
hummingbot/strategy/<name>/
├── __init__.py
├── <name>.pyx          # Cython strategy implementation
├── <name>.pxd          # Cython declarations
├── <name>_config_map.py  or  <name>_config_map_pydantic.py
├── start.py            # wires config values to strategy.init_params()
└── data_types.py       # proposal/state data structures
```

Sources: [hummingbot/strategy/pure_market_making/pure_market_making.pyx:1-30](), [hummingbot/strategy/amm_arb/amm_arb.py:1-30](), [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:1-50]()

---

## Strategy Class Hierarchy

**Strategy class relationships:**

```mermaid
classDiagram
    class StrategyBase["StrategyBase (strategy_base.pyx)"] {
        <<Cython>>
        +c_tick(timestamp)
        +c_start(clock, timestamp)
        +c_stop(clock)
        +buy_with_specific_market()
        +sell_with_specific_market()
    }
    class StrategyPyBase["StrategyPyBase (strategy_py_base.py)"] {
        <<Python>>
        +tick(timestamp)
        +start(clock, timestamp)
    }
    class PureMarketMakingStrategy["PureMarketMakingStrategy (pure_market_making.pyx)"] {
        +init_params(market_info, bid_spread, ask_spread, ...)
        +c_tick(timestamp)
        +c_create_base_proposal()
        +c_apply_order_price_modifiers()
        +c_apply_order_size_modifiers()
    }
    class AvellanedaMarketMakingStrategy["AvellanedaMarketMakingStrategy (avellaneda_market_making.pyx)"] {
        +init_params(config_map, market_info, ...)
        +c_tick(timestamp)
        +c_calculate_reservation_price_and_optimal_spread()
    }
    class AmmArbStrategy["AmmArbStrategy (amm_arb.py)"] {
        +init_params(market_info_1, market_info_2, ...)
        +tick(timestamp)
    }

    StrategyBase <|-- StrategyPyBase
    StrategyBase <|-- PureMarketMakingStrategy
    StrategyBase <|-- AvellanedaMarketMakingStrategy
    StrategyPyBase <|-- AmmArbStrategy
```

Sources: [hummingbot/strategy/pure_market_making/pure_market_making.pyx:38-38](), [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:60-60](), [hummingbot/strategy/amm_arb/amm_arb.py:36-36]()

---

## Shared Infrastructure

Several components are reused across multiple strategies.

### MarketTradingPairTuple

`MarketTradingPairTuple` ([hummingbot/strategy/market_trading_pair_tuple.py]()) is a named 4-tuple `(market, trading_pair, base_asset, quote_asset)`. Every strategy holds one or more of these to identify what it is trading and on which connector.

### Proposal / PriceSize

`Proposal` and `PriceSize` ([hummingbot/strategy/data_types.py:34-50]()) are the intermediate data structures passed through the strategy's order-generation pipeline each tick:

- `PriceSize(price, size)` — a single order candidate [hummingbot/strategy/data_types.py:11-13]()
- `Proposal(buys: List[PriceSize], sells: List[PriceSize])` — the full set of orders to place [hummingbot/strategy/data_types.py:34-36]()

### HangingOrdersTracker

`HangingOrdersTracker` ([hummingbot/strategy/hanging_orders_tracker.py:44-44]()) is a helper class used by market making strategies to retain orders on one side of the book after the opposite side is filled. It:

- Listens to `MarketEvent.OrderCancelled`, `BuyOrderCompleted`, `SellOrderCompleted` events [hummingbot/strategy/hanging_orders_tracker.py:73-76]()
- Maintains `strategy_current_hanging_orders: Set[HangingOrder]` and `original_orders: Set[LimitOrder]` [hummingbot/strategy/hanging_orders_tracker.py:64-65]()
- Cancels hanging orders that drift more than `hanging_orders_cancel_pct` from the current mid price [hummingbot/strategy/hanging_orders_tracker.py:160-170]()

Sources: [hummingbot/strategy/hanging_orders_tracker.py:44-170](), [hummingbot/strategy/pure_market_making/pure_market_making.pyx:115-115](), [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:89-90]()

---

## Pure Market Making

**Class:** `PureMarketMakingStrategy`
**File:** `hummingbot/strategy/pure_market_making/pure_market_making.pyx`

This strategy maintains bid/ask orders around a reference price on a single exchange. It supports advanced features like inventory skew, hanging orders, and moving price bands.

**Key configuration parameters:**

| Parameter | Type | Description |
|---|---|---|
| `bid_spread` | Decimal | % below reference price for buy orders [hummingbot/strategy/pure_market_making/pure_market_making.pyx:98-98]() |
| `ask_spread` | Decimal | % above reference price for sell orders [hummingbot/strategy/pure_market_making/pure_market_making.pyx:99-99]() |
| `order_amount` | Decimal | Base asset amount per order [hummingbot/strategy/pure_market_making/pure_market_making.pyx:101-101]() |
| `inventory_skew_enabled` | bool | Skews order sizes to rebalance inventory [hummingbot/strategy/pure_market_making/pure_market_making.pyx:111-111]() |

For details, see [Pure Market Making](#3.1).

---

## Cross Exchange Market Making

**Class:** `CrossExchangeMarketMakingStrategy`
**File:** `hummingbot/strategy/cross_exchange_market_making/cross_exchange_market_making.pyx`

This strategy places limit orders (maker) on one exchange and hedges fills by placing taker orders on a second exchange. For details, see [Cross Exchange Market Making](#3.2).

---

## Avellaneda Market Making

**Class:** `AvellanedaMarketMakingStrategy`
**File:** `hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx`

An implementation of the Avellaneda-Stoikov model. It uses `InstantVolatilityIndicator` and `TradingIntensityIndicator` to calculate a reservation price and optimal spread based on market volatility and order arrival rates.

**Indicator and Calculation Bridge:**

```mermaid
flowchart TD
    Trade["TradeEvent (OrderBook)"] --> TI["TradingIntensityIndicator (trading_intensity.pyx)"]
    Mid["MidPrice (OrderBook)"] --> IV["InstantVolatilityIndicator (instant_volatility.py)"]
    TI -- "alpha, kappa" --> AMM["AvellanedaMarketMakingStrategy.c_tick()"]
    IV -- "volatility" --> AMM
    AMM --> RP["_reservation_price"]
    AMM --> OS["_optimal_spread"]
    RP & OS --> Proposal["Proposal(buys, sells)"]
```

Sources: [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:108-120](), [hummingbot/strategy/__utils__/trailing_indicators/trading_intensity.pyx:28-166]()

For details, see [Avellaneda Market Making](#3.4).

---

## AMM Arbitrage

**Class:** `AmmArbStrategy`
**File:** `hummingbot/strategy/amm_arb/amm_arb.py`

This strategy detects price discrepancies between two connectors and simultaneously submits taker orders when profit exceeds `min_profitability`.

**Data Model Mapping:**

```mermaid
classDiagram
    class ArbProposal["ArbProposal (amm_arb/data_types.py)"] {
        +first_side: ArbProposalSide
        +second_side: ArbProposalSide
        +profit_pct(rate_source, account_for_fee) Decimal
    }
    class ArbProposalSide["ArbProposalSide (amm_arb/data_types.py)"] {
        +market_info: MarketTradingPairTuple
        +is_buy: bool
        +quote_price: Decimal
        +order_price: Decimal
        +amount: Decimal
    }
    class AmmArbStrategy["AmmArbStrategy (amm_arb/amm_arb.py)"] {
        +_market_info_1: MarketTradingPairTuple
        +_market_info_2: MarketTradingPairTuple
        +init_params(market_info_1, market_info_2, ...)
    }
    AmmArbStrategy --> ArbProposal : "generates"
    ArbProposal *-- ArbProposalSide : "contains"
```

Sources: [hummingbot/strategy/amm_arb/data_types.py:21-170](), [hummingbot/strategy/amm_arb/amm_arb.py:36-118]()

For details, see [AMM Arbitrage](#3.5).

---

## Strategy Launch Flow

Each strategy's `start.py` is an async function that reads configuration and initializes the strategy instance.

```mermaid
sequenceDiagram
    participant App as "HummingbotApplication"
    participant Start as "pure_market_making/start.py"
    participant Strategy as "PureMarketMakingStrategy"
    participant Connector as "ExchangeBase"

    App->>Start: "start(self)"
    Start->>App: "initialize_markets(market_names)"
    App->>Connector: "connect and subscribe"
    Start->>Strategy: "PureMarketMakingStrategy()"
    Start->>Strategy: "init_params(market_info, ...)"
    Start->>App: "self.strategy = strategy"
    App->>Strategy: "clock.add_iterator(strategy)"
    loop "every tick"
        App->>Strategy: "c_tick(timestamp)"
    end
```

Sources: [hummingbot/strategy/pure_market_making/start.py:14-144](), [hummingbot/strategy/amm_arb/start.py:11-64]()

---

## Config File Templates

Strategies use YAML templates to populate configuration maps on startup.

| Strategy | Template file |
|---|---|
| Pure Market Making | `conf_pure_market_making_strategy_TEMPLATE.yml` |
| AMM Arbitrage | `conf_amm_arb_strategy_TEMPLATE.yml` |

Sources: [hummingbot/templates/conf_pure_market_making_strategy_TEMPLATE.yml:1-148](), [hummingbot/templates/conf_amm_arb_strategy_TEMPLATE.yml:1-59]()

---

# Page: Pure Market Making

# Pure Market Making

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/strategy/pure_market_making/moving_price_band.py](hummingbot/strategy/pure_market_making/moving_price_band.py)
- [hummingbot/strategy/pure_market_making/pure_market_making.pxd](hummingbot/strategy/pure_market_making/pure_market_making.pxd)
- [hummingbot/strategy/pure_market_making/pure_market_making.pyx](hummingbot/strategy/pure_market_making/pure_market_making.pyx)
- [hummingbot/strategy/pure_market_making/pure_market_making_config_map.py](hummingbot/strategy/pure_market_making/pure_market_making_config_map.py)
- [hummingbot/strategy/pure_market_making/start.py](hummingbot/strategy/pure_market_making/start.py)
- [hummingbot/templates/conf_pure_market_making_strategy_TEMPLATE.yml](hummingbot/templates/conf_pure_market_making_strategy_TEMPLATE.yml)
- [test/hummingbot/strategy/pure_market_making/test_moving_price_band.py](test/hummingbot/strategy/pure_market_making/test_moving_price_band.py)
- [test/hummingbot/strategy/pure_market_making/test_pmm.py](test/hummingbot/strategy/pure_market_making/test_pmm.py)
- [test/hummingbot/strategy/pure_market_making/test_pmm_ping_pong.py](test/hummingbot/strategy/pure_market_making/test_pmm_ping_pong.py)
- [test/hummingbot/strategy/pure_market_making/test_pmm_refresh_tolerance.py](test/hummingbot/strategy/pure_market_making/test_pmm_refresh_tolerance.py)
- [test/hummingbot/strategy/pure_market_making/test_pmm_take_if_cross.py](test/hummingbot/strategy/pure_market_making/test_pmm_take_if_cross.py)
- [test/hummingbot/strategy/test_strategy_py_base.py](test/hummingbot/strategy/test_strategy_py_base.py)

</details>



## Purpose and Overview

The Pure Market Making (PMM) strategy is a **Strategy V1** implementation that provides liquidity to exchanges by continuously placing bid and ask orders around a reference price. This strategy maintains a spread between buy and sell orders to capture the bid-ask spread while managing inventory risk through various advanced features.

Pure Market Making operates as a single-market strategy on one exchange at a time, distinguishing it from cross-exchange strategies. For cross-exchange market making, see [3.2 Cross Exchange Market Making](). For the modern Strategy V2 framework, see [2.5 Strategy V2 Framework]().

The strategy is implemented in the `PureMarketMakingStrategy` class and supports both centralized and decentralized exchanges through Hummingbot's unified connector architecture.

## Architecture

### Core Class Structure

The Pure Market Making strategy is implemented as a Cython class (`PureMarketMakingStrategy`) that inherits from `StrategyBase` [hummingbot/strategy/pure_market_making/pure_market_making.pyx:38](). The implementation uses Cython for performance optimization in the core trading loop.

**Class Hierarchy and Key Components**

```mermaid
graph TB
    subgraph "Strategy Framework"
        StrategyBase["StrategyBase<br/>(hummingbot.strategy.strategy_base)"]
        PMM["PureMarketMakingStrategy<br/>(cdef class)"]
    end
    
    subgraph "Order Management"
        OrderTracker["_sb_order_tracker<br/>PureMarketMakingOrderTracker"]
        HangingTracker["_hanging_orders_tracker<br/>HangingOrdersTracker"]
        LimitOrder["LimitOrder<br/>(active_orders property)"]
    end
    
    subgraph "Price Delegates"
        AssetPriceDelegate["_asset_price_delegate<br/>AssetPriceDelegate"]
        OrderBookDelegate["OrderBookAssetPriceDelegate<br/>(external_market)"]
        APIDelegate["APIAssetPriceDelegate<br/>(custom_api)"]
        InventoryDelegate["_inventory_cost_price_delegate<br/>InventoryCostPriceDelegate"]
    end
    
    subgraph "Data Structures"
        Proposal["Proposal<br/>(buys: List[PriceSize], sells: List[PriceSize])"]
        PriceSize["PriceSize<br/>(price: Decimal, size: Decimal)"]
        MovingBand["_moving_price_band<br/>MovingPriceBand"]
        CreatedPair["CreatedPairOfOrders<br/>(hanging orders tracking)"]
    end
    
    subgraph "Market Connectivity"
        MarketInfo["_market_info<br/>MarketTradingPairTuple"]
        ExchangeBase["ExchangeBase<br/>(market.c_quantize_order_price)"]
    end
    
    StrategyBase --> PMM
    PMM --> OrderTracker
    PMM --> HangingTracker
    PMM --> AssetPriceDelegate
    PMM --> OrderBookDelegate
    PMM --> APIDelegate
    PMM --> InventoryDelegate
    PMM --> Proposal
    PMM --> MovingBand
    PMM --> MarketInfo
    MarketInfo --> ExchangeBase
    Proposal --> PriceSize
    HangingTracker --> CreatedPair
    OrderTracker --> LimitOrder
```

**Key Member Variables**

The strategy maintains state through these core member variables (declared in `.pxd` file):

| Variable | Type | Purpose |
|----------|------|---------|
| `_market_info` | MarketTradingPairTuple | Trading pair and market connection |
| `_sb_order_tracker` | PureMarketMakingOrderTracker | Tracks all active orders |
| `_bid_spread`, `_ask_spread` | Decimal | Base spreads from mid price |
| `_order_levels` | int | Number of order levels per side |
| `_inventory_skew_enabled` | bool | Inventory skew feature flag |
| `_hanging_orders_tracker` | HangingOrdersTracker | Manages hanging orders |
| `_asset_price_delegate` | AssetPriceDelegate | External price source |
| `_limit_order_type` | OrderType | POST_ONLY or LIMIT |
| `_last_own_trade_price` | Decimal | Last trade price (for price_type) |

**Sources**: [hummingbot/strategy/pure_market_making/pure_market_making.pyx:38-147](), [hummingbot/strategy/pure_market_making/pure_market_making.pxd:8-61]()

### Strategy Lifecycle and Tick Processing

The strategy operates on a tick-based model where `c_tick()` is called every second [hummingbot/strategy/pure_market_making/pure_market_making.pyx:715](). Each tick follows a precise pipeline for order management.

**Tick Processing Pipeline**

```mermaid
graph TD
    Tick["c_tick(timestamp)<br/>Line 715"] --> StatusCheck["_status_report_interval check<br/>Line 719-722"]
    StatusCheck --> ReadyCheck["_all_markets_ready<br/>Line 725-733"]
    ReadyCheck -->|"Not Ready"| WaitMarkets["Log warning<br/>return<br/>Line 732"]
    ReadyCheck -->|"Ready"| NetworkCheck["NetworkStatus.CONNECTED<br/>Line 736-738"]
    
    NetworkCheck --> TimeCheck["_create_timestamp <= _current_timestamp<br/>Line 741"]
    TimeCheck -->|"Yes"| CreateProposal["c_create_base_proposal()<br/>Line 743<br/>Returns Proposal object"]
    TimeCheck -->|"No"| SkipCreate["Skip proposal creation<br/>proposal = None"]
    
    CreateProposal --> ApplyLevelMods["c_apply_order_levels_modifiers(proposal)<br/>Line 745"]
    
    subgraph "Order Modifiers Pipeline (Lines 745-751)"
        ApplyLevelMods --> PriceBand["c_apply_price_band(proposal)<br/>Line 843-853"]
        PriceBand --> MovingBand["c_apply_moving_price_band(proposal)<br/>Line 855-863"]
        MovingBand --> PingPong["c_apply_ping_pong(proposal)<br/>Line 864-884"]
        
        PingPong --> PriceMods["c_apply_order_price_modifiers(proposal)<br/>Line 747"]
        PriceMods --> Optimization["c_apply_order_optimization(proposal)<br/>Line 926-1024"]
        Optimization --> TxCosts["c_apply_add_transaction_costs(proposal)<br/>Line 886-924"]
        
        TxCosts --> SizeMods["c_apply_order_size_modifiers(proposal)<br/>Line 749"]
        SizeMods --> InventorySkew["c_apply_inventory_skew(proposal)<br/>Line 1130-1222"]
        
        InventorySkew --> Budget["c_apply_budget_constraint(proposal)<br/>Line 751<br/>Line 1224-1315"]
    end
    
    Budget --> TakerCheck["_take_if_crossed?<br/>Line 753"]
    TakerCheck -->|"False"| FilterTakers["c_filter_out_takers(proposal)<br/>Line 754"]
    TakerCheck -->|"True"| SkipFilter["Keep crossing orders"]
    FilterTakers --> ProcessHanging
    SkipFilter --> ProcessHanging
    
    ProcessHanging["_hanging_orders_tracker.process_tick()<br/>Line 756"] --> CancelAge["c_cancel_active_orders_on_max_age_limit()<br/>Line 758"]
    CancelAge --> CancelActive["c_cancel_active_orders(proposal)<br/>Line 759"]
    CancelActive --> CancelMinSpread["c_cancel_orders_below_min_spread()<br/>Line 760"]
    CancelMinSpread --> ShouldCreate["c_to_create_orders(proposal)<br/>Line 761"]
    ShouldCreate -->|"True"| ExecuteProposal["c_execute_orders_proposal(proposal)<br/>Line 762"]
    ShouldCreate -->|"False"| EndTick["End Tick<br/>Line 764"]
    ExecuteProposal --> EndTick
    
    WaitMarkets --> EndTick
    SkipCreate --> ProcessHanging
```

**Initialization and Shutdown**

```mermaid
graph LR
    Start["c_start(clock, timestamp)<br/>Line 696"] --> BaseStart["StrategyBase.c_start()<br/>Line 697"]
    BaseStart --> RegisterHanging["_hanging_orders_tracker.register_events()<br/>Line 700"]
    RegisterHanging --> CheckHanging["_hanging_orders_enabled?<br/>Line 702"]
    CheckHanging -->|"True"| RestoreOrders["c_track_restored_orders()<br/>Line 704-709"]
    CheckHanging -->|"False"| Ready["Strategy Ready"]
    RestoreOrders --> Ready
    
    Stop["c_stop(clock)<br/>Line 711"] --> UnregisterHanging["_hanging_orders_tracker.unregister_events()<br/>Line 712"]
    UnregisterHanging --> BaseStop["StrategyBase.c_stop(clock)<br/>Line 713"]
```

**Sources**: [hummingbot/strategy/pure_market_making/pure_market_making.pyx:696-764](), [hummingbot/strategy/pure_market_making/pure_market_making.pyx:843-924](), [hummingbot/strategy/pure_market_making/pure_market_making.pyx:1130-1315]()

## Configuration System

The PMM strategy uses an extensive configuration system defined in `pure_market_making_config_map.py` [hummingbot/strategy/pure_market_making/pure_market_making_config_map.py:120](). Key configuration categories include:

### Core Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `exchange` | str | Target exchange connector |
| `market` | str | Trading pair (e.g., BTC-USDT) |
| `bid_spread` | Decimal | Distance below mid price for bids (%) |
| `ask_spread` | Decimal | Distance above mid price for asks (%) |
| `order_amount` | Decimal | Base order size |
| `order_refresh_time` | float | Order refresh interval (seconds) |

### Advanced Features

| Parameter | Type | Description |
|-----------|------|-------------|
| `order_levels` | int | Number of order levels per side |
| `inventory_skew_enabled` | bool | Enable inventory-based order skewing |
| `hanging_orders_enabled` | bool | Enable hanging orders feature |
| `order_optimization_enabled` | bool | Enable best bid/ask jumping |
| `ping_pong_enabled` | bool | Alternate between buys and sells |

**Sources**: [hummingbot/strategy/pure_market_making/pure_market_making_config_map.py:120-448]()

### Configuration Flow

```mermaid
graph LR
    ConfigMap["pure_market_making_config_map<br/>(Parameter Definitions)"] --> StartScript["start.py<br/>(Configuration Processing)"]
    StartScript --> StrategyInit["PureMarketMakingStrategy.init_params()<br/>(Strategy Initialization)"]
    
    subgraph "Configuration Processing"
        StartScript --> ConvertDecimals["Convert Percentages<br/>(bid_spread / 100)"]
        ConvertDecimals --> CreateDelegates["Create Price Delegates<br/>(External Sources)"]
        CreateDelegates --> MovingBand["MovingPriceBand<br/>(Dynamic Price Limits)"]
        MovingBand --> SplitLevels["Split Order Levels<br/>(order_override creation)"]
    end
    
    StrategyInit --> StrategyReady["Strategy Ready"]
```

**Sources**: [hummingbot/strategy/pure_market_making/start.py:14-145](), [hummingbot/strategy/pure_market_making/pure_market_making.pyx:51-147]()

## Order Management Process

### Proposal Creation and Execution

The strategy uses a `Proposal` object (defined in `data_types.py`) to represent planned orders before execution [hummingbot/strategy/pure_market_making/data_types.py:48](). A `Proposal` contains two lists of `PriceSize` objects representing buy and sell orders.

**Base Proposal Creation Flow**

```mermaid
graph TD
    Start["c_create_base_proposal()<br/>Line 766"] --> GetRefs["Get reference prices:<br/>buy_reference_price = self.get_price()<br/>sell_reference_price = self.get_price()<br/>Line 772"]
    
    GetRefs --> CheckInventoryCost["_inventory_cost_price_delegate?<br/>Line 774"]
    CheckInventoryCost -->|"Not None"| GetCostPrice["inventory_cost_price = delegate.get_price()<br/>Line 775"]
    GetCostPrice --> AdjustSell["sell_reference_price = max(inventory_cost, sell_ref)<br/>Line 778<br/>(Prevents selling below cost)"]
    CheckInventoryCost -->|"None"| CheckOverride
    AdjustSell --> CheckOverride
    
    CheckOverride["_order_override configured?<br/>Line 786"] -->|"Yes"| CustomLoop["For key, value in order_override.items():<br/>Line 788"]
    CheckOverride -->|"No"| StandardOrders
    
    subgraph "Custom Order Override (Lines 788-803)"
        CustomLoop --> ParseCustom["value[0] = 'buy' or 'sell'<br/>value[1] = spread %<br/>value[2] = size"]
        ParseCustom --> CalcCustomPrice["price = ref * (1 +/- spread/100)<br/>Line 791, 798"]
        CalcCustomPrice --> QuantizeCustom["price = market.c_quantize_order_price()<br/>size = market.c_quantize_order_amount()<br/>Line 792-794, 799-801"]
        QuantizeCustom --> AppendCustom["buys.append() or sells.append()<br/>Line 796, 803"]
    end
    
    subgraph "Standard Order Generation (Lines 805-820)"
        StandardOrders --> BuyLoop["For level in range(0, _buy_levels):<br/>Line 806"]
        BuyLoop --> CalcBuyPrice["price = buy_ref * (1 - _bid_spread - level*_order_level_spread)<br/>Line 807"]
        CalcBuyPrice --> CalcBuySize["size = _order_amount + (_order_level_amount * level)<br/>Line 809"]
        CalcBuySize --> QuantizeBuy["price = market.c_quantize_order_price()<br/>size = market.c_quantize_order_amount()<br/>Line 808, 810"]
        QuantizeBuy --> AppendBuy["if size > 0: buys.append(PriceSize(price, size))<br/>Line 811-812"]
        
        AppendBuy --> SellLoop["For level in range(0, _sell_levels):<br/>Line 814"]
        SellLoop --> CalcSellPrice["price = sell_ref * (1 + _ask_spread + level*_order_level_spread)<br/>Line 815"]
        CalcSellPrice --> CalcSellSize["size = _order_amount + (_order_level_amount * level)<br/>Line 817"]
        CalcSellSize --> QuantizeSell["price = market.c_quantize_order_price()<br/>size = market.c_quantize_order_amount()<br/>Line 816, 818"]
        QuantizeSell --> AppendSell["if size > 0: sells.append(PriceSize(price, size))<br/>Line 819-820"]
    end
    
    AppendCustom --> Return["return Proposal(buys, sells)<br/>Line 822"]
    AppendSell --> Return
```

**Proposal Execution**

```mermaid
graph TD
    Execute["c_execute_orders_proposal(proposal)<br/>Line 1317"] --> CheckTimestamp["self._create_timestamp > self._current_timestamp?<br/>Line 1318"]
    CheckTimestamp -->|"Yes"| Return["return (already created)<br/>Line 1319"]
    CheckTimestamp -->|"No"| GetActive["active_orders = self.active_orders<br/>Line 1321"]
    
    GetActive --> CancelNonHanging["Cancel non-hanging orders<br/>Line 1323-1330"]
    CancelNonHanging --> WaitCheck["_should_wait_order_cancel_confirmation?<br/>Line 1332"]
    WaitCheck -->|"True"| Return2["return (wait for cancel)<br/>Line 1333"]
    WaitCheck -->|"False"| PlaceOrders["Place buy and sell orders<br/>Line 1335-1352"]
    
    subgraph "Order Placement (Lines 1335-1352)"
        PlaceOrders --> PlaceBuys["For each buy in proposal.buys:<br/>self.c_buy()<br/>Line 1335-1344"]
        PlaceBuys --> PlaceSells["For each sell in proposal.sells:<br/>self.c_sell()<br/>Line 1346-1352"]
    end
    
    PlaceSells --> SetTimestamp["_create_timestamp = _current_timestamp + _order_refresh_time<br/>Line 1354"]
    SetTimestamp --> Done["Orders placed"]
```

**Sources**: [hummingbot/strategy/pure_market_making/pure_market_making.pyx:766-822](), [hummingbot/strategy/pure_market_making/pure_market_making.pyx:1317-1354](), [hummingbot/strategy/pure_market_making/data_types.py:48-56]()

### Order Refresh and Cancellation Logic

The strategy uses multiple mechanisms to determine when to cancel and replace orders [hummingbot/strategy/pure_market_making/pure_market_making.pyx:1026]().

**Order Cancellation Decision Flow**

```mermaid
graph TD
    CancelActive["c_cancel_active_orders(proposal)<br/>Line 1026"] --> GetNonHanging["Get active_non_hanging_orders<br/>(excludes hanging orders)<br/>Line 1030"]
    
    GetNonHanging --> CheckEmpty["len(active_orders) == 0?<br/>Line 1031"]
    CheckEmpty -->|"True"| Return1["return<br/>Line 1032"]
    CheckEmpty -->|"False"| CheckProposal["proposal is not None?<br/>Line 1034"]
    
    CheckProposal -->|"True"| CheckBudget["proposal.buys or proposal.sells empty?<br/>Line 1035"]
    CheckProposal -->|"False"| NoCancel["return (no proposal)<br/>Line 1071"]
    
    CheckBudget -->|"Empty buys"| CancelBuys["Cancel all buy orders<br/>Line 1038-1041"]
    CheckBudget -->|"Empty sells"| CancelSells["Cancel all sell orders<br/>Line 1043-1046"]
    CheckBudget -->|"Both exist"| CheckTolerance
    
    CancelBuys --> CheckSells["Empty sells?<br/>Line 1043"]
    CheckSells -->|"Yes"| CancelSells
    CheckSells -->|"No"| CheckTolerance
    CancelSells --> Return2["return"]
    
    CheckTolerance["_order_refresh_tolerance_pct < 0?<br/>Line 1048"] -->|"True"| CancelAll["Cancel all non-hanging orders<br/>Line 1050-1053"]
    CheckTolerance -->|"False"| GetPrices["Get current_prices and proposal_prices<br/>Line 1055-1056"]
    
    GetPrices --> WithinTolerance["c_is_within_tolerance(current, proposal)<br/>Line 1058"]
    WithinTolerance -->|"True"| NoCancel2["return (within tolerance)<br/>Line 1059"]
    WithinTolerance -->|"False"| CancelAll2["Cancel all non-hanging orders<br/>Line 1062-1068"]
    
    CancelAll --> SetCancelTime["_cancel_timestamp = _current_timestamp<br/>Line 1070"]
    CancelAll2 --> SetCancelTime
    SetCancelTime --> Return3["return"]
```

**Tolerance Checking Implementation**

```mermaid
graph TD
    ToleranceCheck["c_is_within_tolerance(current_prices, proposal_prices)<br/>Line 1080"] --> SameLength["len(current) == len(proposal)?<br/>Line 1087"]
    SameLength -->|"False"| ReturnFalse["return False<br/>Line 1088"]
    SameLength -->|"True"| Loop["For i in range(len(current)):<br/>Line 1090"]
    
    Loop --> CalcDiff["price_diff = abs(current[i] - proposal[i])<br/>Line 1091"]
    CalcDiff --> CalcThreshold["threshold = _order_refresh_tolerance_pct * current[i]<br/>Line 1092"]
    CalcThreshold --> Compare["price_diff > threshold?<br/>Line 1093"]
    Compare -->|"True"| ReturnFalse2["return False<br/>Line 1094"]
    Compare -->|"False"| NextIteration["Continue loop"]
    NextIteration --> MoreItems["More items?"]
    MoreItems -->|"Yes"| Loop
    MoreItems -->|"No"| ReturnTrue["return True<br/>Line 1095"]
```

**Age-based Cancellation**

```mermaid
graph TD
    AgeCancel["c_cancel_active_orders_on_max_age_limit()<br/>Line 1108"] --> GetOrders["Get active_orders<br/>Line 1109"]
    GetOrders --> Loop["For order in active_orders:<br/>Line 1110"]
    
    Loop --> CalcAge["age = order_age(order, _current_timestamp)<br/>Line 1111"]
    CalcAge --> CheckAge["age > _max_order_age?<br/>Line 1115"]
    CheckAge -->|"True"| MatchPrice["order.price == original_price?<br/>Line 1116-1118"]
    CheckAge -->|"False"| Next["Continue to next order"]
    
    MatchPrice -->|"True"| Cancel["self.c_cancel_order(order.client_order_id)<br/>Line 1123"]
    MatchPrice -->|"False"| Next
    Cancel --> Next
    Next --> MoreOrders["More orders?"]
    MoreOrders -->|"Yes"| Loop
    MoreOrders -->|"No"| Done["Done"]
```

**Minimum Spread Cancellation**

```mermaid
graph TD
    MinSpread["c_cancel_orders_below_min_spread()<br/>Line 1356"] --> CheckEnabled["_minimum_spread >= 0?<br/>Line 1357"]
    CheckEnabled -->|"False"| Return["return<br/>Line 1358"]
    CheckEnabled -->|"True"| GetPrice["price = self.get_price()<br/>Line 1359"]
    
    GetPrice --> GetActive["active_orders = self.active_orders<br/>Line 1360"]
    GetActive --> Loop["For order in active_orders:<br/>Line 1361"]
    
    Loop --> CalcSpread["spread = abs(order.price - price) / price<br/>Line 1362"]
    CalcSpread --> CheckSpread["spread < _minimum_spread?<br/>Line 1363"]
    CheckSpread -->|"True"| Cancel["self.c_cancel_order(order.client_order_id)<br/>Line 1364"]
    CheckSpread -->|"False"| Next["Continue to next order"]
    Cancel --> Next
    Next --> MoreOrders["More orders?"]
    MoreOrders -->|"Yes"| Loop
    MoreOrders -->|"No"| Done["Done"]
```

**Sources**: [hummingbot/strategy/pure_market_making/pure_market_making.pyx:1026-1095](), [hummingbot/strategy/pure_market_making/pure_market_making.pyx:1108-1128](), [hummingbot/strategy/pure_market_making/pure_market_making.pyx:1356-1365]()

## Key Features

### Multi-Level Orders

The strategy supports placing multiple order levels on each side of the order book [hummingbot/strategy/pure_market_making/pure_market_making.pyx:806]().

**Standard Multi-Level Configuration**

- **`order_levels`**: Number of orders per side (default: 1)
- **`order_level_spread`**: Additional spread increment per level (as percentage)
- **`order_level_amount`**: Size change per level (positive = increasing, negative = decreasing)

**Order Level Calculation**

For level `n` (0-indexed):
```
Buy Price = mid_price * (1 - bid_spread - n * order_level_spread)
Buy Size = order_amount + (n * order_level_amount)

Sell Price = mid_price * (1 + ask_spread + n * order_level_spread)
Sell Size = order_amount + (n * order_level_amount)
```

**Split Order Levels (Advanced)**

The `split_order_levels_enabled` feature allows specifying different spreads and amounts for each individual level [hummingbot/strategy/pure_market_making/start.py:56]().

**Configuration Parameters**

- **`split_order_levels_enabled`**: Enables per-level configuration (default: False)
- **`bid_order_level_spreads`**: Comma-separated list of bid spreads (e.g., "1,1.5,2")
- **`ask_order_level_spreads`**: Comma-separated list of ask spreads (e.g., "1,1.5,2")
- **`bid_order_level_amounts`**: Comma-separated list of bid amounts (e.g., "1,1.5,2")
- **`ask_order_level_amounts`**: Comma-separated list of ask amounts (e.g., "1,1.5,2")

**Split Levels Processing** (in `start.py`)

```mermaid
graph TD
    CheckSplit["split_order_levels_enabled?<br/>Line 56"] -->|"True"| ParseLists["Parse CSV strings to Decimal lists<br/>Lines 63-70"]
    CheckSplit -->|"False"| StandardInit["Use standard order_levels config"]
    
    ParseLists --> ZipLists["Zip bid spreads with bid amounts<br/>Zip ask spreads with ask amounts<br/>Lines 72-73"]
    ZipLists --> CreateOverride["Create order_override dict:<br/>{'split_level_0': ['buy', spread, amount],<br/> 'split_level_1': ['sell', spread, amount],<br/> ...}<br/>Lines 75-77"]
    
    CreateOverride --> PassToStrategy["Pass order_override to strategy.init_params()<br/>Line 135"]
```

When `order_override` is set, `c_create_base_proposal()` uses these custom orders instead of the standard level calculation [hummingbot/strategy/pure_market_making/pure_market_making.pyx:786-803]().

**Sources**: [hummingbot/strategy/pure_market_making/pure_market_making.pyx:806-820](), [hummingbot/strategy/pure_market_making/start.py:56-77](), [hummingbot/strategy/pure_market_making/pure_market_making_config_map.py:396-447]()

### Inventory Skew

Inventory skew dynamically adjusts order sizes to maintain a target ratio of base to quote assets [hummingbot/strategy/pure_market_making/pure_market_making.pyx:1130]().

**Configuration Parameters**

- **`inventory_skew_enabled`**: Enables the feature
- **`inventory_target_base_pct`**: Target percentage of portfolio value in base asset (default 50%)
- **`inventory_range_multiplier`**: Sets the tolerance range as a multiple of total order size

**Inventory Skew Calculation**

```mermaid
graph TD
    ApplySkew["c_apply_inventory_skew(proposal)<br/>Line 1130"] --> CheckEnabled["_inventory_skew_enabled?<br/>Line 1131"]
    CheckEnabled -->|"False"| Return["return<br/>Line 1132"]
    CheckEnabled -->|"True"| GetPrice["price = self.get_price()<br/>Line 1134"]
    
    GetPrice --> GetBalances["base_balance, quote_balance = <br/>c_get_adjusted_available_balance(active_orders)<br/>Line 1136-1137"]
    GetBalances --> CalcOrderSize["total_order_size = calculate_total_order_size(<br/>_order_amount, _order_level_amount, _order_levels)<br/>Line 1139"]
    
    CalcOrderSize --> CalcValues["base_value = base_balance * price<br/>quote_value = quote_balance / price<br/>total_value = base_balance + quote_value<br/>Line 1141-1143"]
    
    CalcValues --> CalcRatio["base_asset_ratio = base_balance / total_value<br/>Line 1146"]
    CalcRatio --> CalcRange["base_asset_range = total_order_size * _inventory_range_multiplier<br/>base_asset_range = min(base_asset_range, total_value * 0.5)<br/>Line 1156-1157"]
    
    CalcRange --> CallCFunc["bid_ask_ratios = c_calculate_bid_ask_ratios_from_base_asset_ratio(<br/>  base_balance, quote_balance, price,<br/>  _inventory_target_base_pct, base_asset_range)<br/>Line 1159-1164"]
    
    CallCFunc --> AdjustSizes["For each buy: size *= bid_ratio<br/>For each sell: size *= ask_ratio<br/>Line 1166-1176"]
    AdjustSizes --> Quantize["Quantize adjusted sizes<br/>Line 1178-1215"]
    Quantize --> RemoveZero["Remove orders with size = 0<br/>Line 1217-1222"]
```

**Sources**: [hummingbot/strategy/pure_market_making/pure_market_making.pyx:1130-1222](), [hummingbot/strategy/pure_market_making/pure_market_making.pyx:495-550](), [hummingbot/strategy/pure_market_making/inventory_skew_calculator.pyx:1-125]()

### Hanging Orders

Hanging orders prevent the cancellation of orders on one side when the opposite side gets filled [hummingbot/strategy/hanging_orders_tracker.py:1]().

**Configuration Parameters**

- **`hanging_orders_enabled`**: Enables the feature (default: False)
- **`hanging_orders_cancel_pct`**: Spread percentage from mid price at which to cancel hanging orders (default: 10%)

**Hanging Order Lifecycle**

```mermaid
graph TD
    OrderFilled["Order filled event"] --> CheckEnabled["_hanging_orders_enabled?<br/>HangingOrdersTracker.is_order_id_in_completed_hanging_orders()"]
    CheckEnabled -->|"False"| Normal["Normal cancellation behavior"]
    CheckEnabled -->|"True"| CheckPair["Is there an unfilled order on opposite side?<br/>from same CreatedPairOfOrders?"]
    
    CheckPair -->|"Yes"| MarkHanging["Add opposite order to hanging_orders<br/>HangingOrdersTracker.add_as_hanging_order()"]
    CheckPair -->|"No"| Normal
    
    MarkHanging --> SkipCancel["Skip cancellation in<br/>c_cancel_active_orders()"]
    
    ProcessTick["process_tick() called every tick"] --> CheckHangingOrders["For each hanging order:<br/>Check current spread"]
    CheckHangingOrders --> CalcSpread["spread = abs(order.price - mid_price) / mid_price"]
    CalcSpread --> CompareThreshold["spread > _hanging_orders_cancel_pct?"]
    CompareThreshold -->|"True"| CancelHanging["Cancel hanging order"]
    CompareThreshold -->|"False"| KeepHanging["Keep hanging order"]
```

**Sources**: [hummingbot/strategy/pure_market_making/pure_market_making.pyx:700-709](), [hummingbot/strategy/pure_market_making/pure_market_making.pyx:756](), [hummingbot/strategy/hanging_orders_tracker.py:1-240]()

### Order Optimization

Order optimization adjusts order prices to be just inside the current best bid/ask [hummingbot/strategy/pure_market_making/pure_market_making.pyx:926]().

**Configuration Parameters**

- **`order_optimization_enabled`**: Enables the feature (default: False)
- **`bid_order_optimization_depth`**: Base asset amount to ignore at top of bid side
- **`ask_order_optimization_depth`**: Base asset amount to ignore at top of ask side

**Optimization Algorithm**

```mermaid
graph TD
    Optimize["c_apply_order_optimization(proposal)<br/>Line 926"] --> CheckEnabled["_order_optimization_enabled?<br/>Line 927"]
    CheckEnabled -->|"False"| Return["return<br/>Line 928"]
    CheckEnabled -->|"True"| GetOrderBook["order_book = market.get_order_book(trading_pair)<br/>Line 930"]
    
    GetOrderBook --> ProcessBuys["Process buy orders"]
    
    subgraph "Buy Order Optimization (Lines 933-977)"
        ProcessBuys --> LoopBuys["For each buy in proposal.buys:<br/>Line 933"]
        LoopBuys --> GetTopBid["top_bid_price = get_price_by_type(<br/>  order_book, PriceType.BestBid,<br/>  _bid_order_optimization_depth)<br/>Line 937-941"]
        GetTopBid --> CheckBuyPrice["buy.price < top_bid_price?<br/>Line 943"]
        CheckBuyPrice -->|"True"| OptimizeBuy["optimized_price = min(buy.price * 1.0001, top_bid_price)<br/>Line 945"]
        CheckBuyPrice -->|"False"| NextBuy["Keep original buy price"]
        OptimizeBuy --> QuantizeBuy["buy.price = market.c_quantize_order_price()<br/>Line 955"]
    end
    
    QuantizeBuy --> ProcessSells
    NextBuy --> ProcessSells
    
    subgraph "Sell Order Optimization (Lines 979-1024)"
        ProcessSells --> LoopSells["For each sell in proposal.sells:<br/>Line 979"]
        LoopSells --> GetTopAsk["top_ask_price = get_price_by_type(<br/>  order_book, PriceType.BestAsk,<br/>  _ask_order_optimization_depth)<br/>Line 983-987"]
        GetTopAsk --> CheckSellPrice["sell.price > top_ask_price?<br/>Line 989"]
        CheckSellPrice -->|"True"| OptimizeSell["optimized_price = max(sell.price * 0.9999, top_ask_price)<br/>Line 991"]
        CheckSellPrice -->|"False"| NextSell["Keep original sell price"]
        OptimizeSell --> QuantizeSell["sell.price = market.c_quantize_order_price()<br/>Line 1001"]
    end
    
    QuantizeSell --> Done["Optimization complete"]
    NextSell --> Done
```

**Sources**: [hummingbot/strategy/pure_market_making/pure_market_making.pyx:926-1024](), [hummingbot/strategy/pure_market_making/pure_market_making_config_map.py:304-327]()

### Price Bands

Price bands limit order placement to specific price ranges:

#### Static Price Bands
- **`price_ceiling`**: Maximum price for buy orders [hummingbot/strategy/pure_market_making/pure_market_making.pyx:124]()
- **`price_floor`**: Minimum price for sell orders [hummingbot/strategy/pure_market_making/pure_market_making.pyx:125]()

#### Moving Price Bands
- **`moving_price_band_enabled`**: Dynamic price band toggle [hummingbot/strategy/pure_market_making/moving_price_band.py:21]()
- **`price_ceiling_pct`**: Percentage above current price for ceiling
- **`price_floor_pct`**: Percentage below current price for floor  
- **`price_band_refresh_time`**: Update interval for dynamic bands

```mermaid
graph TD
    PriceBand["MovingPriceBand"] --> Update["update(timestamp, price)"]
    Update --> SetFloor["price_floor = price * (1 + price_floor_pct/100)"]
    Update --> SetCeiling["price_ceiling = price * (1 + price_ceiling_pct/100)"]
    
    CheckTime["check_and_update_price_band()"] --> TimeElapsed["timestamp >= set_time + refresh_time?"]
    TimeElapsed -->|Yes| Update
    TimeElapsed -->|No| KeepBands["Keep current bands"]
    
    CheckExceed["check_price_ceiling_exceeded()<br/>check_price_floor_exceeded()"] --> FilterOrders["Filter proposal orders"]
```

**Sources**: [hummingbot/strategy/pure_market_making/moving_price_band.py:9-89](), [hummingbot/strategy/pure_market_making/pure_market_making.pyx:855-863](), [hummingbot/strategy/pure_market_making/pure_market_making.pyx:124-125]()

### Price Sources and Price Types

The strategy provides flexible pricing mechanisms through price sources and price types [hummingbot/strategy/pure_market_making/pure_market_making.pyx:413]().

**Price Source Configuration**

| Price Source | Implementation | Configuration | Usage |
|--------------|----------------|---------------|--------|
| `current_market` | Direct from `_market_info` | Default | Uses the trading exchange's order book |
| `external_market` | `OrderBookAssetPriceDelegate` | `price_source_exchange`, `price_source_market` | References a different exchange for price |
| `custom_api` | `APIAssetPriceDelegate` | `price_source_custom_api`, `custom_api_update_interval` | HTTP API endpoint returning price |

**Price Type Options**

The `price_type` configuration determines which price to use:

| Price Type | Description |
|-----------|-------------|
| `mid_price` | Order book mid price |
| `last_price` | Most recent market trade |
| `last_own_trade_price` | Strategy's own last trade (updated on fills) |
| `best_bid` | Highest bid in order book |
| `best_ask` | Lowest ask in order book |
| `inventory_cost` | Average cost basis of inventory |

**Sources**: [hummingbot/strategy/pure_market_making/pure_market_making.pyx:413-438](), [hummingbot/strategy/pure_market_making/start.py:85-98](), [hummingbot/strategy/pure_market_making/pure_market_making.pyx:774-782]()

### Ping Pong Mode

Ping pong mode alternates between buy and sell orders, preventing continuous accumulation in one direction [hummingbot/strategy/pure_market_making/pure_market_making.pyx:864]().

**Implementation**

The strategy tracks filled orders via `_filled_buys_balance` and `_filled_sells_balance` [hummingbot/strategy/pure_market_making/pure_market_making.pyx:139-140](). When a buy fills, subsequent ticks skip lower buy levels until a sell fills, and vice versa.

**Sources**: [hummingbot/strategy/pure_market_making/pure_market_making.pyx:864-882](), [hummingbot/strategy/pure_market_making/pure_market_making.pyx:139-140]()

## Strategy Status and Monitoring

The strategy provides comprehensive status reporting through the `format_status()` method [hummingbot/strategy/pure_market_making/pure_market_making.pyx:648]().

**Status Display Components**

```mermaid
graph TD
    FormatStatus["format_status()<br/>Line 648"] --> CheckReady["_all_markets_ready?<br/>Line 649"]
    CheckReady -->|"False"| ReturnNotReady["return 'Market connectors are not ready.'<br/>Line 650"]
    CheckReady -->|"True"| InitLists["Initialize lines and warning_lines lists<br/>Line 652-653"]
    
    InitLists --> CheckWarnings["Add ping_pong_warning_lines<br/>Add network_warning<br/>Lines 654-655"]
    
    CheckWarnings --> MarketDF["market_status_data_frame()<br/>Lines 657-658"]
    MarketDF --> AssetsDF["pure_mm_assets_df()<br/>Lines 660-666"]
    
    AssetsDF --> CheckSkew["_inventory_skew_enabled?<br/>Line 662"]
    CheckSkew -->|"True"| InventoryDF["inventory_skew_stats_data_frame()<br/>Lines 663-665"]
    CheckSkew -->|"False"| CheckOrders
    InventoryDF --> CheckOrders
    
    CheckOrders["len(active_orders) > 0?<br/>Line 673"] -->|"True"| OrdersDF["active_orders_df()<br/>Lines 674-675"]
    CheckOrders -->|"False"| NoOrders["'No active maker orders'<br/>Line 677"]
```

**Sources**: [hummingbot/strategy/pure_market_making/pure_market_making.pyx:648-684](), [hummingbot/strategy/pure_market_making/pure_market_making.pyx:552-646]()

---

# Page: Cross Exchange Market Making

# Cross Exchange Market Making

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/client/config/config_data_types.py](hummingbot/client/config/config_data_types.py)
- [hummingbot/client/config/strategy_config_data_types.py](hummingbot/client/config/strategy_config_data_types.py)
- [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making_config_map_pydantic.py](hummingbot/strategy/avellaneda_market_making/avellaneda_market_making_config_map_pydantic.py)
- [hummingbot/strategy/cross_exchange_market_making/cross_exchange_market_making.py](hummingbot/strategy/cross_exchange_market_making/cross_exchange_market_making.py)
- [hummingbot/strategy/cross_exchange_market_making/cross_exchange_market_making_config_map_pydantic.py](hummingbot/strategy/cross_exchange_market_making/cross_exchange_market_making_config_map_pydantic.py)
- [hummingbot/strategy/cross_exchange_market_making/start.py](hummingbot/strategy/cross_exchange_market_making/start.py)
- [test/hummingbot/client/config/test_strategy_config_data_types.py](test/hummingbot/client/config/test_strategy_config_data_types.py)
- [test/hummingbot/strategy/amm_arb/test_amm_arb_start.py](test/hummingbot/strategy/amm_arb/test_amm_arb_start.py)
- [test/hummingbot/strategy/avellaneda_market_making/test_avellaneda_market_making_config_map_pydantic.py](test/hummingbot/strategy/avellaneda_market_making/test_avellaneda_market_making_config_map_pydantic.py)
- [test/hummingbot/strategy/avellaneda_market_making/test_avellaneda_market_making_start.py](test/hummingbot/strategy/avellaneda_market_making/test_avellaneda_market_making_start.py)
- [test/hummingbot/strategy/cross_exchange_market_making/test_cross_exchange_market_making.py](test/hummingbot/strategy/cross_exchange_market_making/test_cross_exchange_market_making.py)
- [test/hummingbot/strategy/cross_exchange_market_making/test_cross_exchange_market_making_config_map_pydantic.py](test/hummingbot/strategy/cross_exchange_market_making/test_cross_exchange_market_making_config_map_pydantic.py)
- [test/hummingbot/strategy/cross_exchange_market_making/test_cross_exchange_market_making_start.py](test/hummingbot/strategy/cross_exchange_market_making/test_cross_exchange_market_making_start.py)
- [test/hummingbot/strategy/liquidity_mining/test_liquidity_mining_start.py](test/hummingbot/strategy/liquidity_mining/test_liquidity_mining_start.py)
- [test/hummingbot/strategy/perpetual_market_making/test_perpetual_market_making_start.py](test/hummingbot/strategy/perpetual_market_making/test_perpetual_market_making_start.py)
- [test/hummingbot/strategy/pure_market_making/test_pure_market_making_start.py](test/hummingbot/strategy/pure_market_making/test_pure_market_making_start.py)
- [test/hummingbot/strategy/spot_perpetual_arbitrage/test_spot_perpetual_arbitrage_start.py](test/hummingbot/strategy/spot_perpetual_arbitrage/test_spot_perpetual_arbitrage_start.py)
- [test/hummingbot/strategy/test_market_trading_pair_tuple.py](test/hummingbot/strategy/test_market_trading_pair_tuple.py)

</details>



This page documents the Cross Exchange Market Making (CXMM) strategy: its conceptual model, configuration, key data structures, order tracking mechanism, and how the strategy is initialized at runtime. For the general V1 strategy framework that CXMM is built on (tick-based execution, event listeners, `StrategyBase`), see [Strategy Framework](2.4). For the V2 controller/executor approach see [Strategy V2 Framework](2.5).

---

## Concept

Cross Exchange Market Making places **limit orders on a maker exchange** and, when those orders fill, immediately **hedges the resulting position on a taker exchange** using market orders. The bot profits from the spread between the maker limit price and the taker market price, after accounting for fees on both sides.

```
Maker Exchange            Taker Exchange
──────────────            ──────────────
BID limit order  ──fill──►  SELL market order  (hedges long)
ASK limit order  ──fill──►  BUY  market order  (hedges short)
```

The hedge is reactive: no taker order is sent until a maker fill event fires. This keeps taker-side market impact minimal and ties risk directly to actual fills.

---

## Key Data Structures

### `MakerTakerMarketPair`

Defined in `hummingbot/strategy/maker_taker_market_pair.py`.

`MakerTakerMarketPair` is a lightweight `NamedTuple` that bundles a maker-side and taker-side `MarketTradingPairTuple`. Each `MarketTradingPairTuple` holds the connector object, the raw trading pair string, and the base/quote asset symbols.

A single `MakerTakerMarketPair` instance is the central argument passed into the strategy at startup and is referenced by the order tracker throughout the strategy's lifetime.

| Field    | Type                    | Description                                  |
|----------|-------------------------|----------------------------------------------|
| `maker`  | `MarketTradingPairTuple`| The exchange where limit orders are posted   |
| `taker`  | `MarketTradingPairTuple`| The exchange where hedges are executed       |

Sources: [hummingbot/strategy/maker_taker_market_pair.py:1-18](), [hummingbot/strategy/cross_exchange_market_making/start.py:59-60]()

---

### `OrderIDMarketPairTracker`

Defined in `hummingbot/strategy/cross_exchange_market_making/order_id_market_pair_tracker.py`.

This class forms the bookkeeping layer that maps each live order ID back to its originating `MakerTakerMarketPair` and exchange, so that when a fill event fires the strategy can look up the correct hedge target.

**Order Tracking Mechanism:**

| Method / Property               | Description                                                          |
|---------------------------------|----------------------------------------------------------------------|
| `start_tracking_order_id()`     | Registers a new order; sets no expiry yet                            |
| `stop_tracking_order_id()`      | Schedules expiry at `current_timestamp + expiry_timeout`             |
| `get_market_pair_from_order_id()`| Looks up the `MakerTakerMarketPair` for a given order ID           |
| `get_exchange_from_order_id()`  | Looks up the connector object for a given order ID                   |
| `check_and_expire_tracking_items()` | Purges items whose `expiry_timestamp` has passed               |

The tracker is used by the strategy to maintain the link between maker fills and the required taker hedge parameters.

**Order ID lifecycle:**

```mermaid
stateDiagram-v2
    [*] --> "Tracked": "start_tracking_order_id()"
    "Tracked" --> "Expiring": "stop_tracking_order_id() → sets expiry_timestamp"
    "Expiring" --> [*]: "check_and_expire_tracking_items() → purged"
    "Tracked" --> "Expiring": "order cancelled / filled"
```

Sources: [hummingbot/strategy/cross_exchange_market_making/order_id_market_pair_tracker.py:1-89](), [hummingbot/strategy/cross_exchange_market_making/cross_exchange_market_making.py:112-112]()

---

## Strategy Initialization

Strategy startup is handled by the `start()` coroutine in `hummingbot/strategy/cross_exchange_market_making/start.py`.

**Initialization sequence:**

```mermaid
flowchart TD
    A["start()"] --> B["Read CrossExchangeMarketMakingConfigMap:\nmaker_market, taker_market,\nmaker_market_trading_pair,\ntaker_market_trading_pair"]
    B --> C{"Same base AND\nsame quote?"}
    C -- "Yes" --> D["required_rate_oracle = False"]
    C -- "No" --> E["required_rate_oracle = True\nPopulate rate_oracle_pairs"]
    D --> F["initialize_markets()"]
    E --> F
    F --> G["Build MarketTradingPairTuple\nfor maker and taker"]
    G --> H["Construct MakerTakerMarketPair"]
    H --> I["CrossExchangeMarketMakingStrategy()\n.init_params(config_map, market_pairs,\n  logging_options, ...)"]
```

Sources: [hummingbot/strategy/cross_exchange_market_making/start.py:12-78]()

### Rate Oracle Integration

If the maker and taker trading pairs do not share the same base or quote currency symbol, the strategy cannot directly compare prices without a conversion rate. In that case, `start()` sets `settings.required_rate_oracle = True` and populates `settings.rate_oracle_pairs` with the pairs needed for conversion:

- If bases differ (e.g. `ETH` vs `BTC`): adds `"{second_base}-{first_base}"` to `rate_oracle_pairs` [hummingbot/strategy/cross_exchange_market_making/start.py:29-30]()
- If quotes differ (e.g. `USDT` vs `USDC`): adds `"{second_quote}-{first_quote}"` to `rate_oracle_pairs` [hummingbot/strategy/cross_exchange_market_making/start.py:31-32]()

The conversion logic itself is encapsulated in the `ConversionRateModel` classes within the config map. `OracleConversionRateMode` uses the `RateOracle` singleton to fetch live rates [hummingbot/strategy/cross_exchange_market_making/cross_exchange_market_making_config_map_pydantic.py:38-50](), while `TakerToMakerConversionRateMode` uses user-defined fixed rates [hummingbot/strategy/cross_exchange_market_making/cross_exchange_market_making_config_map_pydantic.py:69-134]().

---

## `CrossExchangeMarketMakingStrategy` — `init_params` Interface

After the market pair is assembled, `CrossExchangeMarketMakingStrategy` is instantiated and configured via `init_params()`:

| Parameter               | Source                          | Description                                    |
|-------------------------|---------------------------------|------------------------------------------------|
| `config_map`            | `CrossExchangeMarketMakingConfigMap` | All user-facing strategy parameters            |
| `market_pairs`          | `List[MakerTakerMarketPair]`    | One or more maker/taker pairs to manage        |
| `status_report_interval`| `float`                         | How often to log status messages               |
| `logging_options`       | `LogOption` tuple               | Which events to log (see below)                |
| `hb_app_notification`   | `bool`                          | Whether to push notifications to the UI        |

Sources: [hummingbot/strategy/cross_exchange_market_making/cross_exchange_market_making.py:80-139](), [hummingbot/strategy/cross_exchange_market_making/start.py:70-77]()

### `LogOption` Flags

The `LogOption` enum in `hummingbot/strategy/cross_exchange_market_making/cross_exchange_market_making.py` controls strategy logging:

| Flag                    | Triggers when…                                          |
|-------------------------|---------------------------------------------------------|
| `CREATE_ORDER`          | A new maker limit order is placed                       |
| `ADJUST_ORDER`          | An existing maker order is repriced or resized          |
| `MAKER_ORDER_FILLED`    | A maker limit order is filled (full or partial)         |
| `REMOVING_ORDER`        | A maker order is cancelled                              |
| `STATUS_REPORT`         | The periodic status summary is logged                   |
| `MAKER_ORDER_HEDGED`    | A taker hedge order is successfully placed              |

Sources: [hummingbot/strategy/cross_exchange_market_making/cross_exchange_market_making.py:45-53](), [hummingbot/strategy/cross_exchange_market_making/start.py:62-69]()

---

## Component Map

The diagram below associates conceptual roles with the concrete code entities that implement them.

```mermaid
classDiagram
    class CrossExchangeMarketMakingStrategy {
        +init_params(config_map, market_pairs, ...)
        +c_tick(timestamp)
        -_market_pairs: dict
        -_market_pair_tracker: OrderIDMarketPairTracker
        -_ongoing_hedging: bidict
    }

    class MakerTakerMarketPair {
        +maker: MarketTradingPairTuple
        +taker: MarketTradingPairTuple
    }

    class OrderIDMarketPairTracker {
        +start_tracking_order_id(order_id, exchange, market_pair)
        +stop_tracking_order_id(order_id)
        +get_market_pair_from_order_id(order_id)
        +get_exchange_from_order_id(order_id)
        +check_and_expire_tracking_items()
    }

    class CrossExchangeMarketMakingConfigMap {
        +maker_market: str
        +taker_market: str
        +order_amount: Decimal
        +min_profitability: Decimal
        +conversion_rate_mode: ConversionRateModel
    }

    class MarketTradingPairTuple {
        +market: ExchangeBase
        +trading_pair: str
        +base_asset: str
        +quote_asset: str
    }

    CrossExchangeMarketMakingStrategy --> MakerTakerMarketPair : "manages"
    CrossExchangeMarketMakingStrategy --> OrderIDMarketPairTracker : "uses for hedge lookup"
    CrossExchangeMarketMakingStrategy --> CrossExchangeMarketMakingConfigMap : "configured by"
    MakerTakerMarketPair --> MarketTradingPairTuple : "maker"
    MakerTakerMarketPair --> MarketTradingPairTuple : "taker"
```

Sources: [hummingbot/strategy/cross_exchange_market_making/cross_exchange_market_making.py:55-139](), [hummingbot/strategy/maker_taker_market_pair.py:1-18](), [hummingbot/strategy/cross_exchange_market_making/cross_exchange_market_making_config_map_pydantic.py:214-300]()

---

## Hedge Execution Logic

The strategy maintains internal mappings to track the relationship between maker fills and taker hedge orders:
- `_maker_to_taker_order_ids`: Holds active maker orders and all its taker orders ever created [hummingbot/strategy/cross_exchange_market_making/cross_exchange_market_making.py:130-130]().
- `_ongoing_hedging`: A `bidict` holding ongoing hedging orders mapped to their respective maker fill trades [hummingbot/strategy/cross_exchange_market_making/cross_exchange_market_making.py:115-115]().

### Conversion and Fees
When calculating profitability, the strategy must convert taker prices to maker terms. This is handled by the `ConversionRateModel` implementations [hummingbot/strategy/cross_exchange_market_making/cross_exchange_market_making_config_map_pydantic.py:15-20](). It accounts for:
1. **Base Asset Conversion**: If maker/taker base assets differ.
2. **Quote Asset Conversion**: If maker/taker quote assets differ.
3. **Gas Fees**: For Gateway (DEX) connectors, transaction fees (if available) are converted to the maker's quote asset to ensure accurate profitability checks [hummingbot/strategy/cross_exchange_market_making/cross_exchange_market_making_config_map_pydantic.py:53-66]().

---

## Configuration Parameters

The configuration is managed via `CrossExchangeMarketMakingConfigMap` (a Pydantic model). Key fields include:

| Config Field                  | Description                                              |
|-------------------------------|----------------------------------------------------------|
| `maker_market`                | Connector name for the maker exchange                    |
| `taker_market`                | Connector name for the taker exchange                    |
| `min_profitability`           | Minimum profit percentage required to place/keep an order |
| `order_amount`                | Size of the maker limit order                            |
| `order_refresh_mode`          | Choice between `PassiveOrderRefreshMode` and `ActiveOrderRefreshMode` |
| `conversion_rate_mode`        | Choice between `OracleConversionRateMode` and `TakerToMakerConversionRateMode` |

Sources: [hummingbot/strategy/cross_exchange_market_making/cross_exchange_market_making_config_map_pydantic.py:214-300](), [hummingbot/strategy/cross_exchange_market_making/start.py:13-36]()

---

# Page: Perpetual Market Making

# Perpetual Market Making

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/connector/exchange/paper_trade/__init__.py](hummingbot/connector/exchange/paper_trade/__init__.py)
- [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pxd](hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pxd)
- [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx](hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx)
- [hummingbot/strategy/cross_exchange_mining/start.py](hummingbot/strategy/cross_exchange_mining/start.py)
- [hummingbot/strategy/order_tracker.pxd](hummingbot/strategy/order_tracker.pxd)
- [hummingbot/strategy/order_tracker.pyx](hummingbot/strategy/order_tracker.pyx)
- [hummingbot/strategy/perpetual_market_making/perpetual_market_making.py](hummingbot/strategy/perpetual_market_making/perpetual_market_making.py)
- [hummingbot/strategy/perpetual_market_making/perpetual_market_making_config_map.py](hummingbot/strategy/perpetual_market_making/perpetual_market_making_config_map.py)
- [hummingbot/strategy/perpetual_market_making/perpetual_market_making_order_tracker.py](hummingbot/strategy/perpetual_market_making/perpetual_market_making_order_tracker.py)
- [hummingbot/strategy/perpetual_market_making/start.py](hummingbot/strategy/perpetual_market_making/start.py)
- [hummingbot/strategy/strategy_base.pxd](hummingbot/strategy/strategy_base.pxd)
- [hummingbot/strategy/strategy_base.pyx](hummingbot/strategy/strategy_base.pyx)
- [hummingbot/strategy/strategy_py_base.pyx](hummingbot/strategy/strategy_py_base.pyx)
- [hummingbot/templates/conf_perpetual_market_making_strategy_TEMPLATE.yml](hummingbot/templates/conf_perpetual_market_making_strategy_TEMPLATE.yml)
- [test/hummingbot/strategy/perpetual_market_making/test_perpetual_market_making.py](test/hummingbot/strategy/perpetual_market_making/test_perpetual_market_making.py)
- [test/hummingbot/strategy/perpetual_market_making/test_perpetual_market_making_config_map.py](test/hummingbot/strategy/perpetual_market_making/test_perpetual_market_making_config_map.py)
- [test/hummingbot/strategy/pure_market_making/test_pmm_config_map.py](test/hummingbot/strategy/pure_market_making/test_pmm_config_map.py)
- [test/hummingbot/strategy/test_order_tracker.py](test/hummingbot/strategy/test_order_tracker.py)

</details>



## Overview

The Perpetual Market Making strategy provides automated market making for perpetual futures and derivative markets with integrated position management. Unlike spot market making strategies (see [Pure Market Making](#3.1)), this strategy operates on leveraged derivative markets and includes profit-taking and stop-loss mechanisms to manage open positions. It extends the base strategy framework (see [Strategy Framework](#2.4)) with perpetual-specific features including leverage control, position mode selection, and funding payment handling.

**Sources:** [hummingbot/strategy/perpetual_market_making/perpetual_market_making.py:39-82]()

---

## Strategy Architecture

### Class Hierarchy

The `PerpetualMarketMakingStrategy` class extends `StrategyPyBase`, which provides a Python-friendly interface to the Cython-based `StrategyBase` framework. It utilizes a specialized `PerpetualMarketMakingOrderTracker` to maintain order state.

```mermaid
classDiagram
    class StrategyBase {
        <<cython>>
        +OrderTracker _sb_order_tracker
        +set _sb_markets
        +c_tick(timestamp)
        +c_buy_with_specific_market()
        +c_sell_with_specific_market()
        +c_did_fill_order()
        +c_did_complete_funding_payment()
    }
    
    class StrategyPyBase {
        <<cython>>
        +tick(timestamp)
        +did_fill_order()
        +did_complete_funding_payment()
    }
    
    class PerpetualMarketMakingStrategy {
        +MarketTradingPairTuple _market_info
        +int _leverage
        +PositionMode _position_mode
        +Decimal _bid_spread
        +Decimal _ask_spread
        +Decimal _long_profit_taking_spread
        +Decimal _short_profit_taking_spread
        +Decimal _stop_loss_spread
        +dict _exit_orders
        +init_params()
        +tick()
        +create_base_proposal()
        +manage_positions()
        +profit_taking_proposal()
        +stop_loss_proposal()
    }
    
    class PerpetualMarketMakingOrderTracker {
        +OrderTracker base
    }
    
    class DerivativeBase {
        <<connector>>
        +Dict[str Position] account_positions
        +set_leverage()
        +set_position_mode()
    }
    
    StrategyBase <|-- StrategyPyBase
    StrategyPyBase <|-- PerpetualMarketMakingStrategy
    PerpetualMarketMakingStrategy --> PerpetualMarketMakingOrderTracker
    PerpetualMarketMakingStrategy --> DerivativeBase
```

**Sources:** [hummingbot/strategy/perpetual_market_making/perpetual_market_making.py:39-50](), [hummingbot/strategy/strategy_py_base.pyx:21-44](), [hummingbot/strategy/strategy_base.pyx:105-146]()

---

### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `PerpetualMarketMakingStrategy` | Main Strategy Class | Orchestrates market making logic and position management. |
| `PerpetualMarketMakingOrderTracker` | Order Tracker | Specialized tracker for perpetual orders extending `OrderTracker`. |
| `DerivativeBase` | Connector Interface | Abstract interface for perpetual exchange connectors. |
| `Proposal` | Data Class | Contains lists of buy/sell orders (`PriceSize`) to execute. |
| `PriceSize` | Data Class | Represents a single order with price and size. |
| `AssetPriceDelegate` | Price Provider | Optional external price reference (e.g., `OrderBookAssetPriceDelegate`). |

**Sources:** [hummingbot/strategy/perpetual_market_making/perpetual_market_making.py:24-31](), [hummingbot/strategy/strategy_base.pyx:18](), [hummingbot/strategy/perpetual_market_making/data_types.py:1-27]()

---

## Strategy Execution Flow

### Main Tick Cycle

The strategy operates in two distinct modes depending on whether positions are open. The `tick` function is called by the `Clock` on every time interval.

```mermaid
stateDiagram-v2
    [*] --> CheckPositionModeReady
    
    CheckPositionModeReady --> SetPositionMode: position_mode_ready==False
    SetPositionMode --> CheckPositionModeReady
    CheckPositionModeReady --> CheckMarketsReady: position_mode_ready==True
    
    CheckMarketsReady --> WaitForMarkets: !all_markets_ready
    WaitForMarkets --> CheckMarketsReady
    
    CheckMarketsReady --> CheckPositions: all_markets_ready
    
    CheckPositions --> MarketMakingMode: No Open Positions
    CheckPositions --> PositionManagementMode: Has Open Positions
    
    state MarketMakingMode {
        [*] --> create_base_proposal
        create_base_proposal --> apply_order_levels_modifiers
        apply_order_levels_modifiers --> apply_order_price_modifiers
        apply_order_price_modifiers --> apply_budget_constraint
        apply_budget_constraint --> filter_out_takers
        filter_out_takers --> cancel_active_orders
        cancel_active_orders --> execute_orders_proposal
        execute_orders_proposal --> [*]
    }
    
    state PositionManagementMode {
        [*] --> profit_taking_proposal
        profit_taking_proposal --> execute_profit_orders: Has Profitable Position
        execute_profit_orders --> stop_loss_proposal
        profit_taking_proposal --> stop_loss_proposal: Not Yet Profitable
        stop_loss_proposal --> execute_stop_loss: Position Below Stop Loss
        stop_loss_proposal --> [*]: No Action Needed
        execute_stop_loss --> [*]
    }
    
    MarketMakingMode --> [*]
    PositionManagementMode --> [*]
```

**Sources:** [hummingbot/strategy/perpetual_market_making/perpetual_market_making.py:451-515](), [hummingbot/strategy/strategy_py_base.pyx:39-44]()

---

### Order Proposal Pipeline

When no positions are open, the strategy creates maker orders through a multi-stage pipeline:

```mermaid
flowchart TD
    Start["tick() called"] --> CheckTime{"current_timestamp >= _create_timestamp"}
    CheckTime -->|No| End["Skip order creation"]
    CheckTime -->|Yes| CreateBase["create_base_proposal()"]
    
    CreateBase --> BaseProposal["Proposal with buys/sells<br/>at bid_spread/ask_spread"]
    
    BaseProposal --> OrderLevels["apply_order_levels_modifiers()"]
    OrderLevels --> LevelsResult["Adjust buy_levels/sell_levels<br/>based on order_override"]
    
    LevelsResult --> PriceModifiers["apply_order_price_modifiers()"]
    PriceModifiers --> PriceResult["Apply order_optimization<br/>price_ceiling/price_floor"]
    
    PriceResult --> Budget["apply_budget_constraint()"]
    Budget --> BudgetResult["Use BudgetChecker to validate<br/>sufficient collateral"]
    
    BudgetResult --> Filter["filter_out_takers()"]
    Filter --> FilterResult["Remove orders that cross spread"]
    
    FilterResult --> Cancel["cancel_active_orders()"]
    Cancel --> Execute["execute_orders_proposal()"]
    Execute --> End
```

**Sources:** [hummingbot/strategy/perpetual_market_making/perpetual_market_making.py:487-508](), [hummingbot/strategy/perpetual_market_making/perpetual_market_making.py:821-1050]()

---

## Position Management

### Position Lifecycle

Positions are monitored during each tick. The strategy evaluates whether to exit positions based on profit targets or stop-loss triggers.

```mermaid
stateDiagram-v2
    [*] --> NoPosition: Strategy Started
    
    NoPosition --> LongPosition: Buy Order Filled
    NoPosition --> ShortPosition: Sell Order Filled
    
    state LongPosition {
        [*] --> MonitorPrice
        MonitorPrice --> CheckProfitTaking: ask_price > entry_price
        CheckProfitTaking --> PlaceTakeProfitSell: profit >= long_profit_taking_spread
        PlaceTakeProfitSell --> MonitorPrice
        
        MonitorPrice --> CheckStopLoss: bid_price < entry_price
        CheckStopLoss --> PlaceStopLossSell: loss >= stop_loss_spread
        PlaceStopLossSell --> MonitorPrice
    }
    
    state ShortPosition {
        [*] --> MonitorPrice2: ""
        MonitorPrice2 --> CheckProfitTaking2: bid_price < entry_price
        CheckProfitTaking2 --> PlaceTakeProfitBuy: profit >= short_profit_taking_spread
        PlaceTakeProfitBuy --> MonitorPrice2
        
        MonitorPrice2 --> CheckStopLoss2: ask_price > entry_price
        CheckStopLoss2 --> PlaceStopLossBuy: loss >= stop_loss_spread
        PlaceStopLossBuy --> MonitorPrice2
    }
    
    LongPosition --> NoPosition: Position Closed
    ShortPosition --> NoPosition: Position Closed
```

**Sources:** [hummingbot/strategy/perpetual_market_making/perpetual_market_making.py:517-527](), [hummingbot/strategy/perpetual_market_making/perpetual_market_making.py:529-714]()

---

### Profit Taking Logic

The strategy creates profit-taking orders when positions are in profit. In `ONEWAY` mode, it ensures only one position exists.

```mermaid
flowchart TD
    Start["profit_taking_proposal(mode, positions)"] --> CheckMode{"Position Mode?"}
    
    CheckMode -->|ONEWAY| CheckMultiple{"len(positions) > 1?"}
    CheckMultiple -->|Yes| LogError["Log ERROR: Multiple positions<br/>in ONEWAY mode"]
    LogError --> CancelConflicting
    CheckMultiple -->|No| CancelConflicting
    
    CheckMode -->|HEDGE| IteratePositions
    
    CancelConflicting["Cancel unwanted_exit_orders<br/>(orders not in _exit_orders)"] --> IteratePositions
    
    IteratePositions["For each position"] --> CheckProfitable{"Position profitable?"}
    
    CheckProfitable -->|Long: ask > entry| CalcLongTP["take_profit_price =<br/>entry_price * (1 + long_profit_taking_spread)"]
    CheckProfitable -->|Short: bid < entry| CalcShortTP["take_profit_price =<br/>entry_price * (1 - short_profit_taking_spread)"]
    CheckProfitable -->|Not profitable| Skip["Skip position"]
    
    CalcLongTP --> CheckExisting["Check for existing exit order"]
    CalcShortTP --> CheckExisting
    
    CheckExisting -->|Exists with different price/size| CancelOld["Cancel old exit order"]
    CheckExisting -->|No existing order| CreateNew["Add PriceSize to proposal.sells/buys"]
    CancelOld --> CreateNew
    
    CreateNew --> Continue["Continue to next position"]
    Skip --> Continue
    Continue --> Return["Return Proposal"]
```

**Sources:** [hummingbot/strategy/perpetual_market_making/perpetual_market_making.py:529-608]()

---

### Stop Loss Logic

Stop loss orders are placed to limit losses on open positions, using a slippage buffer to ensure execution in volatile markets.

```mermaid
flowchart TD
    Start["stop_loss_proposal(mode, positions)"] --> CheckCooldown{"Check time_between_stop_loss_orders"}
    
    CheckCooldown -->|Too soon| Return["Return None"]
    CheckCooldown -->|OK| IteratePositions["For each position"]
    
    IteratePositions --> CheckLosing{"Position losing?"}
    
    CheckLosing -->|Long: bid < entry| CalcLongSL["stop_loss_price = entry_price *<br/>(1 - stop_loss_spread) *<br/>(1 - stop_loss_slippage_buffer)"]
    CheckLosing -->|Short: ask > entry| CalcShortSL["stop_loss_price = entry_price *<br/>(1 + stop_loss_spread) *<br/>(1 + stop_loss_slippage_buffer)"]
    CheckLosing -->|Not losing| Skip["Skip position"]
    
    CalcLongSL --> CheckPeakMove{"Check if peak moved<br/>beyond threshold"}
    CalcShortSL --> CheckPeakMove
    
    CheckPeakMove -->|Yes: Update stop| CheckExisting["Check for existing stop loss"]
    CheckPeakMove -->|No| Skip
    
    CheckExisting -->|Exists| CheckWaitTime{"current_time ><br/>last_stop_time + wait_time?"}
    CheckExisting -->|None| CreateNew["Add PriceSize to proposal"]
    
    CheckWaitTime -->|Yes| CancelOld["Cancel old stop loss"]
    CheckWaitTime -->|No| Skip
    
    CancelOld --> CreateNew
    CreateNew --> TrackExit["Add to _exit_orders dict"]
    TrackExit --> UpdateTimestamp["Update _next_buy/sell_exit_order_timestamp"]
    UpdateTimestamp --> Continue
    Skip --> Continue["Continue to next position"]
    Continue --> Return2["Return Proposal"]
```

**Sources:** [hummingbot/strategy/perpetual_market_making/perpetual_market_making.py:610-714]()

---

## Position Modes

The strategy supports two position modes as configured in the `perpetual_market_making_config_map`:

### ONEWAY Mode

In `ONEWAY` mode:
- Only one net position exists per trading pair.
- `position.amount > 0` indicates a long position; `position.amount < 0` indicates a short position.
- The strategy logs an error if multiple positions are detected in this mode.
- Conflicting maker orders are automatically cancelled when managing positions.

**Sources:** [hummingbot/strategy/perpetual_market_making/perpetual_market_making.py:90, 540-545](), [hummingbot/strategy/perpetual_market_making/perpetual_market_making_config_map.py:129-135]()

---

### HEDGE Mode

In `HEDGE` mode:
- Long and short positions are tracked separately and can exist simultaneously.
- Each position has its own profit-taking and stop-loss logic.
- The strategy manages the lifecycle of both sides independently.

**Sources:** [hummingbot/strategy/perpetual_market_making/perpetual_market_making.py:90](), [hummingbot/core/data_type/common.py:13]()

---

## Configuration Parameters

### Core Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `derivative` | `ConfigVar` | The name of the derivative connector (e.g., binance_perpetual). |
| `market` | `ConfigVar` | The token trading pair (e.g., BTC-USDT). |
| `leverage` | `int` | Leverage multiplier for positions. |
| `position_mode` | `str` | "One-way" or "Hedge" position mode. |
| `bid_spread` | `Decimal` | Spread for buy orders (% from reference price). |
| `ask_spread` | `Decimal` | Spread for sell orders (% from reference price). |
| `order_amount` | `Decimal` | Size of each order level. |

**Sources:** [hummingbot/strategy/perpetual_market_making/perpetual_market_making_config_map.py:106-149]()

---

### Risk Management Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `long_profit_taking_spread` | `Decimal` | Profit target for long positions (%) |
| `short_profit_taking_spread` | `Decimal` | Profit target for short positions (%) |
| `stop_loss_spread` | `Decimal` | Stop loss trigger distance from entry (%) |
| `time_between_stop_loss_orders` | `float` | Cooldown between stop loss order updates (seconds) |
| `stop_loss_slippage_buffer` | `Decimal` | Additional slippage buffer for stop loss (%) |

**Sources:** [hummingbot/strategy/perpetual_market_making/perpetual_market_making.py:59-63, 132-133]()

---

### Order Management Parameters

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `order_levels` | `int` | Number of order levels per side | `1` |
| `order_level_spread` | `Decimal` | Spread increment between levels (%) | `0` |
| `order_level_amount` | `Decimal` | Size increment between levels | `0` |
| `order_refresh_time` | `float` | How often to refresh orders (seconds) | `30.0` |
| `order_refresh_tolerance_pct` | `Decimal` | Price tolerance before refresh (%) | `0` |
| `filled_order_delay` | `float` | Delay after fill before new orders (seconds) | `60.0` |
| `minimum_spread` | `Decimal` | Minimum spread to maintain (%) | `-100` |

**Sources:** [hummingbot/strategy/perpetual_market_making/perpetual_market_making_config_map.py:150-184]()

---

## Integration with Derivative Connectors

### Connector Requirements

The strategy requires connectors implementing `DerivativeBase`. It uses specialized events and methods for leverage and position management.

```mermaid
flowchart TD
    Strategy["PerpetualMarketMakingStrategy"] --> Connector["DerivativeBase Connector"]
    
    Connector --> Leverage["set_leverage(trading_pair, leverage)"]
    Connector --> PositionMode["set_position_mode(mode)"]
    Connector --> Positions["account_positions: Dict[str, Position]"]
    Connector --> Funding["FUNDING_PAYMENT_COMPLETED event"]
    
    Leverage --> Exchange["Exchange API: Set Leverage"]
    PositionMode --> Exchange2["Exchange API: Set Position Mode"]
    Positions --> Exchange3["Exchange API: Query Positions"]
    Funding --> Exchange4["Exchange API: Funding Payment Events"]
    
    Strategy --> OrderOps["c_buy_with_specific_market()<br/>c_sell_with_specific_market()<br/>with PositionAction"]
    OrderOps --> Connector2["Connector executes<br/>with position_action param"]
```

**Sources:** [hummingbot/strategy/perpetual_market_making/perpetual_market_making.py:11, 451-461](), [hummingbot/strategy/strategy_base.pyx:18, 54-57]()

---

### Position Tracking

The strategy reads positions from the connector's `account_positions` property.

```python
# From hummingbot/strategy/perpetual_market_making/perpetual_market_making.py
@property
def active_positions(self) -> List[Position]:
    return [pos for pos in self._market_info.market.account_positions.values() if pos.trading_pair == self._market_info.trading_pair]
```

Each `Position` object (from `hummingbot.connector.derivative.position`) represents an open contract with attributes like entry price, side, and leverage.

**Sources:** [hummingbot/strategy/perpetual_market_making/perpetual_market_making.py:10, 464](), [hummingbot/connector/derivative/position.py:8-16]()

---

### Order Execution with Position Actions

When placing orders, the strategy specifies `PositionAction.OPEN` or `PositionAction.CLOSE` (from `hummingbot.core.data_type.common`).

```mermaid
flowchart LR
    Strategy["execute_orders_proposal(proposal, action)"] --> Action{"PositionAction?"}
    
    Action -->|OPEN| OpenBuy["c_buy_with_specific_market()<br/>position_action=OPEN"]
    Action -->|OPEN| OpenSell["c_sell_with_specific_market()<br/>position_action=OPEN"]
    
    Action -->|CLOSE| CloseBuy["c_buy_with_specific_market()<br/>position_action=CLOSE"]
    Action -->|CLOSE| CloseSell["c_sell_with_specific_market()<br/>position_action=CLOSE"]
    
    OpenBuy --> Connector["DerivativeBase Connector"]
    OpenSell --> Connector
    CloseBuy --> Connector
    CloseSell --> Connector
    
    Connector --> ExchangeAPI["Exchange API<br/>(with reduceOnly flag if CLOSE)"]
```

- **OPEN**: Creates new position or increases existing position.
- **CLOSE**: Reduces or closes existing position (often mapped to `reduceOnly` on exchanges).

**Sources:** [hummingbot/strategy/perpetual_market_making/perpetual_market_making.py:13, 508, 522, 527](), [hummingbot/strategy/strategy_base.pxd:55, 57]()

---

## Event Handling

### Funding Payment Events

The strategy listens for funding payment events to track costs/earnings from holding positions over funding intervals.

```mermaid
sequenceDiagram
    participant Exchange
    participant Connector as DerivativeBase Connector
    participant Strategy as PerpetualMarketMakingStrategy
    participant StrategyBase
    
    Exchange->>Connector: Funding payment settled
    Connector->>StrategyBase: FundingPaymentCompletedEvent
    StrategyBase->>Strategy: c_did_complete_funding_payment(event)
    Strategy->>Strategy: did_complete_funding_payment(event)
```

**Sources:** [hummingbot/strategy/strategy_base.pyx:46-49, 108, 137](), [hummingbot/strategy/strategy_py_base.pyx:94-98]()

---

### Position Mode Change Events

The strategy verifies that the exchange has correctly set the requested position mode (Hedge vs One-way) before starting market making.

```mermaid
sequenceDiagram
    participant Strategy as PerpetualMarketMakingStrategy
    participant Connector as DerivativeBase
    participant Exchange
    
    Strategy->>Connector: set_position_mode(mode)
    Connector->>Exchange: Set position mode API call
    
    alt Success
        Exchange->>Connector: Position mode changed
        Connector->>Strategy: PositionModeChangeSucceeded event
        Strategy->>Strategy: did_change_position_mode_succeed()
        Note over Strategy: _position_mode_ready = True
    else Failure
        Exchange->>Connector: Error response
        Connector->>Strategy: PositionModeChangeFailed event
        Strategy->>Strategy: did_change_position_mode_fail()
    end
```

**Sources:** [hummingbot/strategy/perpetual_market_making/perpetual_market_making.py:19, 138-139, 451-461](), [hummingbot/strategy/strategy_base.pyx:51-58, 109-110, 138-139](), [hummingbot/strategy/strategy_py_base.pyx:100-110]()

---

## Status Display

The strategy provides formatted status output showing active markets, asset balances, active orders, and current open positions with their unrealized PnL.

**Sources:** [hummingbot/strategy/perpetual_market_making/perpetual_market_making.py:325-446]()

---

# Page: Avellaneda Market Making

# Avellaneda Market Making

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/strategy/__utils__/trailing_indicators/instant_volatility.py](hummingbot/strategy/__utils__/trailing_indicators/instant_volatility.py)
- [hummingbot/strategy/__utils__/trailing_indicators/trading_intensity.pxd](hummingbot/strategy/__utils__/trailing_indicators/trading_intensity.pxd)
- [hummingbot/strategy/__utils__/trailing_indicators/trading_intensity.pyx](hummingbot/strategy/__utils__/trailing_indicators/trading_intensity.pyx)
- [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pxd](hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pxd)
- [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx](hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx)
- [hummingbot/strategy/avellaneda_market_making/start.py](hummingbot/strategy/avellaneda_market_making/start.py)
- [hummingbot/strategy/conditional_execution_state.py](hummingbot/strategy/conditional_execution_state.py)
- [hummingbot/strategy/data_types.py](hummingbot/strategy/data_types.py)
- [hummingbot/strategy/hanging_orders_tracker.py](hummingbot/strategy/hanging_orders_tracker.py)
- [test/hummingbot/client/config/test_config_validators.py](test/hummingbot/client/config/test_config_validators.py)
- [test/hummingbot/strategy/avellaneda_market_making/test_avellaneda_market_making.py](test/hummingbot/strategy/avellaneda_market_making/test_avellaneda_market_making.py)
- [test/hummingbot/strategy/test_conditional_execution_state.py](test/hummingbot/strategy/test_conditional_execution_state.py)
- [test/hummingbot/strategy/test_hanging_orders_tracker.py](test/hummingbot/strategy/test_hanging_orders_tracker.py)
- [test/hummingbot/strategy/utils/trailing_indicators/test_trading_intensity.py](test/hummingbot/strategy/utils/trailing_indicators/test_trading_intensity.py)

</details>



This page documents the Avellaneda Market Making strategy (`AvellanedaMarketMakingStrategy`), its mathematical model, indicator pipeline, proposal lifecycle, and the supporting `HangingOrdersTracker` component. This is a V1 strategy — for the V2 strategy framework see [2.5](). For configuration persistence and the CLI config system see [2.3](). For the base strategy execution model (`StrategyBase`, tick loop) see [2.4]().

---

## Overview

The strategy is an implementation of the Avellaneda-Stoikov (2008) stochastic-control market making model. Rather than quoting a fixed spread, it continuously adjusts its bid and ask prices using two real-time market observables:

- **Volatility** (`σ`) — measured by `InstantVolatilityIndicator` [hummingbot/strategy/__utils__/trailing_indicators/instant_volatility.py:1-21]()
- **Order-flow intensity and depth** (`α`, `κ`) — measured by `TradingIntensityIndicator` [hummingbot/strategy/__utils__/trailing_indicators/trading_intensity.pyx:28-30]()

Combined with the operator-configured **risk factor** (`γ`), these produce a **reservation price** and an **optimal spread** on every tick.

The main strategy class is `AvellanedaMarketMakingStrategy` defined in [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:60-64]().

---

## Mathematical Model

### Reservation Price

The reservation price shifts the mid price toward the operator's inventory target:

```
r = mid_price − q · γ · σ · T
```

| Symbol | Meaning | Code name |
|--------|---------|-----------|
| `mid_price` | Current order book mid price | `price` |
| `q` | Relative inventory displacement from target | `q` |
| `γ` | Risk aversion factor | `self.gamma` / `risk_factor` |
| `σ` | Absolute price volatility (std dev between ticks) | `vol` |
| `T` | Fraction of time remaining in trading window | `time_left_fraction` |

`q` is computed as `(base_balance − q_target) / total_inventory_in_base`, making it dimensionless and scale-invariant across asset prices [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:713-736]().

### Optimal Spread

```
spread* = γ · σ · T + (2/γ) · ln(1 + γ/κ)
```

The second term incorporates `κ`, the order book depth factor — a deep book produces a smaller spread.

### Final Quotes

```
optimal_ask = max(r + spread*/2,  mid_price + min_spread/2)
optimal_bid = min(r − spread*/2,  mid_price − min_spread/2)
```

The implementation is in `c_calculate_reservation_price_and_optimal_spread` at [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:713-777]().

> **Infinite timeframe note**: When no end time is configured, `time_left_fraction` is fixed to `1` rather than computed from wall-clock time. See [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:738-746]().

---

## Class and Module Structure

**Class and module structure**

```mermaid
graph TD
    StrategyBase["StrategyBase\n(strategy_base.pyx)"]
    AMM["AvellanedaMarketMakingStrategy\n(avellaneda_market_making.pyx)"]
    IVI["InstantVolatilityIndicator\n(instant_volatility.py)"]
    TII["TradingIntensityIndicator\n(trading_intensity.pyx)"]
    HOT["HangingOrdersTracker\n(hanging_orders_tracker.py)"]
    OT["OrderTracker\n(_sb_order_tracker)"]
    PD["OrderBookAssetPriceDelegate\n(_price_delegate)"]
    CM["AvellanedaMarketMakingConfigMap\n(config_map_pydantic)"]
    ES["ExecutionState\n(RunAlwaysExecutionState\nor RunInTimeConditionalExecutionState)"]

    AMM -->|"extends"| StrategyBase
    AMM -->|"_avg_vol"| IVI
    AMM -->|"_trading_intensity"| TII
    AMM -->|"_hanging_orders_tracker"| HOT
    AMM -->|"_sb_order_tracker"| OT
    AMM -->|"_price_delegate"| PD
    AMM -->|"_config_map"| CM
    AMM -->|"_execution_state"| ES
```

Sources: [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:60-130](), [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pxd:8-55]()

---

## Indicators

### InstantVolatilityIndicator

**File**: [hummingbot/strategy/__utils__/trailing_indicators/instant_volatility.py:1-21]()

Computes volatility based on price changes between consecutive samples:

```
σ = sqrt( Σ(Δprice_i)² / N )
```

- Result is in **absolute price units**, not percentage — this is important because the Avellaneda formula subtracts it from the mid price.
- Controlled by `volatility_buffer_size` (config) which sets `sampling_length`.
- Fed on each tick via `self._avg_vol.add_sample(price)` in `c_collect_market_variables` [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:670-705]().

### TradingIntensityIndicator

**File**: [hummingbot/strategy/__utils__/trailing_indicators/trading_intensity.pyx:28-166]()

Models the rate at which market orders arrive as a function of price distance from mid:

```
λ(δ) = α · exp(−κ · δ)
```

| Parameter | Meaning | Property |
|-----------|---------|----------|
| `α` (alpha) | Arrival rate at mid price (order book intensity factor) | `_alpha` |
| `κ` (kappa) | Exponential decay with price distance (order book depth factor) | `_kappa` |

**How it works:**

1. A `TradesForwarder` (`EventListener`) subscribes to `OrderBookEvent.TradeEvent` on the live order book [hummingbot/strategy/__utils__/trailing_indicators/trading_intensity.pyx:35-37]().
2. On each call to `c_calculate(timestamp)`, each buffered trade is assigned a `price_level = |trade_price - mid_price|` relative to the mid price at the time of the trade [hummingbot/strategy/__utils__/trailing_indicators/trading_intensity.pyx:81-118]().
3. Samples are bucketed by timestamp, keeping a rolling window of `sampling_length` ticks.
4. When the buffer is full, `c_estimate_intensity` fits the `α·exp(-κ·δ)` curve using `scipy.optimize.curve_fit` with the `dogbox` method [hummingbot/strategy/__utils__/trailing_indicators/trading_intensity.pyx:126-166]().

```mermaid
sequenceDiagram
    participant OB as "OrderBook"
    participant TF as "TradesForwarder"
    participant TII as "TradingIntensityIndicator"
    participant AMM as "AvellanedaMarketMakingStrategy"

    OB->>TF: "OrderBookEvent.TradeEvent"
    TF->>TII: "c_register_trade(trade)"
    Note over TII: "Appends to _current_trade_sample"
    AMM->>TII: "c_calculate(timestamp)"
    Note over TII: "Assigns price_level per trade\nBuckets into _trade_samples\nIf buffer full: c_estimate_intensity()"
    TII-->>AMM: "current_value → (alpha, kappa)"
```

Sources: [hummingbot/strategy/__utils__/trailing_indicators/trading_intensity.pyx:81-166]()

---

## Tick Execution Flow

On every clock tick, `c_tick` orchestrates the strategy lifecycle.

**Per-tick execution flow**

```mermaid
flowchart TD
    A["c_tick(timestamp)"]
    B["update_from_config_map()"]
    C["c_collect_market_variables(timestamp)\n_avg_vol.add_sample(price)\n_trading_intensity.calculate(timestamp)"]
    D{"c_is_algorithm_ready()\n_avg_vol.is_sampling_buffer_full\n_trading_intensity.is_sampling_buffer_full"}
    E["c_measure_order_book_liquidity()\n_alpha, _kappa = trading_intensity.current_value"]
    F["_hanging_orders_tracker.process_tick()"]
    G["c_cancel_active_orders_on_max_age_limit()"]
    H["_execution_state.process_tick(timestamp, self)"]
    I["process_tick(timestamp)"]

    A --> B --> C --> D
    D -->|"No"| WAIT["Log countdown, wait"]
    D -->|"Yes"| E --> F --> G --> H --> I
```

Inside `process_tick` (called by the execution state [hummingbot/strategy/conditional_execution_state.py:38]()):

```mermaid
flowchart TD
    PT["process_tick(timestamp)"]
    CALC["c_calculate_reservation_price_and_optimal_spread()"]
    CHECK{"_optimal_bid > 0\nand _optimal_ask > 0"}
    PROP["c_create_base_proposal()\n→ Proposal(buys, sells)"]
    ETA["c_apply_order_amount_eta_transformation(proposal)"]
    PRICE["c_apply_order_price_modifiers(proposal)\n(order optimization + tx costs)"]
    BUDGET["c_apply_budget_constraint(proposal)"]
    CANCEL["c_cancel_active_orders(proposal)"]
    CREATE["c_execute_orders_proposal(proposal)"]

    PT --> CALC --> CHECK
    CHECK -->|"Yes"| PROP --> ETA --> PRICE --> BUDGET --> CANCEL
    CANCEL --> CREATE
    CHECK -->|"No"| PT
```

Sources: [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:593-668](), [hummingbot/strategy/conditional_execution_state.py:53-120]()

---

## Proposal Pipeline

The `Proposal` object (from [hummingbot/strategy/data_types.py:43-50]()) holds two lists of `PriceSize` entries — one for buys, one for sells.

### Proposal Creation

`c_create_base_proposal` delegates to one of:

| Condition | Method called |
|-----------|--------------|
| `order_override` is set | `_create_proposal_based_on_order_override` |
| `order_levels > 0` | `_create_proposal_based_on_order_levels` |
| Default | `_create_basic_proposal` |

- `_create_basic_proposal` uses `_optimal_bid` and `_optimal_ask` directly [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:878-886]().
- `_create_proposal_based_on_order_levels` generates `order_levels` pairs, spacing them by `level_distances` percent of `_optimal_spread / 2` [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:846-876]().

### Order Amount Shape Factor (η)

`c_apply_order_amount_eta_transformation` scales order sizes using `eta` (`order_amount_shape_factor`). This reduces order size at further price levels, concentrating volume near the reservation price [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:933-946]().

### Price Modifiers

`c_apply_order_price_modifiers` applies two optional adjustments in sequence:

1. **Order optimization** (`c_apply_order_optimization`): Moves bid/ask prices toward the best bid/ask on the order book if doing so doesn't worsen P&L (controlled by `order_optimization_enabled`) [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:980-1011]().
2. **Transaction costs** (`c_apply_add_transaction_costs`): Widens the spread to account for exchange fees (controlled by `add_transaction_costs`) [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:1013-1033]().

### Budget Constraint

`c_apply_budget_constraint` removes orders that exceed available balances for base or quote assets [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:948-978]().

### Order Refresh

Orders are cancelled and resubmitted based on:

- **`order_refresh_time`**: A timer (`_cancel_timestamp`) forces cancellation after this many seconds [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:1051-1065]().
- **`order_refresh_tolerance_pct`**: If the proposed prices are within this tolerance of existing live prices, orders are not refreshed (avoiding unnecessary churn) [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:1035-1049]().
- **`max_order_age`**: Any active order older than this is cancelled, even if within tolerance [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:1083-1093]().

---

## Inventory Management

The strategy computes `q`, the normalized inventory displacement:

```python
q = (base_balance - q_target) / total_inventory_in_base
```

Where `q_target` is calculated as:

```
q_target = (total_portfolio_value_in_quote * inventory_target_base_pct) / mid_price
```

When `q > 0` (holding more base than target), the reservation price shifts **below** mid, making the ask cheaper to encourage sells. When `q < 0`, the reservation price shifts above mid, encouraging buys [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:782-829]().

The `inventory_target_base_pct` parameter (0–100%) defines the desired fraction of portfolio value held in the base asset.

---

## Execution Timeframe Modes

The strategy supports three scheduling modes, selected via `execution_timeframe_mode` in the config:

| Config model | Execution state | Behaviour |
|---|---|---|
| `InfiniteModel` | `RunAlwaysExecutionState` | Runs continuously; `time_left_fraction = 1` |
| `FromDateToDateModel` | `RunInTimeConditionalExecutionState` | Active between two absolute datetimes |
| `DailyBetweenTimesModel` | `RunInTimeConditionalExecutionState` | Active between two times of day, every day |

`time_left_fraction = time_left / closing_time` is passed into the reservation price formula [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:738-746](). Outside the active window, existing orders are cancelled but no new ones are placed [hummingbot/strategy/conditional_execution_state.py:98]().

Execution mode is parsed in `get_config_map_execution_mode` [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:357-383]().

---

## HangingOrdersTracker

**File**: [hummingbot/strategy/hanging_orders_tracker.py:44-379]()

When one side of a bid/ask pair fills before the other is cancelled, the surviving order is converted into a **hanging order** rather than being discarded [hummingbot/strategy/hanging_orders_tracker.py:22-43]().

### Lifecycle

```mermaid
stateDiagram-v2
    [*] --> "Active (normal order)"
    "Active (normal order)" --> "Hanging" : "Partner side fills\n_add_hanging_orders_based_on_partially_executed_pairs"
    "Hanging" --> "Cancelled" : "Price drifts > hanging_orders_cancel_pct\nremove_orders_far_from_price()"
    "Hanging" --> "Renewing" : "Order age > max_order_age\nrenew_hanging_orders_past_max_order_age()"
    "Renewing" --> "Hanging" : "Cancel confirmed → new order placed\n_process_cancel_as_part_of_renew()"
    "Hanging" --> "Completed" : "Order fills\n_did_complete_hanging_order()"
    "Cancelled" --> [*]
    "Completed" --> [*]
```

### Event Subscriptions

`HangingOrdersTracker` registers market event listeners on start [hummingbot/strategy/hanging_orders_tracker.py:86-91]():

| Event | Handler |
|---|---|
| `MarketEvent.OrderCancelled` | `_did_cancel_order` [hummingbot/strategy/hanging_orders_tracker.py:98-115]() |
| `MarketEvent.BuyOrderCompleted` | `_did_complete_buy_order` [hummingbot/strategy/hanging_orders_tracker.py:117-121]() |
| `MarketEvent.SellOrderCompleted` | `_did_complete_sell_order` [hummingbot/strategy/hanging_orders_tracker.py:123-127]() |

### process_tick

Called on every strategy tick [hummingbot/strategy/hanging_orders_tracker.py:160-179]():

1. `remove_orders_far_from_price()` — cancels any hanging order whose distance from current price exceeds `hanging_orders_cancel_pct` [hummingbot/strategy/hanging_orders_tracker.py:181-200]().
2. `renew_hanging_orders_past_max_order_age()` — cancels orders older than `max_order_age` and re-creates them at the same price once the cancellation is confirmed [hummingbot/strategy/hanging_orders_tracker.py:202-224]().

Sources: [hummingbot/strategy/hanging_orders_tracker.py:44-379](), [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:385-403]()

---

## Configuration Reference

Configuration is managed by `AvellanedaMarketMakingConfigMap` (pydantic model). Key parameters accessed via properties:

| Parameter | Property | Description |
|---|---|---|
| `risk_factor` | `gamma` | Risk aversion γ. |
| `order_amount` | `order_amount` | Base order size [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:168-170](). |
| `inventory_target_base_pct` | `inventory_target_base` | Target % of portfolio in base asset [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:172-177](). |
| `min_spread` | `min_spread` | Floor spread as % of mid price [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:136-137](). |
| `order_refresh_time` | `order_refresh_time` | Seconds between order refreshes [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:188-190](). |
| `order_refresh_tolerance_pct` | `order_refresh_tolerance` | % tolerance to skip unnecessary refreshes [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:164-166](). |
| `order_optimization_enabled` | `order_optimization_enabled` | Shift orders toward BBO [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:184-186](). |

Sources: [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:135-220]()

---

## Startup

Strategy initialization is performed in [hummingbot/strategy/avellaneda_market_making/start.py:12-43]():

1. Reads `exchange` and `market` from the config map.
2. Calls `initialize_markets` to connect the exchange [hummingbot/strategy/avellaneda_market_making/start.py:22]().
3. Constructs a `MarketTradingPairTuple`.
4. Creates `AvellanedaMarketMakingStrategy()` and calls `init_params` [hummingbot/strategy/avellaneda_market_making/start.py:33-40]().

`init_params` ([hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:73-131]()) sets up:
- `_sb_order_tracker` (`OrderTracker`)
- `_price_delegate` (`OrderBookAssetPriceDelegate`)
- `_hanging_orders_tracker` (`HangingOrdersTracker`)

The strategy will not place orders until both indicator buffers are fully populated (`c_is_algorithm_ready`) [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:441-450]().

Sources: [hummingbot/strategy/avellaneda_market_making/avellaneda_market_making.pyx:405-436](), [hummingbot/strategy/avellaneda_market_making/start.py:12-43]()

---

# Page: AMM Arbitrage

# AMM Arbitrage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/client/command/gateway_token_command.py](hummingbot/client/command/gateway_token_command.py)
- [hummingbot/client/config/trade_fee_schema_loader.py](hummingbot/client/config/trade_fee_schema_loader.py)
- [hummingbot/connector/budget_checker.py](hummingbot/connector/budget_checker.py)
- [hummingbot/connector/derivative/perpetual_budget_checker.py](hummingbot/connector/derivative/perpetual_budget_checker.py)
- [hummingbot/connector/gateway/common_types.py](hummingbot/connector/gateway/common_types.py)
- [hummingbot/core/data_type/order_candidate.py](hummingbot/core/data_type/order_candidate.py)
- [hummingbot/core/data_type/trade.py](hummingbot/core/data_type/trade.py)
- [hummingbot/core/data_type/trade_fee.py](hummingbot/core/data_type/trade_fee.py)
- [hummingbot/core/utils/fixed_rate_source.py](hummingbot/core/utils/fixed_rate_source.py)
- [hummingbot/strategy/amm_arb/amm_arb.py](hummingbot/strategy/amm_arb/amm_arb.py)
- [hummingbot/strategy/amm_arb/amm_arb_config_map.py](hummingbot/strategy/amm_arb/amm_arb_config_map.py)
- [hummingbot/strategy/amm_arb/data_types.py](hummingbot/strategy/amm_arb/data_types.py)
- [hummingbot/strategy/amm_arb/start.py](hummingbot/strategy/amm_arb/start.py)
- [hummingbot/strategy/amm_arb/utils.py](hummingbot/strategy/amm_arb/utils.py)
- [hummingbot/templates/conf_amm_arb_strategy_TEMPLATE.yml](hummingbot/templates/conf_amm_arb_strategy_TEMPLATE.yml)
- [test/hummingbot/connector/derivative/test_perpetual_budget_checker.py](test/hummingbot/connector/derivative/test_perpetual_budget_checker.py)
- [test/hummingbot/connector/test_budget_checker.py](test/hummingbot/connector/test_budget_checker.py)
- [test/hummingbot/core/data_type/test_trade_fee.py](test/hummingbot/core/data_type/test_trade_fee.py)
- [test/hummingbot/core/utils/test_fixed_rate_source.py](test/hummingbot/core/utils/test_fixed_rate_source.py)
- [test/hummingbot/strategy/amm_arb/test_data_types.py](test/hummingbot/strategy/amm_arb/test_data_types.py)

</details>



This page documents the `amm_arb` strategy: its data model, profit calculation, order lifecycle, budget enforcement, and rate source configuration. It covers only the V1-style strategy found under `hummingbot/strategy/amm_arb/`. For information about Gateway connectors that this strategy uses to reach DEX/AMM markets, see [Gateway Connectors](#5.2). For the V1 strategy framework that `AmmArbStrategy` inherits from, see [Strategy Framework](#2.4).

---

## Purpose

`AmmArbStrategy` exploits price discrepancies between two markets by simultaneously (or sequentially) placing taker orders on both sides: a buy on the cheaper market and a sell on the more expensive market. Either or both markets can be a CEX spot connector, a Gateway AMM connector, or a CLOB connector. [hummingbot/strategy/amm_arb/amm_arb.py:37-41]()

The strategy evaluates both directions of the trade on every tick. It only executes when the estimated profit — after accounting for trading fees and optional network gas costs — exceeds a configured minimum threshold. [hummingbot/strategy/amm_arb/amm_arb.py:173-230]()

---

## File Layout

| File | Purpose |
|---|---|
| `hummingbot/strategy/amm_arb/amm_arb.py` | `AmmArbStrategy` class — tick loop, proposal filtering, order submission |
| `hummingbot/strategy/amm_arb/data_types.py` | `ArbProposalSide`, `ArbProposal` — data model and `profit_pct` logic |
| `hummingbot/strategy/amm_arb/utils.py` | `create_arb_proposals` — async price fetching and proposal construction |
| `hummingbot/strategy/amm_arb/amm_arb_config_map.py` | `amm_arb_config_map` — V1 config key definitions |
| `hummingbot/strategy/amm_arb/start.py` | `start()` — wires connectors, rate source, and strategy instance |
| `hummingbot/templates/conf_amm_arb_strategy_TEMPLATE.yml` | YAML config file template |
| `hummingbot/core/utils/fixed_rate_source.py` | `FixedRateSource` — static rate alternative to `RateOracle` |
| `hummingbot/connector/budget_checker.py` | `BudgetChecker` — logic for adjusting order sizes based on balances |

---

## Core Data Types

### `ArbProposalSide`

Defined in [hummingbot/strategy/amm_arb/data_types.py:21-51](), `ArbProposalSide` is a `@dataclass` representing one leg of an arbitrage trade.

| Field | Type | Description |
|---|---|---|
| `market_info` | `MarketTradingPairTuple` | The connector and trading pair for this leg |
| `is_buy` | `bool` | Whether this leg is a buy or sell |
| `quote_price` | `Decimal` | Price used for profit calculation (from `get_quote_price`) |
| `order_price` | `Decimal` | Price used for order submission (from `get_order_price`) |
| `amount` | `Decimal` | Order size in base asset |
| `extra_flat_fees` | `List[TokenAmount]` | Additional flat fees (e.g. network gas fees) |
| `completed_event` | `asyncio.Event` | Set when the order completes |
| `failed_event` | `asyncio.Event` | Set if the order fails |

### `ArbProposal`

Defined in [hummingbot/strategy/amm_arb/data_types.py:54-170](), `ArbProposal` groups exactly two `ArbProposalSide` instances that must be on opposite sides (one buy, one sell). Construction raises an exception if both sides are the same direction. [hummingbot/strategy/amm_arb/data_types.py:67-68]()

**Diagram: Data type relationships**

```mermaid
classDiagram
    class ArbProposal {
        +first_side: ArbProposalSide
        +second_side: ArbProposalSide
        +has_failed_orders: bool
        +profit_pct(rate_source, account_for_fee) Decimal
        +copy() ArbProposal
    }
    class ArbProposalSide {
        +market_info: MarketTradingPairTuple
        +is_buy: bool
        +quote_price: Decimal
        +order_price: Decimal
        +amount: Decimal
        +extra_flat_fees: List
        +completed_event: asyncio.Event
        +failed_event: asyncio.Event
        +set_completed()
        +set_failed()
    }
    class MarketTradingPairTuple {
        +market: ConnectorBase
        +trading_pair: str
        +base_asset: str
        +quote_asset: str
    }
    ArbProposal "1" --> "2" ArbProposalSide : "first_side / second_side"
    ArbProposalSide --> MarketTradingPairTuple : "market_info"
```

Sources: [hummingbot/strategy/amm_arb/data_types.py:21-170](), [hummingbot/strategy/market_trading_pair_tuple.py:1-20]()

---

## Proposal Construction

`create_arb_proposals` in [hummingbot/strategy/amm_arb/utils.py:18-66]() is the async function that fetches prices from both connectors and builds the candidate proposals.

It evaluates **both** trade directions in a single call:
- Direction 1: buy on `market_info_1`, sell on `market_info_2`
- Direction 2: sell on `market_info_1`, buy on `market_info_2`

For each direction it calls `get_quote_price` (for profit math) and `get_order_price` (for the actual order) on each connector concurrently via `safe_gather`. [hummingbot/strategy/amm_arb/utils.py:31-38](). If any price returns `None` the direction is skipped. [hummingbot/strategy/amm_arb/utils.py:44-45]()

**Diagram: `create_arb_proposals` data flow**

```mermaid
flowchart TD
    A["create_arb_proposals(market_info_1, market_info_2, ...)"] --> B["safe_gather: fetch prices for BUY direction"]
    A --> C["safe_gather: fetch prices for SELL direction"]
    B --> D["market_1.get_quote_price(is_buy=True)\nmarket_1.get_order_price(is_buy=True)\nmarket_2.get_quote_price(is_buy=False)\nmarket_2.get_order_price(is_buy=False)"]
    C --> E["market_1.get_quote_price(is_buy=False)\nmarket_1.get_order_price(is_buy=False)\nmarket_2.get_quote_price(is_buy=True)\nmarket_2.get_order_price(is_buy=True)"]
    D --> F["ArbProposalSide(market_1, is_buy=True, ...)"]
    D --> G["ArbProposalSide(market_2, is_buy=False, ...)"]
    E --> H["ArbProposalSide(market_1, is_buy=False, ...)"]
    E --> I["ArbProposalSide(market_2, is_buy=True, ...)"]
    F --> J["ArbProposal(first_side, second_side)"]
    G --> J
    H --> K["ArbProposal(first_side, second_side)"]
    I --> K
    J --> L["Return List[ArbProposal]"]
    K --> L
```

Sources: [hummingbot/strategy/amm_arb/utils.py:18-66]()

---

## Profit Calculation

`ArbProposal.profit_pct` ([hummingbot/strategy/amm_arb/data_types.py:76-154]()) returns the estimated percentage profit of an arbitrage round-trip.

### Fee Accounting

When `account_for_fee=True`, trade fees are computed via `build_trade_fee`. [hummingbot/strategy/amm_arb/data_types.py:102-123](). The fee for each side is then converted to the buy-side quote currency using `TradeFeeBase.fee_amount_in_token`. [hummingbot/strategy/amm_arb/data_types.py:124-137]()

```
buy_fee_amount  = buy_trade_fee.fee_amount_in_token(..., token=buy_quote_asset)
sell_fee_amount = sell_trade_fee.fee_amount_in_token(..., token=sell_quote_asset)

buy_spent_net   = (buy_side.amount × buy_side.quote_price)  + buy_fee_amount
sell_gained_net = (sell_side.amount × sell_side.quote_price) − sell_fee_amount

profit_pct = (sell_gained_net × sell_quote_to_buy_quote_rate − buy_spent_net) / buy_spent_net
```

`extra_flat_fees` on each `ArbProposalSide` are forwarded to `build_trade_fee` as additional flat-fee entries. [hummingbot/strategy/amm_arb/data_types.py:111, 122](). This is how network gas costs from Gateway connectors enter the profit calculation.

Sources: [hummingbot/strategy/amm_arb/data_types.py:76-154](), [hummingbot/core/data_type/trade_fee.py:124-137]()

---

## Rate Sources

The strategy accepts a `rate_source` parameter that must implement `get_pair_rate(pair: str) -> Decimal`.

| Class | Module | Behavior |
|---|---|---|
| `RateOracle` | `hummingbot/core/rate_oracle/rate_oracle.py` | Fetches live rates from an external oracle (e.g. CoinGecko). [hummingbot/core/rate_oracle/rate_oracle.py:23]() |
| `FixedRateSource` | `hummingbot/core/utils/fixed_rate_source.py` | Holds a static dictionary of rates added via `add_rate(pair, rate)`. [hummingbot/core/utils/fixed_rate_source.py:14]() |

In `start.py` ([hummingbot/strategy/amm_arb/start.py:42-53]()):
- When `rate_oracle_enabled=True`: `RateOracle.get_instance()` is used.
- When `rate_oracle_enabled=False`: a `FixedRateSource` is populated with `quote_conversion_rate` and `gas_price`.

Sources: [hummingbot/strategy/amm_arb/start.py:42-53](), [hummingbot/core/utils/fixed_rate_source.py:5-20]()

---

## Budget Integration

The `BudgetChecker` class ([hummingbot/connector/budget_checker.py:13]()) is used to ensure the bot does not attempt to place orders exceeding available balances.

- **Order Adjustment**: `adjust_candidate` fills in collateral requirements and adjusts the order amount if assets are insufficient. [hummingbot/connector/budget_checker.py:82-105]()
- **Collateral Locking**: `adjust_candidate_and_lock_available_collateral` locks in the collateral amount needed for an order so it is unavailable for subsequent candidate checks in the same tick. [hummingbot/connector/budget_checker.py:60-80]()

Sources: [hummingbot/connector/budget_checker.py:13-157]()

---

## Strategy Tick Loop

`AmmArbStrategy` extends `StrategyPyBase` ([hummingbot/strategy/amm_arb/amm_arb.py:36]()). The tick loop runs every second.

**Diagram: Main execution flow per tick**

```mermaid
flowchart TD
    T["tick(timestamp)"] --> R{"all_markets_ready?"}
    R -- "No" --> W["Log warning, return"]
    R -- "Yes" --> N{"ready_for_new_arb_trades()?"}
    N -- "No" --> SKIP["Skip this tick"]
    N -- "Yes" --> M["safe_ensure_future(main())"]

    M --> CP["create_arb_proposals(...)"]
    CP --> FILTER["Filter: profit_pct >= min_profitability"]
    FILTER -- "None profitable" --> LOG["Log 'No arbitrage opportunity'"]
    FILTER -- "At least one" --> SLIP["apply_slippage_buffers(proposals)"]
    SLIP --> BUDG["apply_budget_constraint(proposals)"]
    BUDG --> EXEC["execute_arb_proposals(proposals)"]
```

Sources: [hummingbot/strategy/amm_arb/amm_arb.py:173-230]()

---

## Order Execution

`execute_arb_proposals` ([hummingbot/strategy/amm_arb/amm_arb.py:289-329]()) submits orders.

- **Concurrent Submission**: If `concurrent_orders_submission=True`, both sides are submitted without waiting. [hummingbot/strategy/amm_arb/amm_arb.py:298-301]()
- **Sequential Submission**: If `False`, it uses `prioritize_evm_exchanges` to submit the EVM/Gateway order first. [hummingbot/strategy/amm_arb/amm_arb.py:304](). It awaits `arb_side.completed_event` before placing the second leg. [hummingbot/strategy/amm_arb/amm_arb.py:310]()

Sources: [hummingbot/strategy/amm_arb/amm_arb.py:289-329]()

---

# Page: V2 Controllers and Scripts

# V2 Controllers and Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controllers/directional_trading/ai_livestream.py](controllers/directional_trading/ai_livestream.py)
- [controllers/directional_trading/bollinger_v1.py](controllers/directional_trading/bollinger_v1.py)
- [controllers/directional_trading/bollinger_v2.py](controllers/directional_trading/bollinger_v2.py)
- [controllers/directional_trading/bollingrid.py](controllers/directional_trading/bollingrid.py)
- [controllers/directional_trading/dman_v3.py](controllers/directional_trading/dman_v3.py)
- [controllers/directional_trading/macd_bb_v1.py](controllers/directional_trading/macd_bb_v1.py)
- [controllers/directional_trading/supertrend_v1.py](controllers/directional_trading/supertrend_v1.py)
- [controllers/generic/__init__.py](controllers/generic/__init__.py)
- [controllers/generic/arbitrage_controller.py](controllers/generic/arbitrage_controller.py)
- [controllers/generic/examples/__init__.py](controllers/generic/examples/__init__.py)
- [controllers/generic/examples/buy_three_times_example.py](controllers/generic/examples/buy_three_times_example.py)
- [controllers/generic/examples/candles_data_controller.py](controllers/generic/examples/candles_data_controller.py)
- [controllers/generic/examples/full_trading_example.py](controllers/generic/examples/full_trading_example.py)
- [controllers/generic/examples/liquidations_monitor_controller.py](controllers/generic/examples/liquidations_monitor_controller.py)
- [controllers/generic/examples/market_status_controller.py](controllers/generic/examples/market_status_controller.py)
- [controllers/generic/examples/price_monitor_controller.py](controllers/generic/examples/price_monitor_controller.py)
- [controllers/generic/grid_strike.py](controllers/generic/grid_strike.py)
- [controllers/generic/hedge_asset.py](controllers/generic/hedge_asset.py)
- [controllers/generic/lp_rebalancer/README.md](controllers/generic/lp_rebalancer/README.md)
- [controllers/generic/lp_rebalancer/lp_rebalancer.py](controllers/generic/lp_rebalancer/lp_rebalancer.py)
- [controllers/generic/multi_grid_strike.py](controllers/generic/multi_grid_strike.py)
- [controllers/generic/pmm_mister.py](controllers/generic/pmm_mister.py)
- [controllers/generic/pmm_v1.py](controllers/generic/pmm_v1.py)
- [controllers/generic/quantum_grid_allocator.py](controllers/generic/quantum_grid_allocator.py)
- [controllers/generic/stat_arb.py](controllers/generic/stat_arb.py)
- [controllers/generic/xemm_multiple_levels.py](controllers/generic/xemm_multiple_levels.py)
- [controllers/market_making/dman_maker_v2.py](controllers/market_making/dman_maker_v2.py)
- [controllers/market_making/pmm_dynamic.py](controllers/market_making/pmm_dynamic.py)
- [controllers/market_making/pmm_simple.py](controllers/market_making/pmm_simple.py)
- [hummingbot/core/data_type/common.py](hummingbot/core/data_type/common.py)
- [hummingbot/strategy/strategy_v2_base.py](hummingbot/strategy/strategy_v2_base.py)
- [hummingbot/strategy_v2/controllers/controller_base.py](hummingbot/strategy_v2/controllers/controller_base.py)
- [hummingbot/strategy_v2/controllers/directional_trading_controller_base.py](hummingbot/strategy_v2/controllers/directional_trading_controller_base.py)
- [hummingbot/strategy_v2/controllers/market_making_controller_base.py](hummingbot/strategy_v2/controllers/market_making_controller_base.py)
- [hummingbot/strategy_v2/executors/data_types.py](hummingbot/strategy_v2/executors/data_types.py)
- [hummingbot/strategy_v2/executors/executor_orchestrator.py](hummingbot/strategy_v2/executors/executor_orchestrator.py)
- [hummingbot/strategy_v2/executors/gateway_utils.py](hummingbot/strategy_v2/executors/gateway_utils.py)
- [hummingbot/strategy_v2/executors/lp_executor/data_types.py](hummingbot/strategy_v2/executors/lp_executor/data_types.py)
- [hummingbot/strategy_v2/executors/lp_executor/lp_executor.py](hummingbot/strategy_v2/executors/lp_executor/lp_executor.py)
- [hummingbot/strategy_v2/models/executors_info.py](hummingbot/strategy_v2/models/executors_info.py)
- [hummingbot/strategy_v2/utils/common.py](hummingbot/strategy_v2/utils/common.py)
- [scripts/amm_data_feed_example.py](scripts/amm_data_feed_example.py)
- [scripts/download_order_book_and_trades.py](scripts/download_order_book_and_trades.py)
- [scripts/simple_pmm.py](scripts/simple_pmm.py)
- [scripts/simple_vwap.py](scripts/simple_vwap.py)
- [scripts/simple_xemm.py](scripts/simple_xemm.py)
- [scripts/v2_funding_rate_arb.py](scripts/v2_funding_rate_arb.py)
- [scripts/v2_with_controllers.py](scripts/v2_with_controllers.py)
- [scripts/xrpl_arb_example.py](scripts/xrpl_arb_example.py)
- [scripts/xrpl_liquidity_example.py](scripts/xrpl_liquidity_example.py)
- [test/hummingbot/connector/test_markets_recorder.py](test/hummingbot/connector/test_markets_recorder.py)
- [test/hummingbot/core/data_type/test_common.py](test/hummingbot/core/data_type/test_common.py)
- [test/hummingbot/model/test_range_position_update.py](test/hummingbot/model/test_range_position_update.py)
- [test/hummingbot/strategy/test_strategy_v2_base.py](test/hummingbot/strategy/test_strategy_v2_base.py)
- [test/hummingbot/strategy_v2/controllers/test_controller_base.py](test/hummingbot/strategy_v2/controllers/test_controller_base.py)
- [test/hummingbot/strategy_v2/controllers/test_directional_trading_controller_base.py](test/hummingbot/strategy_v2/controllers/test_directional_trading_controller_base.py)
- [test/hummingbot/strategy_v2/controllers/test_market_making_controller_base.py](test/hummingbot/strategy_v2/controllers/test_market_making_controller_base.py)
- [test/hummingbot/strategy_v2/executors/lp_executor/test_data_types.py](test/hummingbot/strategy_v2/executors/lp_executor/test_data_types.py)
- [test/hummingbot/strategy_v2/executors/lp_executor/test_lp_executor.py](test/hummingbot/strategy_v2/executors/lp_executor/test_lp_executor.py)
- [test/hummingbot/strategy_v2/executors/test_executor_orchestrator.py](test/hummingbot/strategy_v2/executors/test_executor_orchestrator.py)
- [test/hummingbot/strategy_v2/executors/test_gateway_utils.py](test/hummingbot/strategy_v2/executors/test_gateway_utils.py)

</details>



The V2 Strategy Framework introduces a decoupled architecture where the trading logic (Controllers) is separated from the order execution (Executors) and the application orchestration (Scripts). This design allows for modular, reusable components that can be backtested and deployed consistently across different exchanges.

## Overview

In Strategy V2, the `StrategyV2Base` class acts as the central orchestrator. It manages one or more `ControllerBase` instances, which analyze market data and propose `ExecutorAction` objects. These actions are then processed by the `ExecutorOrchestrator` to manage the lifecycle of various executors (e.g., `PositionExecutor`, `LPExecutor`).

### System Component Relationship

The following diagram illustrates how Scripts, Controllers, and Executors interact within the `StrategyV2Base` framework.

**V2 Strategy Entity Map**
```mermaid
graph TD
    subgraph "Script Layer"
        A["V2WithControllers (scripts/v2_with_controllers.py)"]
    end

    subgraph "Strategy Core"
        B["StrategyV2Base (hummingbot/strategy/strategy_v2_base.py)"]
        C["ExecutorOrchestrator (hummingbot/strategy_v2/executors/executor_orchestrator.py)"]
        D["MarketDataProvider (hummingbot/data_feed/market_data_provider.py)"]
    end

    subgraph "Logic Layer (Controllers)"
        E["MarketMakingControllerBase"]
        F["DirectionalTradingControllerBase"]
        G["Generic Controllers (e.g. LPRebalancer)"]
    end

    subgraph "Execution Layer"
        H["PositionExecutor"]
        I["LPExecutor"]
        J["DCAExecutor"]
    end

    A -->|inherits| B
    B -->|owns| C
    B -->|owns| D
    B -->|manages| E
    B -->|manages| F
    B -->|manages| G
    C -->|spawns| H
    C -->|spawns| I
    C -->|spawns| J
    E & F & G -->|propose| K["ExecutorAction"]
    K -->|processed by| C
```
Sources: [hummingbot/strategy/strategy_v2_base.py:19-50](), [hummingbot/strategy_v2/executors/executor_orchestrator.py:218-235](), [scripts/v2_with_controllers.py:19-40]()

---

## V2 Controllers

Controllers are the "brains" of the strategy. They consume market data from the `MarketDataProvider` and generate a list of actions to be executed.

### ControllerBase
All V2 controllers inherit from `ControllerBase` [hummingbot/strategy_v2/controllers/controller_base.py:127]().
*   **`update_markets(markets)`**: Registers the required exchanges and trading pairs [hummingbot/strategy_v2/controllers/controller_base.py:96-100]().
*   **`to_executor_action(config)`**: Converts a high-level position configuration into a `CreateExecutorAction` [hummingbot/strategy_v2/controllers/controller_base.py:236-241]().
*   **`filter_executors(executor_filter)`**: Provides advanced filtering of active or completed executors based on IDs, PnL, or status [hummingbot/strategy_v2/controllers/controller_base.py:131-170]().

### MarketMakingControllerBase
Specialized for liquidity provision strategies. It extends the base config to include parameters like `buy_spreads`, `sell_spreads`, and `executor_refresh_time` [hummingbot/strategy_v2/controllers/market_making_controller_base.py:17-69]().
*   **Triple Barrier Support**: Includes built-in configuration for `stop_loss`, `take_profit`, and `time_limit` [hummingbot/strategy_v2/controllers/market_making_controller_base.py:80-98]().
*   **Position Rebalancing**: Monitors inventory and provides thresholds for rebalancing via `position_rebalance_threshold_pct` [hummingbot/strategy_v2/controllers/market_making_controller_base.py:112-117]().

### DirectionalTradingControllerBase
Designed for trend-following or mean-reversion strategies that take a specific market side based on signals (e.g., Bollinger Bands, RSI). It serves as the base for controllers like `bollinger_v1` and `macd_bb_v1`.

Sources: [hummingbot/strategy_v2/controllers/controller_base.py:58-125](), [hummingbot/strategy_v2/controllers/market_making_controller_base.py:17-119](), [hummingbot/strategy_v2/controllers/directional_trading_controller_base.py:1-30]()

---

## Built-in Controllers

Hummingbot provides several production-ready controllers in `controllers/`.

### Market Making Controllers
| Controller | Description | Key Features |
| :--- | :--- | :--- |
| `pmm_simple` | Standard PMM implementation | Spread-based order placement, fixed refresh time. |
| `pmm_dynamic` | Dynamic spread PMM | Adjusts spreads based on market volatility or other indicators. |
| `dman_maker_v2` | Directional Market Maker | Uses market signals to skew spreads and amounts. |
| `pmm_mister` | Advanced PMM | Features hanging executors, breakeven awareness, and global TP/SL [controllers/generic/pmm_mister.py:25-79](). |

### Generic & Specialized Controllers
*   **`lp_rebalancer`**: Manages Concentrated Liquidity (CLMM) positions on DEXs like Meteora or Orca. It uses `rebalance_threshold_pct` to set executor limit prices, allowing the `LPExecutor` to auto-close when price exceeds bounds [controllers/generic/lp_rebalancer/lp_rebalancer.py:21-71]().
*   **`grid_strike`**: Implements grid trading logic by creating multiple `PositionExecutor` instances at defined price intervals [controllers/generic/grid_strike.py:16-40]().
*   **`arbitrage_controller`**: Monitors price discrepancies between two connectors and triggers `ArbitrageExecutor` when profitable opportunities exceed the threshold [controllers/generic/arbitrage_controller.py:15-50]().

Sources: [controllers/generic/lp_rebalancer/lp_rebalancer.py:21-95](), [controllers/generic/grid_strike.py:1-40](), [controllers/generic/pmm_mister.py:25-79](), [controllers/market_making/pmm_simple.py:1-30]()

---

## Strategy Scripts and StrategyV2Base

Scripts located in `scripts/` (e.g., `v2_with_controllers.py`) act as the entry point. They define the `StrategyV2ConfigBase` and wire the controllers into the `StrategyV2Base` engine.

### Implementation Workflow
1.  **Configuration**: The script loads YAML configurations for controllers defined in `controllers_config` [hummingbot/strategy/strategy_v2_base.py:78-93]().
2.  **Market Initialization**: `StrategyV2Base` calls `update_markets()` on all loaded controllers to aggregate the required connectors and trading pairs [hummingbot/strategy/strategy_v2_base.py:175-185]().
3.  **Action Loop**: On every `on_tick`, the strategy calls `determine_executor_actions()` on each controller [hummingbot/strategy/strategy_v2_base.py:260-275]().
4.  **Orchestration**: The `ExecutorOrchestrator` receives `CreateExecutorAction` or `StopExecutorAction` and manages the physical creation/termination of executors [hummingbot/strategy_v2/executors/executor_orchestrator.py:218-235]().

### Data Flow Diagram

**V2 Logic Execution Flow**
```mermaid
sequenceDiagram
    participant S as StrategyV2Base
    participant C as ControllerBase
    participant O as ExecutorOrchestrator
    participant E as Executor (e.g. PositionExecutor)

    S->>S: on_tick()
    S->>C: update_config()
    S->>C: determine_executor_actions()
    C-->>S: List[ExecutorAction]
    S->>O: execute_actions(actions)
    alt Action is CreateExecutorAction
        O->>E: Initialize & Start
    else Action is StopExecutorAction
        O->>E: Stop()
    end
    E-->>O: status_report
    O-->>S: update_executor_info
```
Sources: [hummingbot/strategy/strategy_v2_base.py:240-280](), [hummingbot/strategy_v2/executors/executor_orchestrator.py:218-250](), [scripts/v2_with_controllers.py:41-47]()

---

## LP Rebalancer Implementation

The `LPRebalancer` is a prime example of the V2 architecture's power, specifically for Gateway-based AMM interactions. It leverages the `LPExecutor` to handle complex on-chain liquidity management.

### Data Structures
*   **`LPRebalancerConfig`**: Defines the `lp_provider` (e.g., "meteora/clmm"), `pool_address`, and `position_width_pct`. It also includes an `autoswap` flag to handle asset rebalancing before position entry [controllers/generic/lp_rebalancer/lp_rebalancer.py:45-89]().
*   **`LPExecutorConfig`**: Passed from the controller to the executor, containing specific price bounds (`lower_price`, `upper_price`) and liquidity amounts [hummingbot/strategy_v2/executors/lp_executor/data_types.py:27-82]().

### Execution Logic
1.  **Controller Analysis**: The controller checks if an active `LPExecutor` exists via `get_active_executors()` [hummingbot/strategy_v2/controllers/controller_base.py:138]().
2.  **Boundary Calculation**: If no executor is active, it calculates new bounds based on the current mid-price and `position_offset_pct` [controllers/generic/lp_rebalancer/lp_rebalancer.py:58-63]().
3.  **Auto-Swap**: If `autoswap` is enabled, the controller ensures the bot has the correct ratio of base/quote assets before proposing the `CreateExecutorAction` [controllers/generic/lp_rebalancer/lp_rebalancer.py:85-94]().
4.  **Executor Lifecycle**: The `LPExecutor` manages the state machine: `NOT_ACTIVE` -> `OPENING` -> `IN_RANGE` -> `COMPLETE` [hummingbot/strategy_v2/executors/lp_executor/data_types.py:12-24](). It directly awaits Gateway operations to ensure compatibility with environments lacking a clock tick [hummingbot/strategy_v2/executors/lp_executor/lp_executor.py:35-37]().

Sources: [controllers/generic/lp_rebalancer/lp_rebalancer.py:21-150](), [hummingbot/strategy_v2/executors/lp_executor/lp_executor.py:24-152](), [hummingbot/strategy_v2/executors/lp_executor/data_types.py:12-82]()

---

# Page: Additional Strategies

# Additional Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/client/config/config_var.py](hummingbot/client/config/config_var.py)
- [hummingbot/strategy/cross_exchange_mining/__init__.py](hummingbot/strategy/cross_exchange_mining/__init__.py)
- [hummingbot/strategy/cross_exchange_mining/cross_exchange_mining.pxd](hummingbot/strategy/cross_exchange_mining/cross_exchange_mining.pxd)
- [hummingbot/strategy/cross_exchange_mining/cross_exchange_mining.pyx](hummingbot/strategy/cross_exchange_mining/cross_exchange_mining.pyx)
- [hummingbot/strategy/cross_exchange_mining/cross_exchange_mining_config_map_pydantic.py](hummingbot/strategy/cross_exchange_mining/cross_exchange_mining_config_map_pydantic.py)
- [hummingbot/strategy/cross_exchange_mining/cross_exchange_mining_pair.py](hummingbot/strategy/cross_exchange_mining/cross_exchange_mining_pair.py)
- [hummingbot/strategy/cross_exchange_mining/order_id_market_pair_tracker.pxd](hummingbot/strategy/cross_exchange_mining/order_id_market_pair_tracker.pxd)
- [hummingbot/strategy/cross_exchange_mining/order_id_market_pair_tracker.pyx](hummingbot/strategy/cross_exchange_mining/order_id_market_pair_tracker.pyx)
- [hummingbot/strategy/hedge/__init__.py](hummingbot/strategy/hedge/__init__.py)
- [hummingbot/strategy/hedge/hedge.py](hummingbot/strategy/hedge/hedge.py)
- [hummingbot/strategy/hedge/hedge_config_map_pydantic.py](hummingbot/strategy/hedge/hedge_config_map_pydantic.py)
- [hummingbot/strategy/hedge/start.py](hummingbot/strategy/hedge/start.py)
- [hummingbot/strategy/liquidity_mining/__init__.py](hummingbot/strategy/liquidity_mining/__init__.py)
- [hummingbot/strategy/liquidity_mining/data_types.py](hummingbot/strategy/liquidity_mining/data_types.py)
- [hummingbot/strategy/liquidity_mining/liquidity_mining.py](hummingbot/strategy/liquidity_mining/liquidity_mining.py)
- [hummingbot/strategy/liquidity_mining/liquidity_mining_config_map.py](hummingbot/strategy/liquidity_mining/liquidity_mining_config_map.py)
- [hummingbot/strategy/liquidity_mining/start.py](hummingbot/strategy/liquidity_mining/start.py)
- [hummingbot/strategy/spot_perpetual_arbitrage/arb_proposal.py](hummingbot/strategy/spot_perpetual_arbitrage/arb_proposal.py)
- [hummingbot/strategy/spot_perpetual_arbitrage/spot_perpetual_arbitrage.py](hummingbot/strategy/spot_perpetual_arbitrage/spot_perpetual_arbitrage.py)
- [hummingbot/strategy/spot_perpetual_arbitrage/spot_perpetual_arbitrage_config_map.py](hummingbot/strategy/spot_perpetual_arbitrage/spot_perpetual_arbitrage_config_map.py)
- [hummingbot/strategy/spot_perpetual_arbitrage/start.py](hummingbot/strategy/spot_perpetual_arbitrage/start.py)
- [hummingbot/strategy/utils.py](hummingbot/strategy/utils.py)
- [hummingbot/templates/conf_liquidity_mining_strategy_TEMPLATE.yml](hummingbot/templates/conf_liquidity_mining_strategy_TEMPLATE.yml)
- [hummingbot/templates/conf_spot_perpetual_arbitrage_strategy_TEMPLATE.yml](hummingbot/templates/conf_spot_perpetual_arbitrage_strategy_TEMPLATE.yml)
- [test/hummingbot/strategy/hedge/__init__.py](test/hummingbot/strategy/hedge/__init__.py)
- [test/hummingbot/strategy/hedge/test_config.yml](test/hummingbot/strategy/hedge/test_config.yml)
- [test/hummingbot/strategy/hedge/test_hedge.py](test/hummingbot/strategy/hedge/test_hedge.py)
- [test/hummingbot/strategy/hedge/test_hedge_config_map.py](test/hummingbot/strategy/hedge/test_hedge_config_map.py)
- [test/hummingbot/strategy/hedge/test_hedge_start.py](test/hummingbot/strategy/hedge/test_hedge_start.py)
- [test/hummingbot/strategy/liquidity_mining/test_liquidity_mining.py](test/hummingbot/strategy/liquidity_mining/test_liquidity_mining.py)
- [test/hummingbot/strategy/spot_perpetual_arbitrage/__init__.py](test/hummingbot/strategy/spot_perpetual_arbitrage/__init__.py)
- [test/hummingbot/strategy/spot_perpetual_arbitrage/test_arb_proposal.py](test/hummingbot/strategy/spot_perpetual_arbitrage/test_arb_proposal.py)
- [test/hummingbot/strategy/spot_perpetual_arbitrage/test_spot_perpetual_arbitrage.py](test/hummingbot/strategy/spot_perpetual_arbitrage/test_spot_perpetual_arbitrage.py)
- [test/mock/mock_perp_connector.py](test/mock/mock_perp_connector.py)

</details>



This section documents the remaining built-in V1 strategies in the Hummingbot repository: **Liquidity Mining**, **Spot-Perpetual Arbitrage**, **Hedge**, and **Cross Exchange Mining**. These strategies provide specialized trading logic for specific use cases like earning liquidity rewards, cross-instrument arbitrage, and risk mitigation.

---

## 1. Liquidity Mining

The Liquidity Mining strategy is designed to maximize rewards from liquidity mining programs (such as those on Hummingbot Miner) by maintaining tight spreads across multiple markets simultaneously.

### Key Logic and Data Flow
The strategy operates on a tick-based execution model [hummingbot/strategy/liquidity_mining/liquidity_mining.py:111-140](). In every tick, it performs the following:
1.  **Volatility Calculation**: It maintains a history of mid-prices to calculate market volatility over a defined interval [hummingbot/strategy/liquidity_mining/liquidity_mining.py:130-131]().
2.  **Proposal Generation**: It creates `Proposal` objects containing `PriceSize` data for both bid and ask sides [hummingbot/strategy/liquidity_mining/liquidity_mining.py:132]().
3.  **Inventory Skew**: If enabled, it adjusts the bid and ask ratios using `calculate_bid_ask_ratios_from_base_asset_ratio` based on the current balance of the target token relative to the `target_base_pct` [hummingbot/strategy/liquidity_mining/liquidity_mining.py:19-21, 134-135]().
4.  **Budget Constraint**: It ensures that the proposed orders do not exceed available balances through `apply_budget_constraint` [hummingbot/strategy/liquidity_mining/liquidity_mining.py:136]().
5.  **Order Execution**: It cancels orders that have deviated from the proposal or aged beyond `max_order_age` via `cancel_active_orders`, then places new limit orders using `execute_orders_proposal` [hummingbot/strategy/liquidity_mining/liquidity_mining.py:137-138]().

### Configuration and Setup
The configuration map defines parameters for multiple markets, volatility intervals, and inventory management [hummingbot/strategy/liquidity_mining/liquidity_mining_config_map.py:60-158]().

| Parameter | Description |
| :--- | :--- |
| `token` | The asset (base or quote) to use for providing liquidity. [hummingbot/strategy/liquidity_mining/liquidity_mining_config_map.py:77-82]() |
| `inventory_skew_enabled` | Adjusts order sizes to maintain a target inventory level. [hummingbot/strategy/liquidity_mining/liquidity_mining_config_map.py:96-101]() |
| `volatility_interval` | Interval in seconds for historical mid-price data. [hummingbot/strategy/liquidity_mining/liquidity_mining_config_map.py:129-135]() |
| `max_order_age` | Maximum life time of orders in seconds. [hummingbot/strategy/liquidity_mining/liquidity_mining_config_map.py:155-158]() |

**Sources:**
[hummingbot/strategy/liquidity_mining/liquidity_mining.py:35-141]()
[hummingbot/strategy/liquidity_mining/liquidity_mining_config_map.py:60-158]()
[hummingbot/strategy/liquidity_mining/start.py:8-54]()

---

## 2. Spot-Perpetual Arbitrage

This strategy exploits price discrepancies between a spot market and a perpetual market for the same asset.

### Implementation Details
The strategy uses a state machine defined by `StrategyState` [hummingbot/strategy/spot_perpetual_arbitrage/spot_perpetual_arbitrage.py:28-32]():
-   **Closed**: No active arbitrage positions.
-   **Opening**: Orders have been submitted to open the arbitrage.
-   **Opened**: Arbitrage position is active (e.g., Long Spot, Short Perp).
-   **Closing**: Orders have been submitted to close the position.

The core logic resides in `ArbProposal`, which calculates the `profit_pct` by comparing the buy price on one market against the sell price on the other [hummingbot/strategy/spot_perpetual_arbitrage/arb_proposal.py:35-64]().

### System Entity Mapping
The following diagram illustrates the relationship between the strategy state and order execution.

**Spot-Perpetual Arbitrage Data Flow**
```mermaid
graph TD
    subgraph "StrategyState Machine"
        Closed["StrategyState.Closed"]
        Opening["StrategyState.Opening"]
        Opened["StrategyState.Opened"]
        Closing["StrategyState.Closing"]
    end

    Closed -- "spread > min_opening_arbitrage_pct" --> Opening
    Opening -- "OrderFilledEvent" --> Opened
    Opened -- "spread > min_closing_arbitrage_pct" --> Closing
    Closing -- "OrderFilledEvent" --> Closed

    subgraph "Code Entities"
        SPA["SpotPerpetualArbitrageStrategy"]
        Proposal["ArbProposal"]
        SpotM["spot_market_info: MarketTradingPairTuple"]
        PerpM["perp_market_info: MarketTradingPairTuple"]
    end

    SPA --> Proposal
    Proposal --> SpotM
    Proposal --> PerpM
```

**Sources:**
[hummingbot/strategy/spot_perpetual_arbitrage/spot_perpetual_arbitrage.py:35-160]()
[hummingbot/strategy/spot_perpetual_arbitrage/arb_proposal.py:9-69]()
[hummingbot/strategy/spot_perpetual_arbitrage/spot_perpetual_arbitrage_config_map.py:56-136]()

---

## 3. Hedge Strategy

The Hedge strategy monitors balances across multiple exchanges and automatically offsets exposure on a designated hedge market (usually a perpetual exchange).

### Hedging Modes
The strategy supports two modes defined in `HedgeStrategy` [hummingbot/strategy/hedge/hedge.py:23-41]():
1.  **Hedge by Amount**: Calculates the required hedge size per base asset. `amount_to_hedge = (sum of asset amount * hedge_ratio) + hedge asset amount` [hummingbot/strategy/hedge/hedge.py:33]().
2.  **Hedge by Value**: Calculates the total value of all monitored assets in quote currency and hedges the aggregate value on a single instrument [hummingbot/strategy/hedge/hedge.py:39]().

### Execution Flow
1.  **Initialization**: Loads `HedgeConfigMap` and initializes `MarketTradingPairTuple` for both monitored and hedge markets [hummingbot/strategy/hedge/hedge.py:50-114]().
2.  **Tick Execution**: Every `hedge_interval`, it calculates the current exposure [hummingbot/strategy/hedge/hedge.py:82]().
3.  **Order Generation**: It uses `get_perpetual_order_candidates` or `get_spot_order_candidates` to determine the necessary trade size to reach the target hedge ratio [hummingbot/strategy/hedge/hedge.py:106-110]().

**Hedge Strategy Component Mapping**
```mermaid
graph LR
    subgraph "Input Config"
        HCM["HedgeConfigMap"]
        ValMode["value_mode: bool"]
        Ratio["hedge_ratio: Decimal"]
    end

    subgraph "HedgeStrategy Class"
        Logic["HedgeStrategy.tick()"]
        ByAmt["hedge_by_amount()"]
        ByVal["hedge_by_value()"]
    end

    subgraph "Market Interactions"
        MonMarkets["_market_pairs"]
        HedgeMarket["_hedge_market_pairs"]
    end

    HCM --> Logic
    Logic --> ByAmt
    Logic --> ByVal
    ByAmt --> MonMarkets
    ByVal --> MonMarkets
    ByAmt --> HedgeMarket
    ByVal --> HedgeMarket
```

**Sources:**
[hummingbot/strategy/hedge/hedge.py:23-114]()
[hummingbot/strategy/hedge/hedge_config_map_pydantic.py:76-145]()
[hummingbot/strategy/hedge/start.py:6-37]()

---

## 4. Cross Exchange Mining

Cross Exchange Mining is a specialized version of the Cross Exchange Market Making strategy optimized for Liquidity Mining. It creates a maker order on one exchange (the "mining" exchange) and hedges it on a "taker" exchange when filled.

### Core Components
-   **`CrossExchangeMiningStrategy`**: Inherits from `StrategyPyBase` and manages the lifecycle of maker and taker orders [hummingbot/strategy/cross_exchange_mining/cross_exchange_mining.pyx]().
-   **`OrderIDMarketPairTracker`**: Tracks which maker order ID corresponds to which market pair to ensure correct hedging [hummingbot/strategy/cross_exchange_mining/order_id_market_pair_tracker.pyx]().
-   **`CrossExchangeMiningPair`**: A data structure containing the maker and taker market information [hummingbot/strategy/cross_exchange_mining/cross_exchange_mining_pair.py]().

### Algorithmic Logic
The strategy monitors the order book of the taker exchange to determine the price at which it can hedge. It then places a maker order on the mining exchange at a price that ensures profitability after accounting for fees and the target spread. The `OrderIDMarketPairTracker` is critical for identifying which specific `MarketTradingPairTuple` should be used for the hedge once a `MarketEvent.OrderFilled` event is received.

**Sources:**
[hummingbot/strategy/cross_exchange_mining/cross_exchange_mining.pyx]()
[hummingbot/strategy/cross_exchange_mining/order_id_market_pair_tracker.pyx]()
[hummingbot/strategy/cross_exchange_mining/cross_exchange_mining_pair.py]()

---

# Page: Exchange Connectors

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

# Page: Connector Architecture

# Connector Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/connector/client_order_tracker.py](hummingbot/connector/client_order_tracker.py)
- [hummingbot/connector/derivative/binance_perpetual/binance_perpetual_auth.py](hummingbot/connector/derivative/binance_perpetual/binance_perpetual_auth.py)
- [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_api_order_book_data_source.py](hummingbot/connector/derivative/okx_perpetual/okx_perpetual_api_order_book_data_source.py)
- [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_constants.py](hummingbot/connector/derivative/okx_perpetual/okx_perpetual_constants.py)
- [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_derivative.py](hummingbot/connector/derivative/okx_perpetual/okx_perpetual_derivative.py)
- [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_user_stream_data_source.py](hummingbot/connector/derivative/okx_perpetual/okx_perpetual_user_stream_data_source.py)
- [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_web_utils.py](hummingbot/connector/derivative/okx_perpetual/okx_perpetual_web_utils.py)
- [hummingbot/connector/exchange/ascend_ex/ascend_ex_exchange.py](hummingbot/connector/exchange/ascend_ex/ascend_ex_exchange.py)
- [hummingbot/connector/exchange/okx/okx_api_order_book_data_source.py](hummingbot/connector/exchange/okx/okx_api_order_book_data_source.py)
- [hummingbot/connector/exchange/okx/okx_api_user_stream_data_source.py](hummingbot/connector/exchange/okx/okx_api_user_stream_data_source.py)
- [hummingbot/connector/exchange/okx/okx_constants.py](hummingbot/connector/exchange/okx/okx_constants.py)
- [hummingbot/connector/exchange/okx/okx_exchange.py](hummingbot/connector/exchange/okx/okx_exchange.py)
- [hummingbot/connector/exchange/okx/okx_utils.py](hummingbot/connector/exchange/okx/okx_utils.py)
- [hummingbot/connector/exchange/okx/okx_web_utils.py](hummingbot/connector/exchange/okx/okx_web_utils.py)
- [hummingbot/connector/exchange_py_base.py](hummingbot/connector/exchange_py_base.py)
- [hummingbot/connector/in_flight_order_base.pyx](hummingbot/connector/in_flight_order_base.pyx)
- [hummingbot/connector/perpetual_derivative_py_base.py](hummingbot/connector/perpetual_derivative_py_base.py)
- [hummingbot/connector/perpetual_trading.py](hummingbot/connector/perpetual_trading.py)
- [hummingbot/connector/test_support/exchange_connector_test.py](hummingbot/connector/test_support/exchange_connector_test.py)
- [hummingbot/connector/test_support/perpetual_derivative_test.py](hummingbot/connector/test_support/perpetual_derivative_test.py)
- [hummingbot/core/api_throttler/async_request_context_base.py](hummingbot/core/api_throttler/async_request_context_base.py)
- [hummingbot/core/api_throttler/async_throttler.py](hummingbot/core/api_throttler/async_throttler.py)
- [hummingbot/core/api_throttler/async_throttler_base.py](hummingbot/core/api_throttler/async_throttler_base.py)
- [hummingbot/core/api_throttler/data_types.py](hummingbot/core/api_throttler/data_types.py)
- [hummingbot/core/cpp/.gitignore](hummingbot/core/cpp/.gitignore)
- [hummingbot/core/cpp/OrderBookEntry.cpp](hummingbot/core/cpp/OrderBookEntry.cpp)
- [hummingbot/core/cpp/OrderBookEntry.h](hummingbot/core/cpp/OrderBookEntry.h)
- [hummingbot/core/cpp/TestOrderBookEntry.cpp](hummingbot/core/cpp/TestOrderBookEntry.cpp)
- [hummingbot/core/cpp/compile.sh](hummingbot/core/cpp/compile.sh)
- [hummingbot/core/data_type/OrderBookEntry.pxd](hummingbot/core/data_type/OrderBookEntry.pxd)
- [hummingbot/core/data_type/in_flight_order.py](hummingbot/core/data_type/in_flight_order.py)
- [hummingbot/core/data_type/order_book.pxd](hummingbot/core/data_type/order_book.pxd)
- [hummingbot/core/data_type/order_book.pyx](hummingbot/core/data_type/order_book.pyx)
- [hummingbot/core/data_type/order_book_row.py](hummingbot/core/data_type/order_book_row.py)
- [hummingbot/core/data_type/order_book_tracker.py](hummingbot/core/data_type/order_book_tracker.py)
- [hummingbot/core/data_type/order_book_tracker_data_source.py](hummingbot/core/data_type/order_book_tracker_data_source.py)
- [hummingbot/core/data_type/perpetual_api_order_book_data_source.py](hummingbot/core/data_type/perpetual_api_order_book_data_source.py)
- [hummingbot/core/data_type/user_stream_tracker.py](hummingbot/core/data_type/user_stream_tracker.py)
- [hummingbot/core/data_type/user_stream_tracker_data_source.py](hummingbot/core/data_type/user_stream_tracker_data_source.py)
- [hummingbot/core/web_assistant/connections/data_types.py](hummingbot/core/web_assistant/connections/data_types.py)
- [hummingbot/core/web_assistant/connections/rest_connection.py](hummingbot/core/web_assistant/connections/rest_connection.py)
- [hummingbot/core/web_assistant/connections/ws_connection.py](hummingbot/core/web_assistant/connections/ws_connection.py)
- [hummingbot/core/web_assistant/ws_assistant.py](hummingbot/core/web_assistant/ws_assistant.py)
- [test/hummingbot/connector/derivative/architect_perpetual/test_architect_perpetual_derivative.py](test/hummingbot/connector/derivative/architect_perpetual/test_architect_perpetual_derivative.py)
- [test/hummingbot/connector/derivative/binance_perpetual/test_binance_perpetual_auth.py](test/hummingbot/connector/derivative/binance_perpetual/test_binance_perpetual_auth.py)
- [test/hummingbot/connector/derivative/okx_perpetual/__init__.py](test/hummingbot/connector/derivative/okx_perpetual/__init__.py)
- [test/hummingbot/connector/derivative/okx_perpetual/test_okx_perpetual_api_order_book_data_source.py](test/hummingbot/connector/derivative/okx_perpetual/test_okx_perpetual_api_order_book_data_source.py)
- [test/hummingbot/connector/derivative/okx_perpetual/test_okx_perpetual_derivative.py](test/hummingbot/connector/derivative/okx_perpetual/test_okx_perpetual_derivative.py)
- [test/hummingbot/connector/derivative/okx_perpetual/test_okx_perpetual_user_stream_data_source.py](test/hummingbot/connector/derivative/okx_perpetual/test_okx_perpetual_user_stream_data_source.py)
- [test/hummingbot/connector/derivative/okx_perpetual/test_okx_perpetual_web_utils.py](test/hummingbot/connector/derivative/okx_perpetual/test_okx_perpetual_web_utils.py)
- [test/hummingbot/connector/exchange/ascend_ex/test_ascend_ex_exchange.py](test/hummingbot/connector/exchange/ascend_ex/test_ascend_ex_exchange.py)
- [test/hummingbot/connector/exchange/okx/test_okx_exchange.py](test/hummingbot/connector/exchange/okx/test_okx_exchange.py)
- [test/hummingbot/connector/test_client_order_tracker.py](test/hummingbot/connector/test_client_order_tracker.py)
- [test/hummingbot/connector/test_connector_base.py](test/hummingbot/connector/test_connector_base.py)
- [test/hummingbot/connector/test_perpetual_trading.py](test/hummingbot/connector/test_perpetual_trading.py)
- [test/hummingbot/core/api_throttler/test_async_throttler.py](test/hummingbot/core/api_throttler/test_async_throttler.py)
- [test/hummingbot/core/data_type/test_in_flight_order.py](test/hummingbot/core/data_type/test_in_flight_order.py)
- [test/hummingbot/core/web_assistant/connections/test_connections_factory.py](test/hummingbot/core/web_assistant/connections/test_connections_factory.py)
- [test/hummingbot/core/web_assistant/connections/test_data_types.py](test/hummingbot/core/web_assistant/connections/test_data_types.py)
- [test/hummingbot/core/web_assistant/connections/test_rest_connection.py](test/hummingbot/core/web_assistant/connections/test_rest_connection.py)
- [test/hummingbot/core/web_assistant/connections/test_ws_connection.py](test/hummingbot/core/web_assistant/connections/test_ws_connection.py)
- [test/hummingbot/core/web_assistant/test_rest_assistant.py](test/hummingbot/core/web_assistant/test_rest_assistant.py)
- [test/hummingbot/core/web_assistant/test_ws_assistant.py](test/hummingbot/core/web_assistant/test_ws_assistant.py)
- [test/hummingbot/strategy/amm_arb/test_utils.py](test/hummingbot/strategy/amm_arb/test_utils.py)

</details>



## Purpose and Scope

This document explains Hummingbot's connector architecture, which provides a unified interface for interacting with various cryptocurrency exchanges. The connector system abstracts the differences between exchanges, enabling strategies to work across different trading venues without modification.

The shared framework is primarily built upon `ExchangePyBase` and `PerpetualDerivativePyBase`, leveraging `ClientOrderTracker` for order management, `WebAssistantsFactory` for network communication, and specialized data sources for market and account data.

## Architecture Overview

The connector architecture follows a hierarchical design with multiple layers of abstraction. At its core, it provides a standardized interface for all exchange interactions while allowing for exchange-specific implementations.

### Core Architecture Diagram

```mermaid
graph TD
    NetworkIterator["NetworkIterator<br/>Base Network Component"]
    
    subgraph "Core Connector Layer"
        ConnectorBase["ConnectorBase<br/>Base Interface"]
        ExchangeBase["ExchangeBase<br/>Exchange Abstraction"]
        ExchangePyBase["ExchangePyBase<br/>Python Implementation Base"]
    end
    
    subgraph "Exchange Implementations"
        AscendExExchange["AscendExExchange<br/>AscendEx Integration"]
        OkxExchange["OkxExchange<br/>OKX Integration"]
        OkxPerpetualDerivative["OkxPerpetualDerivative<br/>OKX Perpetual"]
    end
    
    subgraph "Data Sources"
        OrderBookDS["OrderBookTrackerDataSource<br/>Market Data"]
        UserStreamDS["UserStreamTrackerDataSource<br/>Account Updates"]
    end
    
    subgraph "Supporting Components"
        OrderTracker["ClientOrderTracker<br/>Order Lifecycle"]
        AuthBase["AuthBase<br/>Authentication"]
        WebAssistants["WebAssistantsFactory<br/>HTTP/WS Clients"]
        TimeSync["TimeSynchronizer<br/>Clock Sync"]
    end
    
    NetworkIterator --> ConnectorBase
    ConnectorBase --> ExchangeBase
    ExchangeBase --> ExchangePyBase
    ExchangePyBase --> AscendExExchange
    ExchangePyBase --> OkxExchange
    ExchangePyBase --> PerpetualDerivativePyBase
    PerpetualDerivativePyBase --> OkxPerpetualDerivative
    
    AscendExExchange --> OrderBookDS
    AscendExExchange --> UserStreamDS
    
    ExchangePyBase --> OrderTracker
    ExchangePyBase --> AuthBase
    ExchangePyBase --> WebAssistants
    ExchangePyBase --> TimeSync
```

Sources: [hummingbot/connector/exchange_py_base.py:37-84](), [hummingbot/connector/exchange/ascend_ex/ascend_ex_exchange.py:31-64](), [hummingbot/connector/exchange/okx/okx_exchange.py:25-48](), [hummingbot/connector/perpetual_derivative_py_base.py:25-41]()

## Base Connector Classes

The connector architecture uses a multi-tier inheritance hierarchy to support different exchange types while maximizing code reuse.

### Connector Class Hierarchy

**Class Hierarchy Diagram**

```mermaid
graph TD
    ConnectorBase["ConnectorBase<br/>(connector_base.pyx)"]
    ExchangeBase["ExchangeBase<br/>(exchange_base.pyx)"]
    ExchangePyBase["ExchangePyBase<br/>(exchange_py_base.py)"]
    PerpetualDerivativePyBase["PerpetualDerivativePyBase<br/>(perpetual_derivative_py_base.py)"]
    
    AscendExExchange["AscendExExchange"]
    OkxExchange["OkxExchange"]
    OkxPerpetualDerivative["OkxPerpetualDerivative"]
    
    ConnectorBase --> ExchangeBase
    ExchangeBase --> ExchangePyBase
    ExchangePyBase --> PerpetualDerivativePyBase

    ExchangePyBase --> AscendExExchange
    ExchangePyBase --> OkxExchange
    PerpetualDerivativePyBase --> OkxPerpetualDerivative
```

Sources: [hummingbot/connector/exchange_py_base.py:37-37](), [hummingbot/connector/exchange/ascend_ex/ascend_ex_exchange.py:31-31](), [hummingbot/connector/exchange/okx/okx_exchange.py:25-25](), [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_derivative.py:36-36]()

### ExchangePyBase

`ExchangePyBase` is the primary Python implementation base for spot exchanges. It manages the lifecycle of order book trackers, user stream trackers, and background polling tasks.

**Key Components and Intervals:**
- `SHORT_POLL_INTERVAL`: 5.0s for order status and balance updates [hummingbot/connector/exchange_py_base.py:40-40]().
- `LONG_POLL_INTERVAL`: 120.0s [hummingbot/connector/exchange_py_base.py:41-41]().
- `TRADING_RULES_INTERVAL`: 30 minutes [hummingbot/connector/exchange_py_base.py:42-42]().
- `TRADING_FEES_INTERVAL`: 12 hours [hummingbot/connector/exchange_py_base.py:43-43]().

**Abstract Methods (Must Implement):**
Connectors like `AscendExExchange` or `OkxExchange` must implement:
- `name`, `authenticator`, `rate_limits_rules` [hummingbot/connector/exchange_py_base.py:91-104]().
- `client_order_id_max_length`, `client_order_id_prefix` [hummingbot/connector/exchange_py_base.py:111-120]().
- `_create_order_book_data_source()`, `_create_user_stream_data_source()` [hummingbot/connector/exchange_py_base.py:195-201]().

Sources: [hummingbot/connector/exchange_py_base.py:40-150](), [hummingbot/connector/exchange/ascend_ex/ascend_ex_exchange.py:67-114]()

### PerpetualDerivativePyBase

This class extends `ExchangePyBase` to provide specific functionality for derivative exchanges, such as leverage management and funding payments.

- **Funding Management**: Includes `_funding_payment_polling_loop` and `_listen_for_funding_info` tasks [hummingbot/connector/perpetual_derivative_py_base.py:98-102]().
- **Position Tracking**: Uses `PerpetualTrading` to track open positions and position modes (ONEWAY vs HEDGE) [hummingbot/connector/perpetual_derivative_py_base.py:34-60]().
- **Budget Checking**: Implements `PerpetualBudgetChecker` for derivative-specific collateral requirements [hummingbot/connector/perpetual_derivative_py_base.py:40-40]().

Sources: [hummingbot/connector/perpetual_derivative_py_base.py:25-103]()

## Order Management and Lifecycle

Order tracking is decentralized from the exchange logic into the `ClientOrderTracker` and `InFlightOrder` classes.

### ClientOrderTracker

The `ClientOrderTracker` is responsible for maintaining the state of active, cached, and lost orders.

- **Active Orders**: Orders currently being tracked for updates [hummingbot/connector/client_order_tracker.py:66-70]().
- **Cached Orders**: Orders no longer active but kept for a TTL (30s) to catch late updates [hummingbot/connector/client_order_tracker.py:35-35](), [hummingbot/connector/client_order_tracker.py:58-58]().
- **Lost Orders**: Orders not found on the exchange multiple times (limit defined by `lost_order_count_limit`), eventually marked as failed [hummingbot/connector/client_order_tracker.py:59-59](), [hummingbot/connector/client_order_tracker.py:129-133]().

### InFlightOrder Lifecycle

An `InFlightOrder` represents a single order's lifecycle on the exchange.

**Order States:**
Defined in `OrderState`: `PENDING_CREATE`, `OPEN`, `PARTIALLY_FILLED`, `FILLED`, `CANCELED`, `FAILED`, `COMPLETED` [hummingbot/core/data_type/in_flight_order.py:21-32]().

**State Transition Logic:**
- `is_done`: Returns True if state is `CANCELED`, `FILLED`, or `FAILED` [hummingbot/core/data_type/in_flight_order.py:185-190]().
- `is_filled`: Returns True if the executed amount matches or exceeds the order amount [hummingbot/core/data_type/in_flight_order.py:193-200]().

**Order Updates:**
The connector receives `OrderUpdate` and `TradeUpdate` objects from data sources and passes them to the tracker to update the `InFlightOrder` instance [hummingbot/core/data_type/in_flight_order.py:35-54]().

```mermaid
graph LR
    subgraph "Order States"
        PC["PENDING_CREATE"] --> O["OPEN"]
        O --> PF["PARTIALLY_FILLED"]
        PF --> F["FILLED"]
        O --> PCan["PENDING_CANCEL"]
        PCan --> C["CANCELED"]
        O --> Fail["FAILED"]
    end
    
    subgraph "Entities"
        OU["OrderUpdate"]
        TU["TradeUpdate"]
        IFO["InFlightOrder"]
    end
    
    OU --> IFO
    TU --> IFO
    IFO --> PC
```

Sources: [hummingbot/core/data_type/in_flight_order.py:21-54](), [hummingbot/connector/client_order_tracker.py:143-152]()

## Data Source Patterns

Connectors use two primary data sources: `OrderBookTrackerDataSource` and `UserStreamTrackerDataSource`.

### OrderBookTrackerDataSource

Handles public market data (snapshots, diffs, and trades).

**Key Functions:**
- `listen_for_subscriptions()`: Main loop for WebSocket connection and channel subscription [hummingbot/core/data_type/order_book_tracker_data_source.py:71-82]().
- `_order_book_snapshot()`: Abstract method to fetch a full order book snapshot via REST [hummingbot/core/data_type/order_book_tracker_data_source.py:58-61]().

### UserStreamTrackerDataSource

Handles private data streams (order fills and balance updates). Implementations like `OkxAPIUserStreamDataSource` manage WebSocket authentication and subscription to private account channels [hummingbot/connector/exchange/okx/okx_api_user_stream_data_source.py:9-10]().

Sources: [hummingbot/core/data_type/order_book_tracker_data_source.py:58-82](), [hummingbot/connector/exchange/ascend_ex/ascend_ex_api_order_book_data_source.py:18-34]()

## Infrastructure Components

### WebAssistantsFactory

The `WebAssistantsFactory` centralizes the creation of REST and WebSocket assistants, ensuring all requests are properly authenticated and rate-limited.

- **Throttler**: Uses `AsyncThrottler` to manage exchange-specific `RateLimit` rules [hummingbot/connector/exchange_py_base.py:64-66]().
- **Auth**: Injects `AuthBase` implementations (e.g., `OkxAuth`) into every assistant [hummingbot/connector/exchange/okx/okx_exchange.py:51-56]().

### TimeSynchronizer

`TimeSynchronizer` maintains the offset between the local machine and the exchange server time. This is critical for authentication signatures that require a recent timestamp.

- The synchronizer is initialized in the base class [hummingbot/connector/exchange_py_base.py:63-63]().
- It is used by authenticators to provide synchronized timestamps for API requests [hummingbot/connector/exchange/okx/okx_exchange.py:51-56]().

### OrderBookTracker Metrics

The `OrderBookTracker` includes advanced latency and message tracking via `OrderBookTrackerMetrics` and `OrderBookPairMetrics` [hummingbot/core/data_type/order_book_tracker.py:94-154]().

- **LatencyStats**: Tracks min, max, and rolling average latency for diffs, snapshots, and trades [hummingbot/core/data_type/order_book_tracker.py:26-42]().
- **Sampling**: To reduce overhead, latency is sampled at a configurable `SAMPLE_RATE` (default 10) [hummingbot/core/data_type/order_book_tracker.py:34-34]().

Sources: [hummingbot/connector/exchange_py_base.py:63-71](), [hummingbot/core/data_type/order_book_tracker.py:26-154](), [hummingbot/connector/exchange/ascend_ex/ascend_ex_exchange.py:159-160]()

---

# Page: Binance Connectors

# Binance Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/connector/derivative/binance_perpetual/binance_perpetual_api_order_book_data_source.py](hummingbot/connector/derivative/binance_perpetual/binance_perpetual_api_order_book_data_source.py)
- [hummingbot/connector/derivative/binance_perpetual/binance_perpetual_constants.py](hummingbot/connector/derivative/binance_perpetual/binance_perpetual_constants.py)
- [hummingbot/connector/derivative/binance_perpetual/binance_perpetual_derivative.py](hummingbot/connector/derivative/binance_perpetual/binance_perpetual_derivative.py)
- [hummingbot/connector/derivative/binance_perpetual/binance_perpetual_user_stream_data_source.py](hummingbot/connector/derivative/binance_perpetual/binance_perpetual_user_stream_data_source.py)
- [hummingbot/connector/derivative/binance_perpetual/binance_perpetual_utils.py](hummingbot/connector/derivative/binance_perpetual/binance_perpetual_utils.py)
- [hummingbot/connector/derivative/binance_perpetual/binance_perpetual_web_utils.py](hummingbot/connector/derivative/binance_perpetual/binance_perpetual_web_utils.py)
- [hummingbot/connector/exchange/binance/binance_api_order_book_data_source.py](hummingbot/connector/exchange/binance/binance_api_order_book_data_source.py)
- [hummingbot/connector/exchange/binance/binance_api_user_stream_data_source.py](hummingbot/connector/exchange/binance/binance_api_user_stream_data_source.py)
- [hummingbot/connector/exchange/binance/binance_auth.py](hummingbot/connector/exchange/binance/binance_auth.py)
- [hummingbot/connector/exchange/binance/binance_constants.py](hummingbot/connector/exchange/binance/binance_constants.py)
- [hummingbot/connector/exchange/binance/binance_exchange.py](hummingbot/connector/exchange/binance/binance_exchange.py)
- [hummingbot/connector/exchange/binance/binance_utils.py](hummingbot/connector/exchange/binance/binance_utils.py)
- [hummingbot/connector/exchange/binance/binance_web_utils.py](hummingbot/connector/exchange/binance/binance_web_utils.py)
- [hummingbot/connector/exchange/kucoin/kucoin_api_order_book_data_source.py](hummingbot/connector/exchange/kucoin/kucoin_api_order_book_data_source.py)
- [hummingbot/connector/exchange/kucoin/kucoin_api_user_stream_data_source.py](hummingbot/connector/exchange/kucoin/kucoin_api_user_stream_data_source.py)
- [hummingbot/connector/exchange/kucoin/kucoin_constants.py](hummingbot/connector/exchange/kucoin/kucoin_constants.py)
- [hummingbot/connector/exchange/kucoin/kucoin_exchange.py](hummingbot/connector/exchange/kucoin/kucoin_exchange.py)
- [hummingbot/connector/exchange/kucoin/kucoin_web_utils.py](hummingbot/connector/exchange/kucoin/kucoin_web_utils.py)
- [hummingbot/connector/exchange/mexc/dummy.pxd](hummingbot/connector/exchange/mexc/dummy.pxd)
- [hummingbot/connector/exchange/mexc/dummy.pyx](hummingbot/connector/exchange/mexc/dummy.pyx)
- [hummingbot/connector/time_synchronizer.py](hummingbot/connector/time_synchronizer.py)
- [test/hummingbot/connector/derivative/binance_perpetual/test_binance_perpetual_api_order_book_data_source.py](test/hummingbot/connector/derivative/binance_perpetual/test_binance_perpetual_api_order_book_data_source.py)
- [test/hummingbot/connector/derivative/binance_perpetual/test_binance_perpetual_derivative.py](test/hummingbot/connector/derivative/binance_perpetual/test_binance_perpetual_derivative.py)
- [test/hummingbot/connector/derivative/binance_perpetual/test_binance_perpetual_user_stream_data_source.py](test/hummingbot/connector/derivative/binance_perpetual/test_binance_perpetual_user_stream_data_source.py)
- [test/hummingbot/connector/derivative/binance_perpetual/test_binance_perpetual_utils.py](test/hummingbot/connector/derivative/binance_perpetual/test_binance_perpetual_utils.py)
- [test/hummingbot/connector/derivative/binance_perpetual/test_binance_perpetual_web_utils.py](test/hummingbot/connector/derivative/binance_perpetual/test_binance_perpetual_web_utils.py)
- [test/hummingbot/connector/exchange/binance/test_binance_api_order_book_data_source.py](test/hummingbot/connector/exchange/binance/test_binance_api_order_book_data_source.py)
- [test/hummingbot/connector/exchange/binance/test_binance_auth.py](test/hummingbot/connector/exchange/binance/test_binance_auth.py)
- [test/hummingbot/connector/exchange/binance/test_binance_exchange.py](test/hummingbot/connector/exchange/binance/test_binance_exchange.py)
- [test/hummingbot/connector/exchange/binance/test_binance_user_stream_data_source.py](test/hummingbot/connector/exchange/binance/test_binance_user_stream_data_source.py)
- [test/hummingbot/connector/exchange/binance/test_binance_utils.py](test/hummingbot/connector/exchange/binance/test_binance_utils.py)
- [test/hummingbot/connector/exchange/binance/test_binance_web_utils.py](test/hummingbot/connector/exchange/binance/test_binance_web_utils.py)
- [test/hummingbot/connector/exchange/kucoin/test_kucoin_api_order_book_data_source.py](test/hummingbot/connector/exchange/kucoin/test_kucoin_api_order_book_data_source.py)
- [test/hummingbot/connector/exchange/kucoin/test_kucoin_api_user_stream_data_source.py](test/hummingbot/connector/exchange/kucoin/test_kucoin_api_user_stream_data_source.py)
- [test/hummingbot/connector/exchange/kucoin/test_kucoin_exchange.py](test/hummingbot/connector/exchange/kucoin/test_kucoin_exchange.py)
- [test/hummingbot/connector/test_time_synchronizer.py](test/hummingbot/connector/test_time_synchronizer.py)
- [test/hummingbot/core/utils/test_market_price.py](test/hummingbot/core/utils/test_market_price.py)

</details>



This page documents the two Binance connector implementations in Hummingbot: the spot connector (`BinanceExchange`) and the perpetual futures connector (`BinancePerpetualDerivative`). It covers their internal structure, authentication mechanism, order book and user stream data sources, order lifecycle, and how the two connectors share common patterns while differing in their handling of positions, funding, and user stream setup.

For the abstract base classes that both connectors inherit from, see [Connector Architecture](#4.1). For the strategy layer that uses these connectors, see [Strategy Framework](#2.4).

---

## Directory Layout

| Connector | Directory |
|---|---|
| Binance Spot | `hummingbot/connector/exchange/binance/` |
| Binance Perpetual | `hummingbot/connector/derivative/binance_perpetual/` |

**Key files per connector:**

| Role | Spot | Perpetual |
|---|---|---|
| Main connector class | `binance_exchange.py` | `binance_perpetual_derivative.py` |
| Authentication | `binance_auth.py` | `binance_perpetual_auth.py` |
| Order book data source | `binance_api_order_book_data_source.py` | `binance_perpetual_api_order_book_data_source.py` |
| User stream data source | `binance_api_user_stream_data_source.py` | `binance_perpetual_user_stream_data_source.py` |
| Constants | `binance_constants.py` | `binance_perpetual_constants.py` |
| REST/WS factory | `binance_web_utils.py` | `binance_perpetual_web_utils.py` |
| Config + fee defaults | `binance_utils.py` | `binance_perpetual_utils.py` |

---

## Class Hierarchy

**Diagram: Binance connector class relationships**

```mermaid
classDiagram
    class ExchangePyBase {
        <<abstract>>
    }
    class PerpetualDerivativePyBase {
        <<abstract>>
    }
    class BinanceExchange {
        +api_key
        +secret_key
        +_domain
        +supported_order_types()
        +_user_stream_event_listener()
        +_update_order_fills_from_trades()
    }
    class BinancePerpetualDerivative {
        +binance_perpetual_api_key
        +binance_perpetual_secret_key
        +_position_mode
        +supported_position_modes()
        +_process_user_stream_event()
        +_update_positions()
        +_fetch_last_fee_payment()
    }
    class BinanceAuth {
        +api_key
        +secret_key
        +time_provider TimeSynchronizer
        +rest_authenticate()
        +generate_ws_subscribe_params()
        +header_for_authentication()
    }
    class BinancePerpetualAuth {
        +api_key
        +api_secret
        +time_provider TimeSynchronizer
        +rest_authenticate()
        +header_for_authentication()
    }
    class BinanceAPIOrderBookDataSource {
        +TRADE_STREAM_ID=1
        +DIFF_STREAM_ID=2
        +_subscribe_channels()
        +subscribe_to_trading_pair()
    }
    class BinancePerpetualAPIOrderBookDataSource {
        +get_funding_info()
        +_subscribe_channels()
        +subscribe_to_trading_pair()
    }
    class BinanceAPIUserStreamDataSource {
        +_connected_websocket_assistant()
        +_subscribe_channels()
        +_process_event_message()
    }
    class BinancePerpetualUserStreamDataSource {
        +LISTEN_KEY_KEEP_ALIVE_INTERVAL=1800
        +_get_listen_key()
        +_ping_listen_key()
        +_manage_listen_key_task_loop()
    }

    ExchangePyBase <|-- BinanceExchange
    PerpetualDerivativePyBase <|-- BinancePerpetualDerivative
    BinanceExchange --> BinanceAuth
    BinanceExchange --> BinanceAPIOrderBookDataSource
    BinanceExchange --> BinanceAPIUserStreamDataSource
    BinancePerpetualDerivative --> BinancePerpetualAuth
    BinancePerpetualDerivative --> BinancePerpetualAPIOrderBookDataSource
    BinancePerpetualDerivative --> BinancePerpetualUserStreamDataSource
```

Sources: [hummingbot/connector/exchange/binance/binance_exchange.py:30-50](), [hummingbot/connector/derivative/binance_perpetual/binance_perpetual_derivative.py:38-62]()

---

## Spot Connector: `BinanceExchange`

### Authentication

`BinanceAuth` ([hummingbot/connector/exchange/binance/binance_auth.py]()) implements the authentication logic and uses HMAC-SHA256 to sign requests.

- **REST requests**: `rest_authenticate()` appends `timestamp` and `signature` to query parameters (GET) or form body (POST). The `X-MBX-APIKEY` header is set via `header_for_authentication()`.
- **WebSocket API**: `generate_ws_subscribe_params()` produces a signed params dict for the `userDataStream.subscribe.signature` WS API method.
- **Time synchronization**: The `time_provider` is a `TimeSynchronizer` instance. Time-related errors (Binance error code `-1021`) are detected in `_is_request_exception_related_to_time_synchronizer()` and trigger a re-sync.

### Configuration

`BinanceConfigMap` ([hummingbot/connector/exchange/binance/binance_utils.py]()) defines the required fields for the connector.

| Field | Description |
|---|---|
| `binance_api_key` | API key (encrypted at rest) |
| `binance_api_secret` | API secret (encrypted at rest) |

The connector supports two domains: `"com"` (default) and `"us"`. The `name` property returns `"binance"` for `"com"` and `"binance_us"` for `"us"` [hummingbot/connector/exchange/binance/binance_exchange.py:68-72]().

Client order ID prefix: `"x-MG43PCSN"`, max length: 32 [hummingbot/connector/exchange/binance/binance_constants.py:6-7]().

### Order Book Data Source: `BinanceAPIOrderBookDataSource`

[hummingbot/connector/exchange/binance/binance_api_order_book_data_source.py]()

**WebSocket endpoint**: `wss://stream.binance.{domain}:9443/ws` [hummingbot/connector/exchange/binance/binance_api_order_book_data_source.py:109-110]()

**Subscribed streams on connect:**

| Stream | Subscription ID | Purpose |
|---|---|---|
| `{symbol}@trade` | 1 (`TRADE_STREAM_ID`) | Individual trade events |
| `{symbol}@depth@100ms` | 2 (`DIFF_STREAM_ID`) | 100ms order book diffs |

**Routing**: `_channel_originating_message()` inspects the `"e"` field to distinguish `depthUpdate` from `trade` events [hummingbot/connector/exchange/binance/binance_api_order_book_data_source.py:137-143]().

**Snapshots**: Fetched from `GET /api/v3/depth?symbol={symbol}&limit=1000`. `_order_book_snapshot()` delegates to `BinanceOrderBook.snapshot_message_from_exchange()` [hummingbot/connector/exchange/binance/binance_api_order_book_data_source.py:113-121]().

### User Stream Data Source: `BinanceAPIUserStreamDataSource`

[hummingbot/connector/exchange/binance/binance_api_user_stream_data_source.py]()

The spot connector uses the **Binance WebSocket API** (not the listen key approach used by the perpetual connector).

- **Endpoint**: `wss://ws-api.binance.{domain}:443/ws-api/v3` (`WSS_API_URL`) [hummingbot/connector/exchange/binance/binance_api_user_stream_data_source.py:37-38]()
- **Subscription**: Sends `userDataStream.subscribe.signature` with params from `BinanceAuth.generate_ws_subscribe_params()` [hummingbot/connector/exchange/binance/binance_api_user_stream_data_source.py:43-51]()
- **Response unwrapping**: Events arrive wrapped as `{"subscriptionId": N, "event": {...}}`. `_process_event_message()` unwraps them before queuing [hummingbot/connector/exchange/binance/binance_api_user_stream_data_source.py:73-74]().

### Order Lifecycle

**Placing orders** (`_place_order`): POST to `/api/v3/order`. Parameters include `symbol`, `side`, `quantity`, `type`, `newClientOrderId`. For `LIMIT` orders, adds `timeInForce: GTC` [hummingbot/connector/exchange/binance/binance_exchange.py:171-211]().

**Canceling orders** (`_place_cancel`): DELETE to `/api/v3/order` using `origClientOrderId`. Returns `True` if the response status is `"CANCELED"` [hummingbot/connector/exchange/binance/binance_exchange.py:213-225]().

---

## Perpetual Connector: `BinancePerpetualDerivative`

### Authentication

`BinancePerpetualAuth` ([hummingbot/connector/derivative/binance_perpetual/binance_perpetual_auth.py]()) is structurally similar to the spot version: HMAC-SHA256 signature over query parameters or body, with `X-MBX-APIKEY` header.

### Order Book Data Source: `BinancePerpetualAPIOrderBookDataSource`

[hummingbot/connector/derivative/binance_perpetual/binance_perpetual_api_order_book_data_source.py]()

Extends `PerpetualAPIOrderBookDataSource` to add funding info handling.

**Subscribed streams:**

| Stream suffix | Queue key | Purpose |
|---|---|---|
| `@depth` | `DIFF_STREAM_ID` | Order book diffs |
| `@aggTrade` | `TRADE_STREAM_ID` | Aggregated trades |
| `@markPrice` | `FUNDING_INFO_STREAM_ID` | Mark price + funding rate |

**Funding info** (`get_funding_info`): REST GET to `CONSTANTS.MARK_PRICE_URL` returns `indexPrice`, `markPrice`, `nextFundingTime`, and `lastFundingRate` [hummingbot/connector/derivative/binance_perpetual/binance_perpetual_api_order_book_data_source.py:55-64]().

### User Stream Data Source: `BinancePerpetualUserStreamDataSource`

[hummingbot/connector/derivative/binance_perpetual/binance_perpetual_user_stream_data_source.py]()

Unlike the spot connector, the perpetual connector uses the **listen key** mechanism.

**Diagram: Perpetual listen key lifecycle**

```mermaid
sequenceDiagram
    participant PUSS as ["BinancePerpetualUserStreamDataSource"]
    participant REST as ["REST API (fapi/v1/listenKey)"]
    participant WS as ["WebSocket (wss+listenKey)"]

    PUSS->>+REST: "POST /listenKey (header_for_authentication)"
    REST-->>-PUSS: "{'listenKey': '...'}"
    PUSS->>PUSS: "_listen_key_initialized_event.set()"
    PUSS->>WS: "connect(wss_url + listenKey)"
    loop "every LISTEN_KEY_KEEP_ALIVE_INTERVAL (1800s)"
        PUSS->>+REST: "PUT /listenKey?listenKey=..."
        REST-->>-PUSS: "200 OK"
    end
    note over PUSS: "On failure: reset key, reconnect"
```

Sources: [hummingbot/connector/derivative/binance_perpetual/binance_perpetual_user_stream_data_source.py:107-175]()

Key constants and behaviors:

| Constant | Value | Purpose |
|---|---|---|
| `LISTEN_KEY_KEEP_ALIVE_INTERVAL` | 1800s | Ping interval [hummingbot/connector/derivative/binance_perpetual/binance_perpetual_user_stream_data_source.py:22]() |
| `HEARTBEAT_TIME_INTERVAL` | 30.0s | WS keepalive [hummingbot/connector/derivative/binance_perpetual/binance_perpetual_user_stream_data_source.py:23]() |
| `LISTEN_KEY_RETRY_INTERVAL` | 5.0s | Retry on failure [hummingbot/connector/derivative/binance_perpetual/binance_perpetual_user_stream_data_source.py:24]() |

### Order Placement and Position Modes

`_place_order()` builds the request for `CONSTANTS.ORDER_URL` [hummingbot/connector/derivative/binance_perpetual/binance_perpetual_derivative.py:230-278]().

In **HEDGE** mode, `positionSide` is set based on the combination of `trade_type` and `position_action`. The connector supports both `ONEWAY` and `HEDGE` modes [hummingbot/connector/derivative/binance_perpetual/binance_perpetual_derivative.py:122-126]().

### User Stream Event Processing

`_process_user_stream_event()` ([hummingbot/connector/derivative/binance_perpetual/binance_perpetual_derivative.py:381-487]()):

**Diagram: Perpetual user stream event routing**

```mermaid
flowchart TD
    E["event_message"] --> ET{"event_type (e field)"}
    ET -->|"ORDER_TRADE_UPDATE"| OTU["Parse order_message (o)"]
    ET -->|"ACCOUNT_UPDATE"| AU["Parse update_data (a)"]
    ET -->|"MARGIN_CALL"| MC["Log margin warning"]

    OTU --> TID{"trade_id != 0"}
    TID -->|"yes"| TU["Build TradeUpdate\nPositionAction from positionSide+trade_type\n_order_tracker.process_trade_update()"]
    TID -->|"no"| OU["Build OrderUpdate only"]
    TU --> OU
    OU["Build OrderUpdate\n_order_tracker.process_order_update()"]

    AU --> BAL["Update _account_balances\nfrom B array"]
    AU --> POS{"Position amount == 0?"}
    POS -->|"yes"| RPOS["_perpetual_trading.remove_position()"]
    POS -->|"no"| UPOS["position.update_position() or _update_positions()"]
```

Sources: [hummingbot/connector/derivative/binance_perpetual/binance_perpetual_derivative.py:381-487]()

### Position Management

`_update_positions()` polls `CONSTANTS.POSITION_INFORMATION_URL` and reconstructs `Position` objects. Each position is identified by `(trading_pair, PositionSide)` [hummingbot/connector/derivative/binance_perpetual/binance_perpetual_derivative.py:594-621]().

### Funding Payments

`_fetch_last_fee_payment()` ([hummingbot/connector/derivative/binance_perpetual/binance_perpetual_derivative.py:774-798]()) queries `CONSTANTS.GET_INCOME_HISTORY_URL` with `incomeType=FUNDING_FEE` to return the most recent funding payment records.

---

## Common Patterns and Key Differences

**Diagram: WebSocket channel subscription comparison**

```mermaid
flowchart LR
    subgraph "BinanceExchange (spot)"
        OBS["BinanceAPIOrderBookDataSource\n_subscribe_channels()"]
        USS["BinanceAPIUserStreamDataSource\n_subscribe_channels()\nuserDataStream.subscribe.signature"]
        OBS -->|"id=1"| T1["@trade"]
        OBS -->|"id=2"| D1["@depth@100ms"]
        USS -->|"WSS_API_URL"| WA["WS API\nwss://ws-api.binance.com:443/ws-api/v3"]
    end
    subgraph "BinancePerpetualDerivative"
        POBS["BinancePerpetualAPIOrderBookDataSource\n_subscribe_channels()"]
        PUSS["BinancePerpetualUserStreamDataSource\n_connected_websocket_assistant()"]
        POBS -->|"DIFF_STREAM_ID"| D2["@depth"]
        POBS -->|"TRADE_STREAM_ID"| T2["@aggTrade"]
        POBS -->|"FUNDING_INFO_STREAM_ID"| F["@markPrice"]
        PUSS -->|"listen key in URL"| LK["wss://fstream.binance.com/ws/LISTENKEY"]
    end
```

Sources: [hummingbot/connector/exchange/binance/binance_api_order_book_data_source.py:68-105](), [hummingbot/connector/exchange/binance/binance_api_user_stream_data_source.py:35-63](), [hummingbot/connector/derivative/binance_perpetual/binance_perpetual_api_order_book_data_source.py:96-124](), [hummingbot/connector/derivative/binance_perpetual/binance_perpetual_user_stream_data_source.py:52-110]()

**Shared behaviors:**
- Both connectors detect timestamp errors via Binance error code `-1021` and surface them to `TimeSynchronizer` through `_is_request_exception_related_to_time_synchronizer()` [hummingbot/connector/exchange/binance/binance_exchange.py:121-125](), [hummingbot/connector/derivative/binance_perpetual/binance_perpetual_derivative.py:136-140]().
- Cancel operations are synchronous (`is_cancel_request_in_exchange_synchronous = True`).
- Order-not-found error codes: `-2013` / `"Order does not exist."` for status checks; `-2011` / `"Unknown order sent."` for cancellations [hummingbot/connector/exchange/binance/binance_exchange.py:127-135](), [hummingbot/connector/derivative/binance_perpetual/binance_perpetual_derivative.py:142-150]().

---

# Page: Bybit Perpetual Connector

# Bybit Perpetual Connector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_api_order_book_data_source.py](hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_api_order_book_data_source.py)
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_auth.py](hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_auth.py)
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_constants.py](hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_constants.py)
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_derivative.py](hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_derivative.py)
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_user_stream_data_source.py](hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_user_stream_data_source.py)
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_utils.py](hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_utils.py)
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_web_utils.py](hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_web_utils.py)
- [hummingbot/connector/exchange/bybit/bybit_api_order_book_data_source.py](hummingbot/connector/exchange/bybit/bybit_api_order_book_data_source.py)
- [hummingbot/connector/exchange/bybit/bybit_api_user_stream_data_source.py](hummingbot/connector/exchange/bybit/bybit_api_user_stream_data_source.py)
- [hummingbot/connector/exchange/bybit/bybit_auth.py](hummingbot/connector/exchange/bybit/bybit_auth.py)
- [hummingbot/connector/exchange/bybit/bybit_constants.py](hummingbot/connector/exchange/bybit/bybit_constants.py)
- [hummingbot/connector/exchange/bybit/bybit_exchange.py](hummingbot/connector/exchange/bybit/bybit_exchange.py)
- [hummingbot/connector/exchange/bybit/bybit_order_book.py](hummingbot/connector/exchange/bybit/bybit_order_book.py)
- [hummingbot/connector/exchange/bybit/bybit_utils.py](hummingbot/connector/exchange/bybit/bybit_utils.py)
- [hummingbot/connector/exchange/bybit/bybit_web_utils.py](hummingbot/connector/exchange/bybit/bybit_web_utils.py)
- [test/hummingbot/connector/derivative/bybit_perpetual/test_bybit_perpetual_api_order_book_data_source.py](test/hummingbot/connector/derivative/bybit_perpetual/test_bybit_perpetual_api_order_book_data_source.py)
- [test/hummingbot/connector/derivative/bybit_perpetual/test_bybit_perpetual_auth.py](test/hummingbot/connector/derivative/bybit_perpetual/test_bybit_perpetual_auth.py)
- [test/hummingbot/connector/derivative/bybit_perpetual/test_bybit_perpetual_derivative.py](test/hummingbot/connector/derivative/bybit_perpetual/test_bybit_perpetual_derivative.py)
- [test/hummingbot/connector/derivative/bybit_perpetual/test_bybit_perpetual_user_stream_data_source.py](test/hummingbot/connector/derivative/bybit_perpetual/test_bybit_perpetual_user_stream_data_source.py)
- [test/hummingbot/connector/derivative/bybit_perpetual/test_bybit_perpetual_utils.py](test/hummingbot/connector/derivative/bybit_perpetual/test_bybit_perpetual_utils.py)
- [test/hummingbot/connector/exchange/bybit/test_bybit_api_order_book_data_source.py](test/hummingbot/connector/exchange/bybit/test_bybit_api_order_book_data_source.py)
- [test/hummingbot/connector/exchange/bybit/test_bybit_api_user_stream_data_source.py](test/hummingbot/connector/exchange/bybit/test_bybit_api_user_stream_data_source.py)
- [test/hummingbot/connector/exchange/bybit/test_bybit_auth.py](test/hummingbot/connector/exchange/bybit/test_bybit_auth.py)
- [test/hummingbot/connector/exchange/bybit/test_bybit_exchange.py](test/hummingbot/connector/exchange/bybit/test_bybit_exchange.py)
- [test/hummingbot/connector/exchange/bybit/test_bybit_web_utils.py](test/hummingbot/connector/exchange/bybit/test_bybit_web_utils.py)

</details>



## Purpose and Scope

The Bybit Perpetual Connector enables Hummingbot to trade perpetual futures contracts on the Bybit exchange. The main class, `BybitPerpetualDerivative`, extends `PerpetualDerivativePyBase` and provides access to both linear perpetuals (USDT-settled) and inverse perpetuals (coin-settled) markets through Bybit's v5 API. [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_derivative.py:37-60]()

This document covers the connector's architecture, authentication mechanism, market-specific handling, WebSocket connection management (including dynamic subscription), status polling loop, order lifecycle, position tracking, and rate limiting strategy.

Sources: [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_derivative.py:37-60]()

---

## Connector Architecture

The Bybit Perpetual connector is organized around a main derivative class that delegates specialized responsibilities to data sources and authentication components. The connector distinguishes between linear and inverse perpetual markets throughout its implementation.

**Class Responsibilities:**

| Class | File | Role |
|-------|------|------|
| `BybitPerpetualDerivative` | `bybit_perpetual_derivative.py` | Main connector; order placement, position tracking, balance, polling loop [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_derivative.py:37-320]() |
| `BybitPerpetualAPIOrderBookDataSource` | `bybit_perpetual_api_order_book_data_source.py` | Public WebSocket subscriptions; order book, trades, funding info [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_api_order_book_data_source.py:24-40]() |
| `BybitPerpetualUserStreamDataSource` | `bybit_perpetual_user_stream_data_source.py` | Private WebSocket; order updates, positions, executions, wallet [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_user_stream_data_source.py:17-31]() |
| `BybitPerpetualAuth` | `bybit_perpetual_auth.py` | HMAC-SHA256 REST and WebSocket authentication [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_auth.py:12-109]() |
| `bybit_perpetual_web_utils` | `bybit_perpetual_web_utils.py` | `build_api_factory()`, `build_rate_limits()`, URL helpers |
| `bybit_perpetual_constants` | `bybit_perpetual_constants.py` | Endpoint paths, WebSocket URLs, order states, rate limit IDs [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_constants.py:1-168]() |
| `bybit_perpetual_utils` | `bybit_perpetual_utils.py` | `is_linear_perpetual()`, `get_linear_non_linear_split()`, config maps [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_utils.py:1-125]() |

**Component Dependency Diagram:**

Title: Bybit Perpetual Connector Component Architecture
```mermaid
graph TB
    BPD["BybitPerpetualDerivative\n(extends PerpetualDerivativePyBase)"]

    subgraph "DataSources"
        OBDS["BybitPerpetualAPIOrderBookDataSource\n_linear_ws_assistant\n_non_linear_ws_assistant"]
        USDS["BybitPerpetualUserStreamDataSource\n_ws_assistants: List[WSAssistant]"]
    end

    subgraph "AuthAndUtils"
        AUTH["BybitPerpetualAuth\nrest_authenticate()\ngenerate_ws_auth_message()"]
        WU["bybit_perpetual_web_utils\nbuild_api_factory()\nbuild_rate_limits()\nget_rest_url_for_endpoint()"]
    end

    subgraph "Config"
        C["bybit_perpetual_constants\nREST_URLS, WSS_*_URLS\nORDER_STATE, POSITION_MODE_MAP"]
        U["bybit_perpetual_utils\nis_linear_perpetual()\nget_linear_non_linear_split()\nBybitPerpetualConfigMap"]
    end

    BPD -->|"_create_order_book_data_source()"| OBDS
    BPD -->|"_create_user_stream_data_source()"| USDS
    BPD -->|"authenticator property"| AUTH
    BPD -->|"_create_web_assistants_factory()"| WU

    OBDS --> C
    USDS --> C
    AUTH --> C
    WU --> C
    WU --> U

    OBDS -->|"WSS_LINEAR_PUBLIC_URLS\nWSS_NON_LINEAR_PUBLIC_URLS"| PubWS["Bybit Public WebSockets\nv5/public/linear\nv5/public/inverse"]
    USDS -->|"WSS_LINEAR_PRIVATE_URLS"| PrivWS["Bybit Private WebSocket\nv5/private"]
```

Sources:
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_derivative.py:37-320]()
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_api_order_book_data_source.py:24-40]()
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_user_stream_data_source.py:17-31]()
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_constants.py:1-168]()

---

## Linear vs Inverse Perpetual Markets

Bybit offers two types of perpetual contracts: **linear perpetuals** (USDT-settled) and **inverse perpetuals** (coin-settled like BTC-USD). The connector determines market type based on the quote asset and routes requests accordingly. [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_utils.py:47-52]()

| Aspect | Linear Perpetuals | Inverse Perpetuals |
|--------|-------------------|-------------------|
| **Quote Asset** | USDT | USD (coin-settled) |
| **Example Trading Pair** | BTC-USDT | BTC-USD |
| **Category Parameter** | `"linear"` | `"inverse"` |
| **Public WebSocket URL** | `wss://stream.bybit.com/v5/public/linear` | `wss://stream.bybit.com/v5/public/inverse` |
| **Position Modes** | ONEWAY, HEDGE | ONEWAY only |
| **Collateral Token** | Quote asset (USDT) | Base asset (BTC, ETH, etc.) |

The `is_linear_perpetual()` function determines market type: [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_utils.py:47-52]()

```python
def is_linear_perpetual(trading_pair: str) -> bool:
    _, quote_asset = split_hb_trading_pair(trading_pair)
    return quote_asset == "USDT"
```

Title: Market Type Routing Logic
```mermaid
graph LR
    TradingPair["Trading Pair<br/>(e.g., BTC-USDT, ETH-USD)"]
    
    Check{{"is_linear_perpetual()?<br/>Check quote asset"}}
    
    Linear["Linear Market<br/>category='linear'<br/>WebSocket: /v5/public/linear"]
    Inverse["Inverse Market<br/>category='inverse'<br/>WebSocket: /v5/public/inverse"]
    
    API_Req["API Request<br/>with category parameter"]
    
    TradingPair --> Check
    Check -->|"quote == USDT"| Linear
    Check -->|"quote != USDT"| Inverse
    Linear --> API_Req
    Inverse --> API_Req
```

Sources:
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_utils.py:47-52]()
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_derivative.py:94-104]()
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_constants.py:14-24]()

---

## Authentication

The `BybitPerpetualAuth` class implements HMAC-SHA256 signature-based authentication for both REST API and WebSocket connections. [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_auth.py:12-109]()

### REST Authentication

For authenticated REST requests, the following headers are added: [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_auth.py:55-70]()

| Header | Description |
|--------|-------------|
| `X-BAPI-API-KEY` | API key |
| `X-BAPI-TIMESTAMP` | Current timestamp in milliseconds |
| `X-BAPI-SIGN` | HMAC-SHA256 signature |
| `X-BAPI-SIGN-TYPE` | Signature type (always `"2"`) |
| `X-BAPI-RECV-WINDOW` | Request validity window (`50000` ms) |

**Signature Generation for REST:**
- **GET requests:** `signature = HMAC_SHA256(timestamp + api_key + recv_window + urlencode(params))` [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_auth.py:77]()
- **POST requests:** `signature = HMAC_SHA256(timestamp + api_key + recv_window + json_payload)` [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_auth.py:79]()

### WebSocket Authentication

WebSocket connections to private channels require an initial `auth` operation message: [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_auth.py:102-106]()

```json
{
  "op": "auth",
  "args": [api_key, expires, signature]
}
```
Where `signature` = `HMAC_SHA256(secret, "GET/realtime" + expires)`. [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_auth.py:87-93]()

Sources:
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_auth.py:12-109]()
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_constants.py:27-33]()

---

## WebSocket Connection Management

The connector maintains separate WebSocket connections for public and private data, splitting public connections by market type (linear vs inverse). [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_api_order_book_data_source.py:75-102]()

### Multi-Market WebSocket Architecture

Title: WebSocket Connection and Subscription Flow
```mermaid
graph TB
    subgraph "BybitPerpetualAPIOrderBookDataSource"
        LFS["listen_for_subscriptions()"]
        Split["get_linear_non_linear_split(trading_pairs)"]
        LFS --> Split

        Split -->|"linear_trading_pairs"| LinearTask["_listen_for_subscriptions_on_url()\nis_linear=True\nWSS_LINEAR_PUBLIC_URLS"]
        Split -->|"non_linear_trading_pairs"| InverseTask["_listen_for_subscriptions_on_url()\nis_linear=False\nWSS_NON_LINEAR_PUBLIC_URLS"]

        LinearTask --> LWS["_linear_ws_assistant: WSAssistant\nSubscribes: publicTrade, orderbook.200, tickers"]
        InverseTask --> IWS["_non_linear_ws_assistant: WSAssistant\nSubscribes: publicTrade, orderbook.200, tickers"]
    end

    subgraph "BybitPerpetualUserStreamDataSource"
        LUS["listen_for_user_stream()"]
        LUS --> CWA["_connected_websocket_assistant()\nWSS_LINEAR_PRIVATE_URLS"]
        CWA --> Auth["_authenticate_connection()\ngenerate_ws_auth_message()"]
        Auth --> SubCh["_subscribe_channels()\norder, position, execution, wallet"]
    end
```

### Dynamic Trading Pair Subscription

`BybitPerpetualAPIOrderBookDataSource` supports adding trading pairs at runtime via `subscribe_to_trading_pair()`. This method reuses the stored `_linear_ws_assistant` or `_non_linear_ws_assistant` references to send new subscription payloads. [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_api_order_book_data_source.py:363-380]()

Sources:
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_api_order_book_data_source.py:75-138]()
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_api_order_book_data_source.py:363-466]()
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_user_stream_data_source.py:44-127]()

---

## Status Polling Loop

`_status_polling_loop_fetch_updates()` runs four coroutines concurrently via `safe_gather()` to maintain state consistency. [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_derivative.py:321-331]()

| Method | Endpoint | Purpose |
|--------|----------|---------|
| `_update_trade_history()` | `execution/list` | Poll fill history since `_last_trade_history_timestamp` [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_derivative.py:382-401]() |
| `_update_order_status()` | `order/realtime` | Query status for each order in `in_flight_orders` [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_derivative.py:352-380]() |
| `_update_balances()` | `wallet-balance` | Refresh equity and withdrawable balances [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_derivative.py:403-434]() |
| `_update_positions()` | `position/list` | Refresh `_perpetual_trading` position map [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_derivative.py:333-350]() |

Sources:
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_derivative.py:321-401]()

---

## Order Lifecycle

### Order Placement

The `_place_order()` method constructs order parameters based on market type and position action. It determines the `positionIdx` required by Bybit's API: [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_derivative.py:214-255]()

| Position Mode | Trade Type | Position Action | positionIdx |
|--------------|------------|-----------------|-------------|
| ONEWAY | Any | Any | 0 [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_constants.py:39]() |
| HEDGE | BUY | OPEN | 1 (Long) [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_constants.py:40]() |
| HEDGE | SELL | OPEN | 2 (Short) [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_constants.py:41]() |

### Order State Mapping

| Bybit Status | Hummingbot OrderState |
|--------------|----------------------|
| `Created`, `New` | `OPEN` |
| `Filled` | `FILLED` |
| `PartiallyFilled` | `PARTIALLY_FILLED` |
| `Cancelled` | `CANCELED` |
| `Rejected` | `FAILED` |

Sources:
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_derivative.py:214-272]()
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_constants.py:39-41]()
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_constants.py:122-130]()

---

## Balance Management

Bybit's Unified Wallet requires querying total equity and available withdrawal amounts separately. [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_derivative.py:403-434]()

- **Total Equity:** Queried via `GET /v5/account/wallet-balance` with `accountType=UNIFIED`. This value is stored in `_account_balances`. [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_derivative.py:410-413]()
- **Available Balance:** Queried via `GET /v5/account/withdrawal` per coin. This value is stored in `_account_available_balances`. [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_derivative.py:426-429]()

WebSocket balance updates on the `wallet` topic are currently used to trigger a full REST balance refresh because the WebSocket payload lacks complete available balance data. [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_derivative.py:624-626]()

Sources:
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_derivative.py:403-434]()
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_derivative.py:624-626]()

---

## Rate Limiting

The connector implements a hierarchical rate limiting system. Global limits (GET/POST) are combined with market-specific bucket limits (Linear vs Non-Linear) and pair-specific endpoint limits. [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_constants.py:132-146]()

Title: Bybit Rate Limit Hierarchy
```mermaid
graph TB
    subgraph "Global Limits"
        GET_Global["GET_LIMIT_ID<br/>49 requests/second"]
        POST_Global["POST_LIMIT_ID<br/>19 requests/second"]
    end
    
    subgraph "Market-Specific Bucket Limits"
        Linear_100["LINEAR_PRIVATE_BUCKET_100<br/>100 requests/60s"]
        NonLinear_100["NON_LINEAR_PRIVATE_BUCKET_100<br/>100 requests/60s"]
    end
    
    subgraph "Pair-Specific Endpoints"
        Place_Order["PLACE_ACTIVE_ORDER<br/>-{trading_pair}"]
        Query_Order["QUERY_ACTIVE_ORDER<br/>-{trading_pair}"]
    end
    
    Place_Order -->|"links to"| POST_Global
    Place_Order -->|"links to"| Linear_100
    
    Query_Order -->|"links to"| GET_Global
```

Sources:
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_web_utils.py:135-423]()
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_constants.py:132-146]()

---

## Trading Rules

Trading rules are fetched from `v5/market/instruments-info`. The connector extracts `minOrderQty`, `maxOrderQty`, `tickSize`, `qtyStep`, and `minNotionalValue`. [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_derivative.py:698-727]()

**Collateral Token Logic:**
- For **Linear** markets: Collateral is the `quoteCoin` (e.g., USDT). [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_derivative.py:163]()
- For **Inverse** markets: Collateral is the `baseCoin` (e.g., BTC). [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_derivative.py:166]()

Sources:
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_derivative.py:698-727]()
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_derivative.py:162-168]()

---

## Configuration

The connector supports mainnet and testnet domains. [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_constants.py:10-24]()

| Domain | REST Base URL |
|--------|---------------|
| `bybit_perpetual_main` | `https://api.bybit.com/` |
| `bybit_perpetual_testnet` | `https://api-testnet.bybit.com/` |

Sources:
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_utils.py:64-125]()
- [hummingbot/connector/derivative/bybit_perpetual/bybit_perpetual_constants.py:10-24]()

---

# Page: XRPL Connector

# XRPL Connector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/connector/exchange/xrpl/xrpl_api_order_book_data_source.py](hummingbot/connector/exchange/xrpl/xrpl_api_order_book_data_source.py)
- [hummingbot/connector/exchange/xrpl/xrpl_api_user_stream_data_source.py](hummingbot/connector/exchange/xrpl/xrpl_api_user_stream_data_source.py)
- [hummingbot/connector/exchange/xrpl/xrpl_auth.py](hummingbot/connector/exchange/xrpl/xrpl_auth.py)
- [hummingbot/connector/exchange/xrpl/xrpl_constants.py](hummingbot/connector/exchange/xrpl/xrpl_constants.py)
- [hummingbot/connector/exchange/xrpl/xrpl_exchange.py](hummingbot/connector/exchange/xrpl/xrpl_exchange.py)
- [hummingbot/connector/exchange/xrpl/xrpl_order_book.py](hummingbot/connector/exchange/xrpl/xrpl_order_book.py)
- [hummingbot/connector/exchange/xrpl/xrpl_utils.py](hummingbot/connector/exchange/xrpl/xrpl_utils.py)
- [hummingbot/connector/exchange/xrpl/xrpl_web_utils.py](hummingbot/connector/exchange/xrpl/xrpl_web_utils.py)
- [hummingbot/connector/gateway/gateway_in_flight_order.py](hummingbot/connector/gateway/gateway_in_flight_order.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_amm.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_amm.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_api_order_book_data_source.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_api_order_book_data_source.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_api_user_stream_data_source.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_api_user_stream_data_source.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_auth.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_auth.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_balances.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_balances.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_base.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_base.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_cancel_order.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_cancel_order.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_network.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_network.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_order_status.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_order_status.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_place_order.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_place_order.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_pricing.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_pricing.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_trading_rules.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_trading_rules.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_order_book.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_order_book.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_submit_transaction.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_submit_transaction.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_utils.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_utils.py)
- [test/hummingbot/connector/gateway/test_gateway_in_flight_order.py](test/hummingbot/connector/gateway/test_gateway_in_flight_order.py)

</details>



## Purpose and Scope

This document describes the XRPL (XRP Ledger) connector implementation, which enables Hummingbot to trade on the XRP Ledger's native decentralized exchange. Unlike other DEX connectors that route through the Gateway middleware, the XRPL connector implements direct WebSocket connections to XRPL validator nodes using a high-performance worker pool architecture.

The XRPL connector supports:
- **Order book trading** with limit and market orders on XRPL's on-ledger DEX.
- **AMM (Automated Market Maker) operations** including swaps and liquidity provision.
- **Multi-node failover** with `XRPLNodePool` for automatic health monitoring.
- **Worker Pool Architecture** using `XRPLWorkerPoolManager` to prioritize and parallelize queries, transaction submissions, and verifications.
- **Transaction verification** with robust retry logic and ledger expiry checks.

---

## Connector Architecture Overview

The XRPL connector is implemented in the `XrplExchange` class, which extends `ExchangePyBase`. It manages node connections, order tracking, and transaction pipelines.

### Main Components Diagram

```mermaid
graph TB
    subgraph "Core Connector [hummingbot/connector/exchange/xrpl/xrpl_exchange.py]"
        XRPL["XrplExchange"]
        ORDER_TRACKER["XRPLOrderTracker [ClientOrderTracker]"]
        AUTH["XRPLAuth [hummingbot/connector/exchange/xrpl/xrpl_auth.py]"]
    end
    
    subgraph "Infrastructure & Concurrency"
        NODE_POOL["XRPLNodePool [hummingbot/connector/exchange/xrpl/xrpl_utils.py]"]
        WORKER_MANAGER["XRPLWorkerPoolManager [hummingbot/connector/exchange/xrpl/xrpl_worker_manager.py]"]
        TX_POOL["XRPLTransactionWorkerPool"]
        QUERY_POOL["XRPLQueryWorkerPool"]
        VERIFY_POOL["XRPLVerificationWorkerPool"]
        
        WORKER_MANAGER -->|manages| TX_POOL
        WORKER_MANAGER -->|manages| QUERY_POOL
        WORKER_MANAGER -->|manages| VERIFY_POOL
    end
    
    subgraph "Data Sources"
        OBDS["XRPLAPIOrderBookDataSource [hummingbot/connector/exchange/xrpl/xrpl_api_order_book_data_source.py]"]
        USDS["XRPLAPIUserStreamDataSource [hummingbot/connector/exchange/xrpl/xrpl_api_user_stream_data_source.py]"]
    end
    
    subgraph "Order Placement"
        STRATEGY_FACTORY["OrderPlacementStrategyFactory [hummingbot/connector/exchange/xrpl/xrpl_order_placement_strategy.py]"]
        LIMIT_STRATEGY["LimitOrderStrategy"]
        MARKET_STRATEGY["MarketOrderStrategy"]
        
        STRATEGY_FACTORY -->|creates| LIMIT_STRATEGY
        STRATEGY_FACTORY -->|creates| MARKET_STRATEGY
    end
    
    XRPL -->|manages| ORDER_TRACKER
    XRPL -->|uses| AUTH
    XRPL -->|uses| WORKER_MANAGER
    WORKER_MANAGER -->|uses| NODE_POOL
    XRPL -->|creates| OBDS
    XRPL -->|creates| USDS
    
    OBDS -->|queries via| QUERY_POOL
    USDS -->|queries via| QUERY_POOL
    XRPL -->|submits via| TX_POOL
    XRPL -->|verifies via| VERIFY_POOL
```

**Sources**: [hummingbot/connector/exchange/xrpl/xrpl_exchange.py:92-156](), [hummingbot/connector/exchange/xrpl/xrpl_exchange.py:124-130](), [hummingbot/connector/exchange/xrpl/xrpl_api_order_book_data_source.py:53-68](), [hummingbot/connector/exchange/xrpl/xrpl_api_user_stream_data_source.py:25-60]()

---

## Node Pool and Worker Management

The XRPL connector implements a sophisticated concurrency model to handle the asynchronous nature of the XRP Ledger while maintaining high throughput.

### Worker Pool Manager

The `XRPLWorkerPoolManager` organizes tasks into specialized pools to prevent slow queries from blocking critical transaction submissions.

| Pool Type | Class | Responsibility |
|-----------|-------|----------------|
| **Query** | `XRPLQueryWorkerPool` | General ledger queries (account info, order books, server state). |
| **Transaction** | `XRPLTransactionWorkerPool` | Submitting signed transactions (`OfferCreate`, `OfferCancel`, `AMMDeposit`). |
| **Verification** | `XRPLVerificationWorkerPool` | Polling for transaction inclusion in validated ledgers. |

**Sources**: [hummingbot/connector/exchange/xrpl/xrpl_exchange.py:124-130](), [hummingbot/connector/exchange/xrpl/xrpl_worker_manager.py:20-60](), [hummingbot/connector/exchange/xrpl/xrpl_worker_pool.py:75-78]()

### Multi-Node Pool

The `XRPLNodePool` manages a collection of `AsyncWebsocketClient` instances. It implements:
- **Health Monitoring**: Periodically checks node responsiveness using `health_check_interval` [hummingbot/connector/exchange/xrpl/xrpl_exchange.py:119-119]().
- **Bad Node Tracking**: Temporarily excludes nodes that return errors or time out [hummingbot/connector/exchange/xrpl/xrpl_api_order_book_data_source.py:105-120]().
- **Connection Management**: Configures timeouts and max connection ages [hummingbot/connector/exchange/xrpl/xrpl_exchange.py:120-121]().

---

## Order Placement and Transaction Flow

XRPL uses a multi-step process for order confirmation: submission, preliminary result, and final validation.

### Transaction Pipeline Diagram

```mermaid
sequenceDiagram
    participant XRPL as XrplExchange
    participant Manager as XRPLWorkerPoolManager
    participant TxPool as XRPLTransactionWorkerPool
    participant VerPool as XRPLVerificationWorkerPool
    participant Node as XRPL Node

    XRPL->>Manager: submit_transaction(OfferCreate, Priority.HIGH)
    Manager->>TxPool: enqueue(transaction)
    TxPool->>Node: submit(signed_tx)
    Node-->>TxPool: prelim_result (tesSUCCESS/terQUEUED)
    TxPool-->>XRPL: TransactionSubmitResult

    alt Result is Success/Queued
        XRPL->>Manager: verify_transaction(tx_hash)
        Manager->>VerPool: enqueue(tx_hash)
        loop Every 1s until validated
            VerPool->>Node: tx(tx_hash)
            Node-->>VerPool: validated: true/false
        end
        VerPool-->>XRPL: TransactionVerifyResult
    end
```

**Sources**: [hummingbot/connector/exchange/xrpl/xrpl_exchange.py:545-699](), [hummingbot/connector/exchange/xrpl/xrpl_worker_pool.py:71-74](), [hummingbot/connector/exchange/xrpl/xrpl_worker_pool.py:77-78]()

### Order Placement Strategies

The `OrderPlacementStrategyFactory` creates specialized handlers for different order types:
1. **Limit Orders**: Uses `OfferCreate` with `tfPassive` flag to prevent crossing existing offers [hummingbot/connector/exchange/xrpl/xrpl_constants.py:55-57]().
2. **Market Orders**: Uses `OfferCreate` with `tfImmediateOrCancel` flag for fill-or-kill behavior [hummingbot/connector/exchange/xrpl/xrpl_constants.py:58-58]().
3. **Slippage Control**: Market orders use `MARKET_ORDER_MAX_SLIPPAGE` (default 1%) to protect execution [hummingbot/connector/exchange/xrpl/xrpl_constants.py:65-65]().

---

## Data Sources: Polling and Subscriptions

The XRPL connector utilizes a hybrid approach for data retrieval to ensure reliability.

### Order Book Data Source (`XRPLAPIOrderBookDataSource`)
- **Dedicated Connections**: Order book subscriptions use dedicated WebSocket connections for each trading pair to ensure low-latency streaming [hummingbot/connector/exchange/xrpl/xrpl_api_order_book_data_source.py:29-42]().
- **Node Rotation**: Implements round-robin selection of node URLs for subscriptions, skipping nodes marked as bad [hummingbot/connector/exchange/xrpl/xrpl_api_order_book_data_source.py:94-125]().

### User Stream Data Source (`XRPLAPIUserStreamDataSource`)
The connector uses a **polling-based** user stream instead of standard subscriptions to avoid missed events during network instability.
- **Incremental Polling**: Periodically queries `AccountTx` starting from the `_last_ledger_index` [hummingbot/connector/exchange/xrpl/xrpl_api_user_stream_data_source.py:85-117]().
- **Deduplication**: Maintains a set and queue of `_seen_tx_hashes` to prevent processing the same transaction multiple times [hummingbot/connector/exchange/xrpl/xrpl_api_user_stream_data_source.py:63-68]().

**Sources**: [hummingbot/connector/exchange/xrpl/xrpl_api_order_book_data_source.py:75-81](), [hummingbot/connector/exchange/xrpl/xrpl_api_user_stream_data_source.py:25-38](), [hummingbot/connector/exchange/xrpl/xrpl_api_user_stream_data_source.py:160-185]()

---

## AMM Pool Operations

The XRPL connector supports native AMM functionality, allowing bots to act as liquidity providers.

| Operation | Implementation Method | XRPL Transaction Type |
|-----------|-----------------------|------------------------|
| **Get Pool Info** | `amm_get_pool_info` | `AMMInfo` |
| **Add Liquidity** | `amm_add_liquidity` | `AMMDeposit` |
| **Remove Liquidity** | `amm_remove_liquidity` | `AMMWithdraw` |

**Sources**: [hummingbot/connector/exchange/xrpl/xrpl_exchange.py:14-22](), [hummingbot/connector/exchange/xrpl/xrpl_utils.py:164-178]()

### Liquidity Provision Logic
When adding liquidity, the connector calculates the optimal ratio of assets based on current pool reserves.
1. `amm_get_pool_info` fetches current pool state including `lp_token` and `trading_fee` [hummingbot/connector/exchange/xrpl/xrpl_exchange.py:1273-1300]().
2. Transactions are signed and submitted via the `_worker_manager` to ensure sequence integrity.

---

## Authentication and Security

The `XRPLAuth` class manages the user's `Wallet` and supports multiple secret formats:
- **Seeds**: Classic Base58 seeds starting with 's' (supports SECP256K1 and ED25519) [hummingbot/connector/exchange/xrpl/xrpl_auth.py:42-44]().
- **Hex Private Keys**: 32-byte hex keys for `ED25519` (prefix 'ED') and `SECP256K1` (prefix '00') [hummingbot/connector/exchange/xrpl/xrpl_auth.py:17-41]().

**Sources**: [hummingbot/connector/exchange/xrpl/xrpl_auth.py:10-48]()

---

## Constants and Limits

| Constant | Value | Purpose |
|----------|-------|---------|
| `ONE_DROP` | 0.000001 | Smallest unit of XRP (1,000,000 drops = 1 XRP) [hummingbot/connector/exchange/xrpl/xrpl_constants.py:36](). |
| `HBOT_SOURCE_TAG_ID` | 19089388 | Identification tag for Hummingbot transactions [hummingbot/connector/exchange/xrpl/xrpl_constants.py:16](). |
| `LEDGER_OFFSET` | `_LEDGER_OFFSET * 2` | Safety margin for transaction expiry [hummingbot/connector/exchange/xrpl/xrpl_constants.py:80](). |
| `FEE_MULTIPLIER` | 3 | Multiplier for dynamic fees to ensure priority in busy ledgers [hummingbot/connector/exchange/xrpl/xrpl_constants.py:121](). |

**Sources**: [hummingbot/connector/exchange/xrpl/xrpl_constants.py:9-122]()

---

# Page: Paper Trade Exchange

# Paper Trade Exchange

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/connector/exchange/paper_trade/__init__.py](hummingbot/connector/exchange/paper_trade/__init__.py)
- [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pxd](hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pxd)
- [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx](hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx)
- [hummingbot/strategy/order_tracker.pxd](hummingbot/strategy/order_tracker.pxd)
- [hummingbot/strategy/order_tracker.pyx](hummingbot/strategy/order_tracker.pyx)
- [hummingbot/strategy/perpetual_market_making/perpetual_market_making.py](hummingbot/strategy/perpetual_market_making/perpetual_market_making.py)
- [hummingbot/strategy/strategy_base.pxd](hummingbot/strategy/strategy_base.pxd)
- [hummingbot/strategy/strategy_base.pyx](hummingbot/strategy/strategy_base.pyx)
- [hummingbot/strategy/strategy_py_base.pyx](hummingbot/strategy/strategy_py_base.pyx)
- [test/hummingbot/strategy/perpetual_market_making/test_perpetual_market_making.py](test/hummingbot/strategy/perpetual_market_making/test_perpetual_market_making.py)
- [test/hummingbot/strategy/test_order_tracker.py](test/hummingbot/strategy/test_order_tracker.py)

</details>



This page documents the `PaperTradeExchange` simulated connector: how it is constructed, how it manages balances and orders, and how it integrates with real market data to simulate realistic trade execution without sending real orders to an exchange.

For general connector architecture and the `ExchangeBase` class that `PaperTradeExchange` extends, see [Connector Architecture](#4.1). For the event system that paper trade fires into, see [Event System](#2.2).

---

## Overview

`PaperTradeExchange` ([hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx:143-180]()) is a fully functional `ExchangeBase` subclass that satisfies the same interface as any real exchange connector, but executes all orders against a locally-maintained balance sheet rather than a real exchange. It borrows a live `OrderBookTracker` from the corresponding real connector, so it observes the same real-time order book data that a live bot would use.

This design means strategies run unmodified against paper trade—there is no strategy-level awareness of whether the connector is real or simulated.

---

## Class Hierarchy

**Class hierarchy of PaperTradeExchange**

```mermaid
classDiagram
    class "NetworkIterator" {
        +c_tick()
        +c_start()
        +c_stop()
    }
    class "ConnectorBase" {
        +_account_balances
        +_account_available_balances
        +c_get_balance()
        +c_get_available_balance()
        +buy()
        +sell()
        +cancel()
    }
    class "ExchangeBase" {
        +_order_book_tracker
        +_budget_checker
        +c_get_price()
        +get_order_book()
        +order_book_bid_entries()
        +order_book_ask_entries()
    }
    class "PaperTradeExchange" {
        +TRADE_EXECUTION_DELAY
        +_bid_limit_orders
        +_ask_limit_orders
        +_queued_orders
        +_trading_pairs
        +_quantization_params
        +_budget_checker
        +c_buy()
        +c_sell()
        +c_execute_buy()
        +c_execute_sell()
        +c_process_market_orders()
        +c_process_crossed_limit_orders()
        +c_match_trade_to_limit_orders()
        +init_paper_trade_market()
    }
    "NetworkIterator" <|-- "ConnectorBase"
    "ConnectorBase" <|-- "ExchangeBase"
    "ExchangeBase" <|-- "PaperTradeExchange"
```

Sources: [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx:143-180](), [hummingbot/connector/exchange_base.py:1-20](), [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pxd:30-43]()

---

## Key Data Structures

### QuantizationParams

`QuantizationParams` is a Cython class that controls how prices and amounts are rounded for a given trading pair:

| Field | Type | Description |
|---|---|---|
| `trading_pair` | `str` | The trading pair this config applies to |
| `price_precision` | `int` | Total significant digits for price |
| `price_decimals` | `int` | Decimal places for price |
| `order_size_precision` | `int` | Total significant digits for order size |
| `order_size_decimals` | `int` | Decimal places for order size |

Sources: [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx:55-70](), [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pxd:21-28]()

### QueuedOrder

`QueuedOrder` is a lightweight Cython struct representing a pending market order that has been submitted but not yet executed:

| Field | Type | Description |
|---|---|---|
| `create_timestamp` | `double` | Clock time when the order was submitted |
| `_order_id` | `str` | Randomly generated order ID |
| `_is_buy` | `bint` | Buy or sell direction |
| `_trading_pair` | `str` | Trading pair |
| `_amount` | `Decimal` | Quantized order amount |

Sources: [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx:73-110]()

### Internal Limit Order Storage

Limit orders are stored in native C++ data structures for performance, declared in `paper_trade_exchange.pxd`:

```cpp
LimitOrders _bid_limit_orders;
LimitOrders _ask_limit_orders;
```

These are defined as `unordered_map[string, cpp_set[CPPLimitOrder]]`. Each key is a trading pair string; the value is a sorted set of `CPPLimitOrder` objects.

Sources: [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pxd:12-19](), [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pxd:32-33]()

---

## Construction and Initialization

**Factory and initialization flow for PaperTradeExchange**

```mermaid
sequenceDiagram
    participant "create_paper_trade_market()" as factory
    participant "get_order_book_tracker()" as gettracker
    participant "RealConnector" as real
    participant "PaperTradeExchange.__init__()" as init
    participant "init_paper_trade_market()" as initmarket
    participant "CompositeOrderBook" as ob

    factory->>gettracker: connector_name, trading_pairs
    gettracker->>real: non_trading_connector_instance_with_default_configuration()
    real-->>gettracker: connector_instance.order_book_tracker
    gettracker-->>factory: OrderBookTracker (live data)
    factory->>init: OrderBookTracker, target_market_class, exchange_name
    init->>init: set _budget_checker, _queued_orders, _quantization_params
    init->>init: add OrderBookMarketOrderFillListener
    Note over init: ready=False until OBT is populated
    init-->>factory: PaperTradeExchange instance
    Note over factory: ready property triggers init_paper_trade_market()
    factory->>initmarket: (called lazily on first ready check)
    initmarket->>ob: c_add_listener(ORDER_BOOK_TRADE_EVENT_TAG, OrderBookTradeListener)
    initmarket-->>factory: _paper_trade_market_initialized = True
```

The factory function `create_paper_trade_market()` ([hummingbot/connector/exchange/paper_trade/__init__.py:19-23]()) creates a `PaperTradeExchange` by:

1. Calling `get_order_book_tracker()` to instantiate the real connector in a non-trading mode and extract its `OrderBookTracker`.
2. Passing that tracker and the real connector class (as `target_market`) to `PaperTradeExchange.__init__()`.

The `CompositeOrderBook` (required type for paper trade order books) is set via the `order_book_create_function` on the data source before the tracker is passed in ([hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx:162]()).

`init_paper_trade_market()` runs lazily when `ready` is first `True`. It registers `OrderBookTradeListener` on every `CompositeOrderBook` so that real trade events drive limit order matching.

Sources: [hummingbot/connector/exchange/paper_trade/__init__.py:9-23](), [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx:154-180]()

---

## Order Processing

### Order ID Format

Order IDs are generated by `random_order_id()` ([hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx:186-188]()):

```
buy://PAIR/randomhex   (e.g. buy://BTC-USDT/3fa2c14e...)
sell://PAIR/randomhex
```

The `//` prefix is used in other parts of the codebase to identify an order as a paper order and skip age calculation or real exchange verification.

### Market Order Flow

**Market order lifecycle in PaperTradeExchange**

```mermaid
sequenceDiagram
    participant "Strategy" as strat
    participant "c_buy() / c_sell()" as entrypoint
    participant "_queued_orders (deque)" as queue
    participant "c_process_market_orders()" as processor
    participant "c_execute_buy() / c_execute_sell()" as executor
    participant "CompositeOrderBook.simulate_buy/sell()" as ob
    participant "BudgetChecker.populate_collateral_entries()" as budget
    participant "EventBus" as events

    strat->>entrypoint: buy(pair, amount, MARKET, price)
    entrypoint->>entrypoint: quantize amount
    entrypoint->>queue: append QueuedOrder(timestamp, order_id, is_buy, pair, amount)
    entrypoint->>events: trigger BuyOrderCreatedEvent (async)
    Note over entrypoint: returns order_id immediately

    Note over processor: called every clock tick
    processor->>processor: check timestamp >= create_timestamp + TRADE_EXECUTION_DELAY (5s)
    processor->>executor: c_execute_buy(order_id, pair, amount)
    executor->>ob: simulate_buy(amount) → buy_entries[]
    executor->>executor: compute weighted avg price
    executor->>budget: populate_collateral_entries(OrderCandidate)
    budget-->>executor: paid_amount, acquired_amount
    executor->>executor: check quote_balance >= paid_amount
    alt sufficient balance
        executor->>executor: c_set_balance(quote_asset, balance - paid)
        executor->>executor: c_set_balance(base_asset, balance + acquired)
        executor->>events: trigger OrderFilledEvent(s)
        executor->>events: trigger BuyOrderCompletedEvent
    else insufficient balance
        executor->>events: trigger MarketOrderFailureEvent
    end
```

The `TRADE_EXECUTION_DELAY` constant is `5.0` seconds ([hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx:144]()). Market orders sit in `_queued_orders` until this delay has elapsed, then `c_process_market_orders()` executes them.

Sources: [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx:144](), [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pxd:44-46]()

### Limit Order Flow

**Limit order lifecycle in PaperTradeExchange**

```mermaid
sequenceDiagram
    participant "Strategy" as strat
    participant "c_buy() / c_sell()" as entrypoint
    participant "_bid_limit_orders / _ask_limit_orders" as storage
    participant "OrderBookTradeListener" as listener
    participant "c_match_trade_to_limit_orders()" as matcher
    participant "c_process_crossed_limit_orders()" as crosschecker
    participant "c_process_limit_order()" as executor
    participant "EventBus" as events

    strat->>entrypoint: buy(pair, amount, LIMIT, price)
    entrypoint->>entrypoint: quantize price and amount
    entrypoint->>storage: insert CPPLimitOrder into _bid_limit_orders[pair]
    entrypoint->>events: trigger BuyOrderCreatedEvent (async)

    par Real trade arrives
        "CompositeOrderBook"-->>listener: OrderBookTradeEvent
        listener->>matcher: match_trade_to_limit_orders(event)
        matcher->>matcher: check price crosses existing limit orders
        matcher->>executor: c_process_limit_order(is_buy, map_ptr, it)
        executor->>events: trigger OrderFilledEvent
        executor->>events: trigger BuyOrderCompletedEvent
    and Tick-based cross check
        "Clock"-->>crosschecker: c_process_crossed_limit_orders()
        crosschecker->>crosschecker: compare best bid/ask from order book
        crosschecker->>executor: c_process_limit_order() if order crossed
    end
```

Limit orders are matched in two ways:

1. **Event-driven**: `OrderBookTradeListener` ([hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx:113-126]()) fires `c_match_trade_to_limit_orders()` whenever a real trade occurs in the order book.
2. **Tick-driven**: `c_process_crossed_limit_orders()` ([hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pxd:77]()) runs every clock tick and checks whether any resting limit orders have crossed the current order book spread.

Sources: [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx:113-126](), [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pxd:73-78]()

### Order Cancellation

Cancellation is handled by `c_cancel_order_from_orders_map()`. It searches both `_bid_limit_orders` and `_ask_limit_orders` for the matching `client_order_id` and fires `OrderCancelledEvent` on removal.

Sources: [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pxd:79-83]()

---

## Balance Management

`PaperTradeExchange` manages balances directly in `_account_balances` (a Python dict, keyed by uppercase currency symbol). Real-time balance updates are always on, so `get_available_balance()` is derived at call time from total balances minus currently locked amounts.

**Balance properties**

| Property | Description |
|---|---|
| `_account_balances` | Total balances, set via `c_set_balance()` |
| `on_hold_balances` | Computed from all active limit orders: buy orders lock quote, sell orders lock base |
| `available_balances` | `_account_balances - on_hold_balances` for each asset |

The `BudgetChecker` ([hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx:165]()) is used during market order execution to compute the precise `paid_amount` and `acquired_amount` inclusive of fees.

Balances are set externally via `set_balance()` (exposed as the Python wrapper of `c_set_balance()`), which is how the `balance` CLI command and test setups configure starting capital.

Sources: [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx:167-168](), [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pxd:47]()

---

## Fee Simulation

`PaperTradeExchange` uses `build_trade_fee()` ([hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx:46]()) to construct a fee object for each fill event. The fee is computed using the same fee schedule configured for the underlying real exchange name.

The `c_get_fee()` method delegates to the `estimate_fee` logic, ensuring paper trade fees match the connector's configured fee schema.

Sources: [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx:46](), [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pxd:48-55]()

---

## Event Emission

`PaperTradeExchange` emits the same `MarketEvent` values as real connectors, making it transparent to `StrategyBase` and any other event listeners.

| Event | Trigger |
|---|---|
| `BuyOrderCreatedEvent` | `c_buy()` called with any order type |
| `SellOrderCreatedEvent` | `c_sell()` called with any order type |
| `OrderFilledEvent` | Limit order matched or market order executed |
| `BuyOrderCompletedEvent` | Full fill on a buy order |
| `SellOrderCompletedEvent` | Full fill on a sell order |
| `OrderCancelledEvent` | `cancel()` or `cancel_all()` called |
| `MarketOrderFailureEvent` | Insufficient balance to execute market order |

`OrderBookMarketOrderFillListener` listens to `OrderFilled` events on the exchange itself and calls `order_book.record_filled_order()` to keep the `CompositeOrderBook` consistent ([hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx:127-141]()) during market order simulations.

Sources: [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx:145-152](), [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx:127-141]()

---

## Network and Readiness

| Property | Value |
|---|---|
| `check_network()` | Always returns `NetworkStatus.CONNECTED` |
| `ready` | `True` when the underlying `OrderBookTracker` is ready and all order books are populated |
| `display_name` | `"{exchange_name}_PaperTrade"` |
| `name` | `exchange_name` (the real exchange name, used for fee lookups) |

When `ready` transitions to `True` for the first time, `init_paper_trade_market()` is called to register listeners on each `CompositeOrderBook` and populate `_trading_pairs`.

Sources: [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx:169-170](), [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pxd:34]()

---

## Integration with Strategies

A paper trade connector is substituted for a real connector at start time by the application launcher. From the strategy's perspective, the interface is identical. The strategy calls `buy()`, `sell()`, and `cancel()` on whichever connector it was given.

**PaperTradeExchange integration with the application**

```mermaid
flowchart TD
    A["create_paper_trade_market()
    __init__.py"] --> B["PaperTradeExchange
    paper_trade_exchange.pyx"]
    B --> C["OrderBookTracker
    (real exchange, live data)"]
    B --> D["CompositeOrderBook
    per trading pair"]
    D --> E["OrderBookTradeListener
    → c_match_trade_to_limit_orders()"]
    B --> F["BudgetChecker
    budget_checker.py"]
    B --> G["_bid_limit_orders
    _ask_limit_orders
    (C++ unordered_map)"]
    B --> H["_queued_orders
    (deque of QueuedOrder)"]

    B --> I["MarketEvent bus"]
    I --> J["StrategyBase
    strategy_base.pyx"]

    L["Clock.c_tick()"] --> B
    B --> M["c_process_market_orders()"]
    B --> N["c_process_crossed_limit_orders()"]
```

Sources: [hummingbot/connector/exchange/paper_trade/__init__.py:19-23](), [hummingbot/connector/exchange/paper_trade/paper_trade_exchange.pyx:154-180](), [hummingbot/strategy/strategy_base.pyx:126-146]()

---

## Testing Support: MockPaperExchange

`MockPaperExchange` ([test/hummingbot/strategy/perpetual_market_making/test_perpetual_market_making.py:10]()) is a simplified version of `PaperTradeExchange` used across the test suite. It exposes methods like `set_balance()`, `set_quantization_param()`, and `set_balanced_order_book()` to fully control the connector's state in unit tests.

Tests import `QuantizationParams` directly from `paper_trade_exchange` to configure it:

```python
from hummingbot.connector.exchange.paper_trade.paper_trade_exchange import QuantizationParams
market.set_quantization_param(
    QuantizationParams("COINALPHA-HBOT", price_precision=6, price_decimals=2, ...)
)
```

Sources: [test/hummingbot/strategy/perpetual_market_making/test_perpetual_market_making.py:9](), [test/hummingbot/strategy/perpetual_market_making/test_perpetual_market_making.py:58-66]()

---

# Page: Hyperliquid Connector

# Hyperliquid Connector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_api_order_book_data_source.py](hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_api_order_book_data_source.py)
- [hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_auth.py](hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_auth.py)
- [hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_constants.py](hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_constants.py)
- [hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_derivative.py](hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_derivative.py)
- [hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_user_stream_data_source.py](hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_user_stream_data_source.py)
- [hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_utils.py](hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_utils.py)
- [hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_web_utils.py](hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_web_utils.py)
- [hummingbot/connector/exchange/hyperliquid/hyperliquid_api_order_book_data_source.py](hummingbot/connector/exchange/hyperliquid/hyperliquid_api_order_book_data_source.py)
- [hummingbot/connector/exchange/hyperliquid/hyperliquid_api_user_stream_data_source.py](hummingbot/connector/exchange/hyperliquid/hyperliquid_api_user_stream_data_source.py)
- [hummingbot/connector/exchange/hyperliquid/hyperliquid_auth.py](hummingbot/connector/exchange/hyperliquid/hyperliquid_auth.py)
- [hummingbot/connector/exchange/hyperliquid/hyperliquid_constants.py](hummingbot/connector/exchange/hyperliquid/hyperliquid_constants.py)
- [hummingbot/connector/exchange/hyperliquid/hyperliquid_exchange.py](hummingbot/connector/exchange/hyperliquid/hyperliquid_exchange.py)
- [hummingbot/connector/exchange/hyperliquid/hyperliquid_utils.py](hummingbot/connector/exchange/hyperliquid/hyperliquid_utils.py)
- [test/hummingbot/connector/derivative/hyperliquid_perpetual/test_hyperliquid_perpetual_api_order_book_data_source.py](test/hummingbot/connector/derivative/hyperliquid_perpetual/test_hyperliquid_perpetual_api_order_book_data_source.py)
- [test/hummingbot/connector/derivative/hyperliquid_perpetual/test_hyperliquid_perpetual_auth.py](test/hummingbot/connector/derivative/hyperliquid_perpetual/test_hyperliquid_perpetual_auth.py)
- [test/hummingbot/connector/derivative/hyperliquid_perpetual/test_hyperliquid_perpetual_derivative.py](test/hummingbot/connector/derivative/hyperliquid_perpetual/test_hyperliquid_perpetual_derivative.py)
- [test/hummingbot/connector/derivative/hyperliquid_perpetual/test_hyperliquid_perpetual_user_stream_data_source.py](test/hummingbot/connector/derivative/hyperliquid_perpetual/test_hyperliquid_perpetual_user_stream_data_source.py)
- [test/hummingbot/connector/derivative/hyperliquid_perpetual/test_hyperliquid_perpetual_utils.py](test/hummingbot/connector/derivative/hyperliquid_perpetual/test_hyperliquid_perpetual_utils.py)
- [test/hummingbot/connector/exchange/hyperliquid/test_hyperliquid_api_order_book_data_source.py](test/hummingbot/connector/exchange/hyperliquid/test_hyperliquid_api_order_book_data_source.py)
- [test/hummingbot/connector/exchange/hyperliquid/test_hyperliquid_auth.py](test/hummingbot/connector/exchange/hyperliquid/test_hyperliquid_auth.py)
- [test/hummingbot/connector/exchange/hyperliquid/test_hyperliquid_exchange.py](test/hummingbot/connector/exchange/hyperliquid/test_hyperliquid_exchange.py)
- [test/hummingbot/connector/exchange/hyperliquid/test_hyperliquid_user_stream_data_source.py](test/hummingbot/connector/exchange/hyperliquid/test_hyperliquid_user_stream_data_source.py)
- [test/hummingbot/connector/exchange/hyperliquid/test_hyperliquid_utils.py](test/hummingbot/connector/exchange/hyperliquid/test_hyperliquid_utils.py)

</details>



This page documents the Hyperliquid connector implementations in Hummingbot, covering both the **spot** connector (`HyperliquidExchange`) and the **perpetual** connector (`HyperliquidPerpetualDerivative`). Topics include connection modes, L1 action signing with Ethereum wallets, the `_NonceManager`, HIP-3 DEX market support, order book and user stream data sources, and rate oracle integration.

For a general explanation of how connectors fit into the architecture, see [Connector Architecture](#4.1). For the base classes these connectors extend, see [Exchange Connectors](#4).

---

## Directory Layout

| Path | Description |
|------|-------------|
| `hummingbot/connector/exchange/hyperliquid/` | Spot connector package |
| `hummingbot/connector/derivative/hyperliquid_perpetual/` | Perpetual connector package |

---

## Connector Class Hierarchy

**Connector Class Structure:**

```mermaid
classDiagram
    class "ExchangePyBase" {
    }
    class "PerpetualDerivativePyBase" {
    }
    class "HyperliquidExchange" {
        +coin_to_asset: Dict[str, int]
        +name_to_coin: Dict[str, str]
        +hyperliquid_address: str
        +_connection_mode: str
        +_use_vault: bool
    }
    class "HyperliquidPerpetualDerivative" {
        +coin_to_asset: Dict[str, int]
        +hyperliquid_perpetual_address: str
        +_connection_mode: str
        +_use_vault: bool
        +_enable_hip3_markets: bool
        +_dex_markets: List
        +_is_hip3_market: Dict
    }
    ExchangePyBase <|-- HyperliquidExchange
    PerpetualDerivativePyBase <|-- HyperliquidPerpetualDerivative
```

Sources: [hummingbot/connector/exchange/hyperliquid/hyperliquid_exchange.py:39-73](), [hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_derivative.py:38-75]()

---

## Connection Configuration

### Connection Modes

Both connectors support two wallet modes, configured via the `hyperliquid_mode` / `hyperliquid_perpetual_mode` parameter:

| Mode | Credential Required | Description |
|------|---------------------|-------------|
| `arb_wallet` | Arbitrum wallet private key | Signs actions directly with the main wallet |
| `api_wallet` | API wallet private key | Uses a delegated API key from `https://app.hyperliquid.xyz/API` |

The `use_vault` boolean flag controls whether the configured address is treated as a vault address or a direct wallet address. Vault addresses copied from the Hyperliquid UI often include an `HL:` prefix, which is stripped by the `validate_address` validator.

Sources: [hummingbot/connector/exchange/hyperliquid/hyperliquid_utils.py:126-135](), [hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_utils.py:117-126]()

### Config Maps

| Class | Module | Connector |
|-------|--------|-----------|
| `HyperliquidConfigMap` | `hyperliquid_utils.py` | Spot |
| `HyperliquidTestnetConfigMap` | `hyperliquid_utils.py` | Spot (testnet) |
| `HyperliquidPerpetualConfigMap` | `hyperliquid_perpetual_utils.py` | Perpetual |
| `HyperliquidPerpetualTestnetConfigMap` | `hyperliquid_perpetual_utils.py` | Perpetual (testnet) |

Sources: [hummingbot/connector/exchange/hyperliquid/hyperliquid_utils.py:65-156](), [hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_utils.py:58-181]()

### Network Endpoints

| Environment | REST Base URL | WebSocket URL (Spot) | WebSocket URL (Perpetual) |
|-------------|---------------|----------------------|--------------------------|
| Mainnet | `https://api.hyperliquid.xyz` | `wss://api-ui.hyperliquid.xyz/ws` | `wss://api.hyperliquid.xyz/ws` |
| Testnet | `https://api.hyperliquid-testnet.xyz` | `wss://api-ui.hyperliquid-testnet.xyz/ws` | `wss://api.hyperliquid-testnet.xyz/ws` |

Hyperliquid exposes a single REST path for most public queries (`/info`) and a single path for all exchange actions (`/exchange`).

Sources: [hummingbot/connector/exchange/hyperliquid/hyperliquid_constants.py:30-33](), [hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_constants.py:30-37]()

---

## Authentication and L1 Action Signing

Hyperliquid authenticates trading actions by requiring an EIP-712 signature over a packed binary payload.

### Signing Flow

**L1 Action Signing Flow:**

```mermaid
sequenceDiagram
    participant "Connector" as Connector
    participant "HyperliquidAuth/HyperliquidPerpetualAuth" as Auth
    participant "eth_account" as ETH

    Connector->>Auth: "POST /exchange with action payload"
    Auth->>Auth: "action_hash(action, vault_address, nonce)"
    Note over Auth: "msgpack.packb(action)\n+ nonce as 8-byte big-endian\n+ vault flag byte"
    Auth->>Auth: "keccak256(packed_bytes)"
    Auth->>Auth: "construct_phantom_agent(hash, is_mainnet)"
    Note over Auth: "{source: 'a'|'b', connectionId: hash}"
    Auth->>ETH: "sign_inner(wallet, EIP712_data)"
    Note over ETH: "chainId=1337, name='Exchange'\nverifyingContract=0x000...000"
    ETH-->>Auth: "{r, s, v}"
    Auth-->>Connector: "{action, nonce, signature, vaultAddress}"
```

Sources: [hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_auth.py:45-110]()

### Auth Classes

| Class | Module | Notable Feature |
|-------|--------|-----------------|
| `HyperliquidAuth` | `hyperliquid_auth.py` | Includes `_NonceManager` for collision-safe nonces |
| `HyperliquidPerpetualAuth` | `hyperliquid_perpetual_auth.py` | Direct wallet signing via `eth_account` |

Sources: [hummingbot/connector/exchange/hyperliquid/hyperliquid_auth.py:281-300](), [hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_auth.py:19-35]()

---

## Perpetual Connector: HIP-3 DEX Market Support

`HyperliquidPerpetualDerivative` handles both base perpetual markets and HIP-3 DEX perpetual markets. HIP-3 markets are identified by a `dex:COIN` naming convention.

**HIP-3 Data Loading Flow:**

```mermaid
flowchart TD
    A["_update_trading_rules()"] --> B{"_enable_hip3_markets?"}
    B -->|"yes"| C["_fetch_and_cache_hip3_market_data()"]
    C --> E["POST /info type=allPerpMetas"]
    E --> F["_parse_all_perp_metas_response()"]
    F --> G["_hydrate_dex_markets_asset_ctxs()"]
    G --> H["POST /info type=metaAndAssetCtxs dex=dex_name"]
    H --> I["_dex_markets stored in connector"]
    I --> J["coin_to_asset updated with DEX asset IDs"]
```

Sources: [hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_derivative.py:329-373]()

---

## Order Book Data Sources

### WebSocket Subscriptions

Both data sources connect to the exchange WebSocket and subscribe per trading pair:

**Perpetual** (`HyperliquidPerpetualAPIOrderBookDataSource._subscribe_channels`):
- `{"method": "subscribe", "subscription": {"type": "trades", "coin": <symbol>}}`
- `{"method": "subscribe", "subscription": {"type": "l2Book", "coin": <symbol>}}`
- `{"method": "subscribe", "subscription": {"type": "activeAssetCtx", "coin": <symbol>}}` (funding info)

Sources: [hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_api_order_book_data_source.py:157-203]()

### Dynamic Subscribe / Unsubscribe

`HyperliquidPerpetualAPIOrderBookDataSource` supports runtime subscription management, allowing strategies to change pairs without a full restart.

Sources: [hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_api_order_book_data_source.py:313-360]()

---

## User Stream Data Sources

Both user stream data sources authenticate by embedding the wallet address in subscription payloads. They subscribe to private channels:

| Channel (`type`) | Used by | Event content |
|------------------|---------|---------------|
| `orderUpdates` | Spot + Perpetual | Order status changes |
| `user` | Perpetual | Trade fills (`fills` array) |
| `userFills` | Spot | Trade fills |

Sources: [hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_user_stream_data_source.py:96-142](), [hummingbot/connector/exchange/hyperliquid/hyperliquid_api_user_stream_data_source.py:72-103]()

### Keep-alive (Ping)

The perpetual user stream data source runs a periodic ping to keep the WebSocket alive.

```python
async def _ping_thread(self):
    while True:
        try:
            await self._sleep(CONSTANTS.HEARTBEAT_TIME_INTERVAL)
            ping_request = WSJSONRequest(payload={"method": "ping"})
            await self._ws_assistant.send(ping_request)
        except Exception:
            self.logger().warning("Error occurred sending ping to Hyperliquid.")
```

Sources: [hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_user_stream_data_source.py:158-166]()

---

## Order Lifecycle

### Order State Mapping

| Exchange status | Hummingbot `OrderState` |
|-----------------|------------------------|
| `open`, `resting` | `OPEN` |
| `filled` | `FILLED` |
| `canceled`, `reduceOnlyCanceled`, `liquidatedCanceled` | `CANCELED` |
| `rejected`, `badAloPxRejected`, `perpMarginRejected` | `FAILED` |

Sources: [hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_constants.py:92-107]()

### Price Quantization

Both connectors apply Hyperliquid's 5-significant-figure rounding to ensure orders meet exchange requirements.

Sources: [hummingbot/connector/exchange/hyperliquid/hyperliquid_exchange.py:182-187](), [hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_derivative.py:179-184]()

---

## Builder Fee Support (HGP-87)

Hyperliquid connectors support a "Foundation builder code" attached to mainnet orders. This fee (default 1 bp) only takes effect if the user has approved the builder address in the Hyperliquid UI (Condor).

Sources: [hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_constants.py:9-23](), [hummingbot/connector/derivative/hyperliquid_perpetual/hyperliquid_perpetual_derivative.py:72-74]()

---

# Page: OKX Perpetual Connector

# OKX Perpetual Connector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_api_order_book_data_source.py](hummingbot/connector/derivative/okx_perpetual/okx_perpetual_api_order_book_data_source.py)
- [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_auth.py](hummingbot/connector/derivative/okx_perpetual/okx_perpetual_auth.py)
- [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_constants.py](hummingbot/connector/derivative/okx_perpetual/okx_perpetual_constants.py)
- [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_derivative.py](hummingbot/connector/derivative/okx_perpetual/okx_perpetual_derivative.py)
- [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_user_stream_data_source.py](hummingbot/connector/derivative/okx_perpetual/okx_perpetual_user_stream_data_source.py)
- [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_web_utils.py](hummingbot/connector/derivative/okx_perpetual/okx_perpetual_web_utils.py)
- [hummingbot/connector/exchange/htx/__init__.py](hummingbot/connector/exchange/htx/__init__.py)
- [hummingbot/connector/exchange/htx/htx_api_user_stream_data_source.py](hummingbot/connector/exchange/htx/htx_api_user_stream_data_source.py)
- [hummingbot/connector/exchange/htx/htx_auth.py](hummingbot/connector/exchange/htx/htx_auth.py)
- [hummingbot/connector/exchange/htx/htx_constants.py](hummingbot/connector/exchange/htx/htx_constants.py)
- [hummingbot/connector/exchange/htx/htx_web_utils.py](hummingbot/connector/exchange/htx/htx_web_utils.py)
- [hummingbot/connector/exchange/okx/okx_auth.py](hummingbot/connector/exchange/okx/okx_auth.py)
- [hummingbot/connector/perpetual_derivative_py_base.py](hummingbot/connector/perpetual_derivative_py_base.py)
- [hummingbot/connector/perpetual_trading.py](hummingbot/connector/perpetual_trading.py)
- [hummingbot/connector/test_support/perpetual_derivative_test.py](hummingbot/connector/test_support/perpetual_derivative_test.py)
- [test/hummingbot/connector/derivative/architect_perpetual/test_architect_perpetual_derivative.py](test/hummingbot/connector/derivative/architect_perpetual/test_architect_perpetual_derivative.py)
- [test/hummingbot/connector/derivative/okx_perpetual/__init__.py](test/hummingbot/connector/derivative/okx_perpetual/__init__.py)
- [test/hummingbot/connector/derivative/okx_perpetual/test_okx_perpetual_api_order_book_data_source.py](test/hummingbot/connector/derivative/okx_perpetual/test_okx_perpetual_api_order_book_data_source.py)
- [test/hummingbot/connector/derivative/okx_perpetual/test_okx_perpetual_auth.py](test/hummingbot/connector/derivative/okx_perpetual/test_okx_perpetual_auth.py)
- [test/hummingbot/connector/derivative/okx_perpetual/test_okx_perpetual_derivative.py](test/hummingbot/connector/derivative/okx_perpetual/test_okx_perpetual_derivative.py)
- [test/hummingbot/connector/derivative/okx_perpetual/test_okx_perpetual_user_stream_data_source.py](test/hummingbot/connector/derivative/okx_perpetual/test_okx_perpetual_user_stream_data_source.py)
- [test/hummingbot/connector/derivative/okx_perpetual/test_okx_perpetual_web_utils.py](test/hummingbot/connector/derivative/okx_perpetual/test_okx_perpetual_web_utils.py)
- [test/hummingbot/connector/exchange/coinbase_advanced_trade/test_coinbase_advanced_trade_web_utils.py](test/hummingbot/connector/exchange/coinbase_advanced_trade/test_coinbase_advanced_trade_web_utils.py)
- [test/hummingbot/connector/exchange/htx/test_htx_auth.py](test/hummingbot/connector/exchange/htx/test_htx_auth.py)
- [test/hummingbot/connector/exchange/okx/test_okx_auth.py](test/hummingbot/connector/exchange/okx/test_okx_auth.py)
- [test/hummingbot/connector/test_perpetual_trading.py](test/hummingbot/connector/test_perpetual_trading.py)

</details>



This page documents the OKX Perpetual derivative connector (`okx_perpetual`), which integrates with OKX's SWAP perpetual futures API. It covers the main connector class, order management, position mode handling, the order book data source (including funding info, mark price, and index price streams), the user stream data source, and the authentication module.

For documentation on the spot OKX connector, see the `hummingbot/connector/exchange/okx/` directory. For the general connector architecture and the `PerpetualDerivativePyBase` base class that this connector extends, see [4.1]().

---

## Module Layout

All files for this connector live under `hummingbot/connector/derivative/okx_perpetual/`.

| File | Class / Role |
|---|---|
| `okx_perpetual_derivative.py` | `OkxPerpetualDerivative` — main connector class |
| `okx_perpetual_api_order_book_data_source.py` | `OkxPerpetualAPIOrderBookDataSource` — public market data |
| `okx_perpetual_user_stream_data_source.py` | `OkxPerpetualUserStreamDataSource` — private user data |
| `okx_perpetual_auth.py` | `OkxPerpetualAuth` — REST and WebSocket authentication |
| `okx_perpetual_constants.py` | Endpoint paths, channel names, rate limits, state maps |
| `okx_perpetual_web_utils.py` | Factory builders, URL helpers, rate-limit builders |

Sources: [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_derivative.py:1-32](), [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_constants.py:1-10]()

---

## Class Hierarchy

**Component relationships diagram:**

```mermaid
classDiagram
    class PerpetualDerivativePyBase {
        +_perpetual_trading
        +_order_tracker
        +start_network()
        +_status_polling_loop_fetch_updates()
    }

    class OkxPerpetualDerivative {
        +okx_perpetual_api_key
        +okx_perpetual_secret_key
        +okx_perpetual_passphrase
        +_contract_sizes: Dict
        +_trading_pairs: List
        +_domain: str
        +authenticator: OkxPerpetualAuth
        +supported_position_modes()
        +_place_order()
        +_place_cancel()
        +_update_balances()
        +_update_positions()
        +_update_trade_history()
        +_user_stream_event_listener()
        +_trading_pair_position_mode_set()
        +_set_trading_pair_leverage()
        +_fetch_last_fee_payment()
        +add_trading_pair()
        +start_network()
    }

    class OkxPerpetualAPIOrderBookDataSource {
        +_connector: OkxPerpetualDerivative
        +_trading_rules: Dict
        +_last_mark_price
        +_last_index_price
        +_last_rate
        +get_funding_info()
        +listen_for_mark_price_info()
        +listen_for_index_price_info()
        +_subscribe_channels()
        +subscribe_to_trading_pair()
        +unsubscribe_from_trading_pair()
    }

    class OkxPerpetualUserStreamDataSource {
        +_auth: OkxPerpetualAuth
        +_ws_assistants: List
        +listen_for_user_stream()
        +_authenticate()
        +_subscribe_to_channels()
    }

    class OkxPerpetualAuth {
        +_api_key
        +_api_secret
        +_passphrase
        +time_provider: TimeSynchronizer
        +rest_authenticate()
        +ws_authenticate()
        +get_ws_auth_args()
        +authentication_headers()
    }

    PerpetualDerivativePyBase <|-- OkxPerpetualDerivative
    OkxPerpetualDerivative --> OkxPerpetualAPIOrderBookDataSource
    OkxPerpetualDerivative --> OkxPerpetualUserStreamDataSource
    OkxPerpetualDerivative --> OkxPerpetualAuth
```

Sources: [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_derivative.py:36-68](), [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_api_order_book_data_source.py:23-46](), [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_user_stream_data_source.py:16-29](), [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_auth.py:16-35]()

---

## OkxPerpetualDerivative

`OkxPerpetualDerivative` is the main connector class, declared in [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_derivative.py:36](). It extends `PerpetualDerivativePyBase`.

### Constructor Parameters

| Parameter | Type | Description |
|---|---|---|
| `okx_perpetual_api_key` | `str` | OKX API key |
| `okx_perpetual_secret_key` | `str` | OKX secret key |
| `okx_perpetual_passphrase` | `str` | OKX API passphrase |
| `trading_pairs` | `List[str]` | Trading pairs to track |
| `trading_required` | `bool` | If False, disables authenticated calls |
| `domain` | `str` | Defaults to `CONSTANTS.DEFAULT_DOMAIN` (`"okx_perpetual"`) |
| `balance_asset_limit` | `Dict` | Optional per-asset balance limits |
| `rate_limits_share_pct` | `Decimal` | Fraction of rate limits to use |

### Supported Capabilities

```python
# From okx_perpetual_derivative.py:124-132
def supported_order_types(self) -> List[OrderType]:
    """
    :return a list of OrderType supported by this connector
    """
    # TODO: Check if it's market or limit_maker
    return [OrderType.LIMIT, OrderType.MARKET, OrderType.LIMIT_MAKER]

def supported_position_modes(self) -> List[PositionMode]:
    return [PositionMode.ONEWAY, PositionMode.HEDGE]
```

Sources: [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_derivative.py:40-132]()

### Instrument Symbol Format

OKX perpetual swap instruments follow the format `{BASE}-{QUOTE}-SWAP` (e.g., `BTC-USDT-SWAP`). The connector maps between Hummingbot's `BASE-QUOTE` format and the OKX exchange symbol via the `trading_pair_symbol_map` populated from the instruments endpoint [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_derivative.py:91-96]().

The full bidirectional mapping is built from the `/api/v5/public/instruments?instType=SWAP` response using the `instId` field.

Sources: [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_derivative.py:153-156]()

---

## Position Modes

OKX perpetual supports two position modes that map directly to OKX API values:

| Hummingbot `PositionMode` | OKX API value (`posMode`) |
|---|---|
| `PositionMode.ONEWAY` | `"net_mode"` |
| `PositionMode.HEDGE` | `"long_short_mode"` |

This mapping is defined in `CONSTANTS.POSITION_MODE_MAP` in [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_constants.py:28-31]().

Position mode is initialized during `start_network()` by fetching the account configuration from the exchange [hummingbot/connector/perpetual_derivative_py_base.py:115-135](). The connector implements `_fetch_account_position_mode` (not shown in snippet but referenced in base) to query the `REST_GET_ACCOUNT_CONFIG` endpoint (`/api/v5/account/config`).

Sources: [hummingbot/connector/perpetual_derivative_py_base.py:100-135](), [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_constants.py:113-116]()

---

## Order Management

### Placing Orders

The amount passed to the strategy is in base asset units and must be converted to OKX contract size units before submission. This is handled by `_format_amount_to_size` which uses `_contract_sizes` populated from the instruments info.

[hummingbot/connector/derivative/okx_perpetual/okx_perpetual_derivative.py:118-122]()

```python
def _format_amount_to_size(self, trading_pair, amount: Decimal) -> Decimal:
    return amount / self._contract_sizes[trading_pair]

def _format_size_to_amount(self, trading_pair, size: Decimal) -> Decimal:
    return size * self._contract_sizes[trading_pair]
```

**Order type mapping** (`CONSTANTS.ORDER_TYPE_MAP`):

| `OrderType` | OKX `ordType` |
|---|---|
| `LIMIT` | `"limit"` |
| `MARKET` | `"market"` |
| `LIMIT_MAKER` | `"post_only"` |

Sources: [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_constants.py:33-37](), [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_derivative.py:118-122]()

### Order State Mapping

`CONSTANTS.ORDER_STATE` maps OKX string states to `OrderState` enum values:

| OKX `state` | `OrderState` |
|---|---|
| `"live"` | `OPEN` |
| `"filled"` | `FILLED` |
| `"partially_filled"` | `PARTIALLY_FILLED` |
| `"canceled"` | `CANCELED` |
| `"mmp_canceled"` | `CANCELED` |

Sources: [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_constants.py:45-51]()

---

## Balance and Position Updates

### Account and Position Tracking
`PerpetualDerivativePyBase` delegates position state to a `PerpetualTrading` instance [hummingbot/connector/perpetual_derivative_py_base.py:34](). This object maintains the `account_positions` dictionary [hummingbot/connector/perpetual_trading.py:22]().

### Polling and Streams
The connector polls for updates via REST and listens to WebSocket streams:
*   **Balances**: Polled via `REST_GET_WALLET_BALANCE` [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_constants.py:111]() and streamed via `WS_ACCOUNT_CHANNEL` [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_constants.py:86]().
*   **Positions**: Polled via `REST_GET_POSITIONS` [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_constants.py:123]() and streamed via `WS_POSITIONS_CHANNEL` [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_constants.py:88]().

Sources: [hummingbot/connector/perpetual_trading.py:22-29](), [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_constants.py:86-124]()

---

## Order Book Data Source

`OkxPerpetualAPIOrderBookDataSource` manages public market data.

### WebSocket Channel Subscriptions

The data source subscribes to several channels to maintain the order book and funding information:

| Channel constant | OKX channel name | Purpose |
|---|---|---|
| `WS_TRADES_CHANNEL` | `"trades"` | Trade feed |
| `WS_ORDER_BOOK_400_DEPTH_100_MS_EVENTS_CHANNEL` | `"books"` | Order book depth (400 levels) |
| `WS_FUNDING_INFO_CHANNEL` | `"funding-rate"` | Funding rate updates |
| `WS_MARK_PRICE_CHANNEL` | `"mark-price"` | Mark price updates |
| `WS_INDEX_TICKERS_CHANNEL` | `"index-tickers"` | Index price updates |

Sources: [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_constants.py:74-83]()

### Funding Info REST Initialization

`get_funding_info()` performs a combined request to fetch the initial state of a trading pair's funding metrics, including index price, mark price, and funding rate [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_api_order_book_data_source.py:121-133]().

```mermaid
sequenceDiagram
    participant DS as OkxPerpetualAPIOrderBookDataSource
    participant API as OKX API (REST)
    DS->>API: GET /market/index-tickers
    DS->>API: GET /public/mark-price
    DS->>API: GET /public/funding-rate
    API-->>DS: index_price, mark_price, funding_data
    DS->>DS: Return FundingInfo
```

Sources: [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_api_order_book_data_source.py:121-165]()

---

## Authentication

`OkxPerpetualAuth` handles the complex signing requirements for OKX V5 API.

### REST Authentication

All private REST requests require specific headers. The signature is a HMAC-SHA256 hash of a concatenated string containing the timestamp, HTTP method, request path (including query parameters), and the request body [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_auth.py:36-46]().

| Header | Description |
|---|---|
| `OK-ACCESS-KEY` | API Key |
| `OK-ACCESS-SIGN` | Base64-encoded signature |
| `OK-ACCESS-TIMESTAMP` | UTC ISO8601 timestamp (ms) |
| `OK-ACCESS-PASSPHRASE` | API Passphrase |

Sources: [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_auth.py:48-65]()

### WebSocket Authentication

WebSocket authentication is performed by sending a `login` operation message [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_user_stream_data_source.py:92-106]().

```python
# From okx_perpetual_auth.py:121-125
def generate_ws_signature_from_payload(self, timestamp: int, method: RESTMethod, request_path: str) -> str:
    message = str(timestamp) + str.upper(method.value) + request_path
    mac = hmac.new(bytes(self._api_secret, encoding='utf8'), bytes(message, encoding='utf-8'), digestmod='sha256')
    d = mac.digest()
    return str(base64.b64encode(d), encoding='utf-8')
```

Sources: [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_auth.py:98-125](), [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_user_stream_data_source.py:92-106]()

---

## Web Utilities and Rate Limits

`okx_perpetual_web_utils.py` provides the `WebAssistantsFactory` construction and defines the rate limiting logic.

### Rate Limit Configuration

Rate limits are enforced using the `AsyncThrottler`. Limits are defined for public endpoints (like `REST_ORDER_BOOK`) and private endpoints (like `REST_PLACE_ACTIVE_ORDER`).

| Endpoint | Limit | Interval |
|---|---|---|
| `REST_PLACE_ACTIVE_ORDER` | 60 | 2 Seconds |
| `REST_CANCEL_ACTIVE_ORDER` | 60 | 2 Seconds |
| `REST_GET_POSITIONS` | 10 | 2 Seconds |
| `REST_GET_WALLET_BALANCE` | 10 | 2 Seconds |

Sources: [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_constants.py:148-184](), [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_web_utils.py:130-138]()

### Data Flow Diagram

```mermaid
flowchart TD
    subgraph "Public Market Data"
        WS_PUB["WSS Public URL"]
        REST_PUB["REST Public Endpoints"]
    end

    subgraph "Private User Data"
        WS_PRIV["WSS Private URL"]
        REST_PRIV["REST Private Endpoints"]
    end

    subgraph "OkxPerpetualDerivative"
        DS_OB["OkxPerpetualAPIOrderBookDataSource"]
        DS_US["OkxPerpetualUserStreamDataSource"]
        AUTH["OkxPerpetualAuth"]
        TR["Trading Rules / Contract Sizes"]
    end

    WS_PUB --> DS_OB
    REST_PUB --> DS_OB
    WS_PRIV --> DS_US
    REST_PRIV --> OkxPerpetualDerivative
    AUTH --> REST_PRIV
    AUTH --> WS_PRIV
    DS_OB --> OkxPerpetualDerivative
    DS_US --> OkxPerpetualDerivative
    TR --> OkxPerpetualDerivative
```

Sources: [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_derivative.py:158-178](), [hummingbot/connector/derivative/okx_perpetual/okx_perpetual_web_utils.py:21-38]()

---

# Page: Gate.io Connector

# Gate.io Connector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/connector/exchange/gate_io/gate_io_api_order_book_data_source.py](hummingbot/connector/exchange/gate_io/gate_io_api_order_book_data_source.py)
- [hummingbot/connector/exchange/gate_io/gate_io_api_user_stream_data_source.py](hummingbot/connector/exchange/gate_io/gate_io_api_user_stream_data_source.py)
- [hummingbot/connector/exchange/gate_io/gate_io_auth.py](hummingbot/connector/exchange/gate_io/gate_io_auth.py)
- [hummingbot/connector/exchange/gate_io/gate_io_constants.py](hummingbot/connector/exchange/gate_io/gate_io_constants.py)
- [hummingbot/connector/exchange/gate_io/gate_io_exchange.py](hummingbot/connector/exchange/gate_io/gate_io_exchange.py)
- [hummingbot/connector/exchange/gate_io/gate_io_utils.py](hummingbot/connector/exchange/gate_io/gate_io_utils.py)
- [hummingbot/connector/exchange/gate_io/gate_io_web_utils.py](hummingbot/connector/exchange/gate_io/gate_io_web_utils.py)
- [test/hummingbot/connector/exchange/gate_io/test_gate_io_api_order_book_data_source.py](test/hummingbot/connector/exchange/gate_io/test_gate_io_api_order_book_data_source.py)
- [test/hummingbot/connector/exchange/gate_io/test_gate_io_api_user_stream_data_source.py](test/hummingbot/connector/exchange/gate_io/test_gate_io_api_user_stream_data_source.py)
- [test/hummingbot/connector/exchange/gate_io/test_gate_io_exchange.py](test/hummingbot/connector/exchange/gate_io/test_gate_io_exchange.py)
- [test/hummingbot/connector/exchange/okx/test_okx_api_order_book_data_source.py](test/hummingbot/connector/exchange/okx/test_okx_api_order_book_data_source.py)
- [test/hummingbot/connector/exchange/okx/test_okx_user_stream_data_source.py](test/hummingbot/connector/exchange/okx/test_okx_user_stream_data_source.py)

</details>



This page documents the Gate.io spot exchange connector for Hummingbot, covering its internal structure, authentication model, WebSocket subscription management, and order state normalization logic. The connector is a pure spot exchange connector; for the general connector framework it builds upon, see the [Connector Architecture](#4.1) page.

---

## Module Overview

The connector lives entirely under `hummingbot/connector/exchange/gate_io/` and is composed of the following files:

| File | Key Class | Role |
|------|-----------|------|
| `gate_io_exchange.py` | `GateIoExchange` | Main connector; order lifecycle, balances, trading rules |
| `gate_io_api_order_book_data_source.py` | `GateIoAPIOrderBookDataSource` | Public order book and trade feeds via WebSocket |
| `gate_io_api_user_stream_data_source.py` | `GateIoAPIUserStreamDataSource` | Private order, trade, and balance feeds via WebSocket |
| `gate_io_auth.py` | `GateIoAuth` | REST and WebSocket authentication (HMAC-SHA512) |
| `gate_io_constants.py` | — | Endpoint paths, channel names, rate limits, timeouts |
| `gate_io_web_utils.py` | — | URL builders, API factory, `is_exchange_information_valid` |
| `gate_io_utils.py` | `GateIOConfigMap` | Pydantic config map for API key / secret |

**Trading pair format:** Gate.io uses underscore notation (`BTC_USDT`). Hummingbot uses dash notation (`BTC-USDT`). The connector's `bidict`-backed symbol map converts between the two at every boundary.

**Sources:** [hummingbot/connector/exchange/gate_io/gate_io_exchange.py:1-22](), [hummingbot/connector/exchange/gate_io/gate_io_constants.py:1-74](), [hummingbot/connector/exchange/gate_io/gate_io_utils.py:1-41]()

---

## Component Architecture

**Diagram: Gate.io Connector Component Map**

```mermaid
graph TD
    GateIoExchange["GateIoExchange\n(gate_io_exchange.py)"]
    ExchangePyBase["ExchangePyBase\n(exchange_py_base.py)"]
    GateIoAuth["GateIoAuth\n(gate_io_auth.py)"]
    OBDS["GateIoAPIOrderBookDataSource\n(gate_io_api_order_book_data_source.py)"]
    USDS["GateIoAPIUserStreamDataSource\n(gate_io_api_user_stream_data_source.py)"]
    WebAssistantsFactory["WebAssistantsFactory"]
    GateIOConfigMap["GateIOConfigMap\n(gate_io_utils.py)"]
    CONSTANTS["gate_io_constants.py\nREST_URL, WS_URL,\nchannel names, RATE_LIMITS"]
    WebUtils["gate_io_web_utils.py\nbuild_api_factory,\npublic_rest_url,\nis_exchange_information_valid"]

    GateIoExchange -->|"extends"| ExchangePyBase
    GateIoExchange -->|"_create_order_book_data_source"| OBDS
    GateIoExchange -->|"_create_user_stream_data_source"| USDS
    GateIoExchange -->|"authenticator property"| GateIoAuth
    GateIoExchange -->|"_create_web_assistants_factory"| WebAssistantsFactory
    WebAssistantsFactory -->|"injects auth into WS requests"| GateIoAuth
    OBDS -->|"uses"| WebAssistantsFactory
    USDS -->|"uses"| WebAssistantsFactory
    GateIoExchange -->|"reads"| CONSTANTS
    WebAssistantsFactory -->|"built by"| WebUtils
    GateIOConfigMap -->|"provides API key/secret"| GateIoExchange
```

**Sources:** [hummingbot/connector/exchange/gate_io/gate_io_exchange.py:117-138](), [hummingbot/connector/exchange/gate_io/gate_io_web_utils.py:30-57]()

---

## GateIoExchange

`GateIoExchange` in [hummingbot/connector/exchange/gate_io/gate_io_exchange.py:24-52]() extends `ExchangePyBase` and is the entry point for all trading operations.

### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `gate_io_api_key` | `str` | API key for authenticated endpoints |
| `gate_io_secret_key` | `str` | API secret for HMAC signing |
| `balance_asset_limit` | `Optional[Dict]` | Per-asset balance caps (passed to base) |
| `rate_limits_share_pct` | `Decimal` | Share of rate limit pool to consume |
| `trading_pairs` | `Optional[List[str]]` | Trading pairs to track |
| `trading_required` | `bool` | Whether authenticated trading is needed |
| `domain` | `str` | Defaults to `""` (no subdomain variant) |

### Notable Properties

- `TICK_INTERVAL_LIMIT = 120.0`: The tick heartbeat limit is set to 120 seconds instead of the usual lower values, because Gate.io WebSocket streams are relatively quiet. See [hummingbot/connector/exchange/gate_io/gate_io_exchange.py:28]().
- `client_order_id_prefix`: `"t-HBOT"` — Gate.io requires the client order ID to start with `t-`. See [hummingbot/connector/exchange/gate_io/gate_io_constants.py:7]().
- `client_order_id_max_length`: `30` characters maximum. See [hummingbot/connector/exchange/gate_io/gate_io_constants.py:8]().
- `is_cancel_request_in_exchange_synchronous`: Returns `True`, meaning cancellations are treated as synchronous. See [hummingbot/connector/exchange/gate_io/gate_io_exchange.py:98-99]().

### Supported Order Types

`supported_order_types()` returns `[OrderType.LIMIT, OrderType.MARKET, OrderType.LIMIT_MAKER]`. See [hummingbot/connector/exchange/gate_io/gate_io_exchange.py:105-106]().

---

## Order Placement

`_place_order` in the connector builds the request body and posts to `spot/orders` (defined in `ORDER_CREATE_PATH_URL`).

**Diagram: Order Placement Request Body Construction**

```mermaid
flowchart TD
    Start["_place_order called"] --> BuildBase["Build base payload:\ntext=order_id,\ncurrency_pair=symbol,\nside=trade_type,\namount=amount"]
    BuildBase --> IsLimit{"order_type.is_limit_type()"}
    IsLimit -- "Yes (LIMIT)" --> SetGTC["time_in_force = 'gtc'\nprice = price"]
    IsLimit -- "Yes (LIMIT_MAKER)" --> SetPOC["time_in_force = 'poc'\nprice = price"]
    IsLimit -- "No (MARKET)" --> SetIOC["time_in_force = 'ioc'"]
    SetIOC --> IsBuy{"side == 'buy'"}
    IsBuy -- "Yes, price is NaN" --> GetPrice["get_price_for_volume()\nresult_price"]
    IsBuy -- "Yes, price known" --> ConvertAmt["amount = price * amount\n(quote currency for buy market)"]
    GetPrice --> ConvertAmt
    IsBuy -- "No (sell)" --> PostOrder
    SetGTC --> PostOrder
    SetPOC --> PostOrder
    ConvertAmt --> PostOrder
    PostOrder["POST spot/orders"]
    PostOrder --> CheckCancelled{"status == 'cancelled'?"}
    CheckCancelled -- "Yes" --> RaiseReject["raise IOError ORDER_REJECTED"]
    CheckCancelled -- "No" --> ReturnID["return exchange_order_id, timestamp"]
```

**Key detail for MARKET BUY orders:** Gate.io interprets the `amount` field as the *quote* currency amount when side is `buy` and type is `market`. The connector converts from base to quote before sending.

**Sources:** [hummingbot/connector/exchange/gate_io/gate_io_exchange.py:177-180](), [hummingbot/connector/exchange/gate_io/gate_io_constants.py:15]()

---

## Order State Normalization

`_normalise_order_message_state` in [hummingbot/connector/exchange/gate_io/gate_io_exchange.py:372-410]() is the most Gate.io-specific logic in the connector. The same method handles both WebSocket events and REST poll responses because they use the same field names, but differ in how the terminal state is indicated.

**Diagram: Order State Normalization Logic**

```mermaid
flowchart TD
    Input["order_msg Dict"] --> CheckEvent{"'event' key\npresent? (WS)"}
    CheckEvent -- "Yes (WebSocket)" --> WS_Event{"event value"}
    WS_Event -- "'update'" --> WS_AmtLeft{"amount_left > 0?"}
    WS_AmtLeft -- "Yes" --> PARTIAL["OrderState.PARTIALLY_FILLED"]
    WS_AmtLeft -- "No" --> FILLED1["OrderState.FILLED"]
    WS_Event -- "'finish'" --> WS_Finish{"finish_as value"}
    WS_Finish -- "'filled' or 'ioc'" --> FILLED2["OrderState.FILLED"]
    WS_Finish -- "'cancelled'" --> CANCELED1["OrderState.CANCELED"]
    WS_Finish -- "'open' and filled_amount>0" --> PARTIAL2["OrderState.PARTIALLY_FILLED"]

    CheckEvent -- "No (REST)" --> REST_Status{"status value"}
    REST_Status -- "'closed'" --> REST_Finish{"finish_as value"}
    REST_Finish -- "'filled' or 'ioc'" --> FILLED3["OrderState.FILLED"]
    REST_Finish -- "'cancelled'" --> CANCELED2["OrderState.CANCELED"]
    REST_Finish -- "'open' and filled_amount>0" --> PARTIAL3["OrderState.PARTIALLY_FILLED"]
    REST_Status -- "'cancelled'" --> CANCELED3["OrderState.CANCELED"]
```

**States deliberately not handled here:**
- `"put"` / `"open"` — exchange order ID is already captured from the create-order response, so these intermediate events are skipped.
- `"failed"` — handled by the order-creation path, which raises `IOError` on `status == "cancelled"`.

**Sources:** [hummingbot/connector/exchange/gate_io/gate_io_exchange.py:372-410]()

---

## Balance Updates

Two separate methods handle balance payloads because REST and WebSocket responses use different field names:

| Method | Source | Total balance field |
|--------|--------|---------------------|
| `_process_balance_message` | REST `spot/accounts` | `locked + available` |
| `_process_balance_message_ws` | WS `spot.balances` | `total` directly |

`_process_balance_message` also removes assets from the local cache that are no longer present in the response, enforcing a clean sync. See [hummingbot/connector/exchange/gate_io/gate_io_exchange.py:487-504]().

---

## Trading Rules

`_format_trading_rules` in [hummingbot/connector/exchange/gate_io/gate_io_exchange.py:140-175]() converts the Gate.io `spot/currency_pairs` response into `TradingRule` objects.

Fields used from each currency pair record:

| Gate.io field | Maps to `TradingRule` field |
|---------------|-----------------------------|
| `amount_precision` | `min_base_amount_increment = 1e-{amount_precision}` |
| `precision` | `min_price_increment = 1e-{precision}` |
| `min_base_amount` | `min_order_size` |
| `min_quote_amount` | `min_notional_size`, `min_order_value` |

`is_exchange_information_valid` in [hummingbot/connector/exchange/gate_io/gate_io_web_utils.py:76-82]() filters out trading pairs where `trade_status != "tradable"`.

---

## Authentication — GateIoAuth

`GateIoAuth` in [hummingbot/connector/exchange/gate_io/gate_io_auth.py:15-98]() implements `AuthBase` and provides two signing paths.

### REST Authentication

`rest_authenticate` adds the following headers to every authenticated request:

| Header | Value |
|--------|-------|
| `KEY` | API key |
| `SIGN` | HMAC-SHA512 of the canonical string (see below) |
| `Timestamp` | Current Unix timestamp (from `TimeSynchronizer`) |
| `Content-Type` | `application/json` |
| `X-Gate-Channel-Id` | `hummingbot` (broker ID) |

The canonical string format is:

```
{HTTP_METHOD}\n{URL_PATH}\n{QUERY_STRING}\n{SHA512(body)}\n{TIMESTAMP}
```

See [hummingbot/connector/exchange/gate_io/gate_io_auth.py:71-92]().

### WebSocket Authentication

`ws_authenticate` injects an `auth` dict directly into the WebSocket message payload:

```json
{
  "method": "api_key",
  "KEY": "<api_key>",
  "SIGN": "<hmac_sha512_of_channel_event_time>"
}
```

The WS signature signs the string `channel=<channel>&event=<event>&time=<time>`. See [hummingbot/connector/exchange/gate_io/gate_io_auth.py:38-48]().

The `WebAssistantsFactory` calls `ws_authenticate` automatically on any `WSJSONRequest` created with `is_auth_required=True`.

**Sources:** [hummingbot/connector/exchange/gate_io/gate_io_auth.py:15-98]()

---

## Order Book Data Source

`GateIoAPIOrderBookDataSource` in [hummingbot/connector/exchange/gate_io/gate_io_api_order_book_data_source.py:19-272]() implements `OrderBookTrackerDataSource` and manages the public WebSocket feeds.

### WebSocket Channels

| Channel constant | Value | Purpose |
|-----------------|-------|---------|
| `TRADES_ENDPOINT_NAME` | `spot.trades` | Real-time trades |
| `ORDERS_UPDATE_ENDPOINT_NAME` | `spot.order_book_update` | Incremental order book diffs |

### Initial Subscription

`_subscribe_channels` in [hummingbot/connector/exchange/gate_io/gate_io_api_order_book_data_source.py:120-154]() sends two subscription messages per trading pair on connection:

```json
{ "time": <ts>, "channel": "spot.trades", "event": "subscribe", "payload": ["BTC_USDT"] }
{ "time": <ts>, "channel": "spot.order_book_update", "event": "subscribe", "payload": ["BTC_USDT", "100ms"] }
```

The `"100ms"` parameter requests updates at 100-millisecond granularity.

### Dynamic Subscribe / Unsubscribe

The order book data source supports runtime subscription changes without reconnecting:

- `subscribe_to_trading_pair(trading_pair)` — sends subscribe messages on the existing `_ws_assistant` and calls `add_trading_pair()`. Returns `False` if `_ws_assistant is None`. See [hummingbot/connector/exchange/gate_io/gate_io_api_order_book_data_source.py:174-218]().
- `unsubscribe_from_trading_pair(trading_pair)` — sends unsubscribe messages and calls `remove_trading_pair()`. Returns `False` if `_ws_assistant is None`. See [hummingbot/connector/exchange/gate_io/gate_io_api_order_book_data_source.py:220-264]().

Both methods send `"event": "unsubscribe"` or `"event": "subscribe"` using the same payload shape.

### Message Routing

`_channel_originating_message` in [hummingbot/connector/exchange/gate_io/gate_io_api_order_book_data_source.py:156-167]() routes incoming WebSocket messages to the correct internal queue:

- `event == "update"` and `channel == ORDERS_UPDATE_ENDPOINT_NAME` → `_diff_messages_queue_key`
- `event == "update"` and `channel == TRADES_ENDPOINT_NAME` → `_trade_messages_queue_key`
- Any other event (e.g., `"subscribe"` acknowledgments) → empty string, dropped

### Snapshot Fallback

Order book snapshots are fetched via REST at `spot/order_book` with `with_id=True`. This is used during startup or after a full reset. See [hummingbot/connector/exchange/gate_io/gate_io_api_order_book_data_source.py:56-75]().

**Sources:** [hummingbot/connector/exchange/gate_io/gate_io_api_order_book_data_source.py:1-272]()

---

## User Stream Data Source

`GateIoAPIUserStreamDataSource` in [hummingbot/connector/exchange/gate_io/gate_io_api_user_stream_data_source.py:16-99]() implements `UserStreamTrackerDataSource` for private event feeds.

### Subscribed Channels

| Channel constant | Value | Purpose |
|-----------------|-------|---------|
| `USER_ORDERS_ENDPOINT_NAME` | `spot.orders` | Order status changes |
| `USER_TRADES_ENDPOINT_NAME` | `spot.usertrades` | User trade fills |
| `USER_BALANCE_ENDPOINT_NAME` | `spot.balances` | Balance updates |

All three subscription messages are sent with `is_auth_required=True`, causing `GateIoAuth.ws_authenticate` to inject the `auth` block. See [hummingbot/connector/exchange/gate_io/gate_io_api_user_stream_data_source.py:37-86]().

### Message Filtering

`_process_event_message` in [hummingbot/connector/exchange/gate_io/gate_io_api_user_stream_data_source.py:87-99]() only forwards messages to the output queue when:
- `event == "update"` **and** `channel` is one of the three subscribed channels.

Subscription acknowledgments (`event == "subscribe"`) and pong frames are silently discarded.

Errors in the WebSocket message (`"error"` key present) raise an `IOError` with label `"WSS_ERROR"`.

**Sources:** [hummingbot/connector/exchange/gate_io/gate_io_api_user_stream_data_source.py:1-99]()

---

## User Stream Event Dispatch

`_user_stream_event_listener` in the connector consumes from the user stream queue and dispatches by channel name:

**Diagram: User Stream Event Flow**

```mermaid
flowchart LR
    WS["Gate.io WS\nwss://api.gateio.ws/ws/v4/"] --> USDS["GateIoAPIUserStreamDataSource\n_process_event_message"]
    USDS -- "spot.orders update" --> Q["asyncio.Queue"]
    USDS -- "spot.usertrades update" --> Q
    USDS -- "spot.balances update" --> Q
    Q --> Listener["GateIoExchange\n_user_stream_event_listener"]
    Listener -- "channel == USER_TRADES_ENDPOINT_NAME" --> ProcessTrade["_process_trade_message\nfor each result"]
    Listener -- "channel == USER_ORDERS_ENDPOINT_NAME" --> ProcessOrder["_process_order_message\nfor each result"]
    Listener -- "channel == USER_BALANCE_ENDPOINT_NAME" --> ProcessBalance["_process_balance_message_ws\nresults list"]
    ProcessTrade --> OrderTracker["_order_tracker\nprocess_trade_update"]
    ProcessOrder --> OrderTracker2["_order_tracker\nprocess_order_update"]
    ProcessBalance --> BalanceCache["_account_available_balances\n_account_balances"]
```

**Sources:** [hummingbot/connector/exchange/gate_io/gate_io_exchange.py:337-370](), [hummingbot/connector/exchange/gate_io/gate_io_api_user_stream_data_source.py:87-99]()

---

## REST Endpoints

All endpoints are relative to `REST_URL = "https://api.gateio.ws/api/v4"`.

| Constant | Path | Auth | Method | Purpose |
|----------|------|------|--------|---------|
| `SYMBOL_PATH_URL` | `spot/currency_pairs` | No | GET | Trading rules + symbol map |
| `NETWORK_CHECK_PATH_URL` | `spot/currencies/BTC` | No | GET | Connectivity check |
| `ORDER_BOOK_PATH_URL` | `spot/order_book` | No | GET | Order book snapshot |
| `TICKER_PATH_URL` | `spot/tickers` | No | GET | Last traded price |
| `ORDER_CREATE_PATH_URL` | `spot/orders` | Yes | POST | Place order |
| `ORDER_DELETE_PATH_URL` | `spot/orders/{order_id}` | Yes | DELETE | Cancel order |
| `ORDER_STATUS_PATH_URL` | `spot/orders/{order_id}` | Yes | GET | Order status poll |
| `USER_BALANCES_PATH_URL` | `spot/accounts` | Yes | GET | Account balances |
| `MY_TRADES_PATH_URL` | `spot/my_trades` | Yes | GET | Trade history for order |
| `SERVER_TIME_URL` | `spot/time` | No | GET | Server time for `TimeSynchronizer` |

**Sources:** [hummingbot/connector/exchange/gate_io/gate_io_constants.py:10-23]()

---

## Rate Limits

All rate limits are defined in `CONSTANTS.RATE_LIMITS` and enforced through `AsyncThrottler`.

| Limit ID | Limit | Interval | Linked Pool |
|----------|-------|----------|-------------|
| `PublicPoints` | 900 | 1s | — |
| `PrivatePoints` | 900 | 1s | — |
| `CancelOrders` | 5,000 | 1s | — |
| `OrderDelete` | 5,000 | 1s | `CancelOrders` |
| Most public endpoints | 900 | 1s | `PublicPoints` |
| Most private endpoints | 900 | 1s | `PrivatePoints` |

**Sources:** [hummingbot/connector/exchange/gate_io/gate_io_constants.py:49-69]()

---

## Error Handling

| Constant | Value | Trigger |
|----------|-------|---------|
| `ERR_LABEL_ORDER_NOT_FOUND` | `"ORDER_NOT_FOUND"` | `_is_order_not_found_during_status_update_error`, `_is_order_not_found_during_cancelation_error` |
| `ERR_LABEL_TIME_RELATED_ERROR` | `"REQUEST_EXPIRED"` | `_is_request_exception_related_to_time_synchronizer` |

When `REQUEST_EXPIRED` is detected, the base class triggers a re-sync via `TimeSynchronizer`. When `ORDER_NOT_FOUND` is detected during a poll, the base class marks the order as failed or cancelled depending on context.

**Sources:** [hummingbot/connector/exchange/gate_io/gate_io_exchange.py:108-115](), [hummingbot/connector/exchange/gate_io/gate_io_constants.py:71-73]()

---

## Configuration

`GateIOConfigMap` in [hummingbot/connector/exchange/gate_io/gate_io_utils.py:17-37]() is the Pydantic model used by the `connect` command. It collects:

- `gate_io_api_key` — marked `is_secure=True` and `is_connect_key=True`
- `gate_io_secret_key` — marked `is_secure=True` and `is_connect_key=True`

Default fees are defined in the same file:

```
maker_percent_fee_decimal = 0.002  (0.2%)
taker_percent_fee_decimal = 0.002  (0.2%)
```

**Sources:** [hummingbot/connector/exchange/gate_io/gate_io_utils.py:1-41]()

---

## Polling Intervals

| Constant | Value | Purpose |
|----------|-------|---------|
| `SHORT_POLL_INTERVAL` | 5s | Used when WS is disconnected |
| `LONG_POLL_INTERVAL` | 45s | Balance/order poll when WS is healthy |
| `UPDATE_ORDER_STATUS_INTERVAL` | 60s | Periodic order status reconciliation |
| `INTERVAL_TRADING_RULES` | 600s | Trading rules refresh |
| `PING_TIMEOUT` | 10s | WS ping/pong liveness |
| `MESSAGE_TIMEOUT` | 30s | WS message receive timeout |

**Sources:** [hummingbot/connector/exchange/gate_io/gate_io_constants.py:33-47]()

---

# Page: NDAX Connector

# NDAX Connector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/connector/exchange/ndax/__init__.py](hummingbot/connector/exchange/ndax/__init__.py)
- [hummingbot/connector/exchange/ndax/ndax_api_order_book_data_source.py](hummingbot/connector/exchange/ndax/ndax_api_order_book_data_source.py)
- [hummingbot/connector/exchange/ndax/ndax_api_user_stream_data_source.py](hummingbot/connector/exchange/ndax/ndax_api_user_stream_data_source.py)
- [hummingbot/connector/exchange/ndax/ndax_auth.py](hummingbot/connector/exchange/ndax/ndax_auth.py)
- [hummingbot/connector/exchange/ndax/ndax_constants.py](hummingbot/connector/exchange/ndax/ndax_constants.py)
- [hummingbot/connector/exchange/ndax/ndax_exchange.py](hummingbot/connector/exchange/ndax/ndax_exchange.py)
- [hummingbot/connector/exchange/ndax/ndax_order_book.py](hummingbot/connector/exchange/ndax/ndax_order_book.py)
- [hummingbot/connector/exchange/ndax/ndax_order_book_message.py](hummingbot/connector/exchange/ndax/ndax_order_book_message.py)
- [hummingbot/connector/exchange/ndax/ndax_utils.py](hummingbot/connector/exchange/ndax/ndax_utils.py)
- [hummingbot/connector/exchange/ndax/ndax_websocket_adaptor.py](hummingbot/connector/exchange/ndax/ndax_websocket_adaptor.py)
- [test/hummingbot/connector/exchange/__init__.py](test/hummingbot/connector/exchange/__init__.py)
- [test/hummingbot/connector/exchange/ascend_ex/__init__.py](test/hummingbot/connector/exchange/ascend_ex/__init__.py)
- [test/hummingbot/connector/exchange/ndax/__init__.py](test/hummingbot/connector/exchange/ndax/__init__.py)
- [test/hummingbot/connector/exchange/ndax/test_ndax_api_order_book_data_source.py](test/hummingbot/connector/exchange/ndax/test_ndax_api_order_book_data_source.py)
- [test/hummingbot/connector/exchange/ndax/test_ndax_api_user_stream_data_source.py](test/hummingbot/connector/exchange/ndax/test_ndax_api_user_stream_data_source.py)
- [test/hummingbot/connector/exchange/ndax/test_ndax_auth.py](test/hummingbot/connector/exchange/ndax/test_ndax_auth.py)
- [test/hummingbot/connector/exchange/ndax/test_ndax_exchange.py](test/hummingbot/connector/exchange/ndax/test_ndax_exchange.py)
- [test/hummingbot/connector/exchange/ndax/test_ndax_order_book_message.py](test/hummingbot/connector/exchange/ndax/test_ndax_order_book_message.py)
- [test/hummingbot/connector/exchange/ndax/test_ndax_utils.py](test/hummingbot/connector/exchange/ndax/test_ndax_utils.py)

</details>



This page documents the NDAX exchange connector, covering the `NdaxExchange` class, the custom `NdaxWebSocketAdaptor` message format, the session-token REST/WebSocket authentication flow, the order book data source, and the user stream data source.

For background on the connector framework that `NdaxExchange` inherits from, see [Connector Architecture](#4.1). For general concepts such as `InFlightOrder` and `OrderUpdate`, see [Key Concepts](#1.1).

---

## Overview

The NDAX connector integrates Hummingbot with the [NDAX](https://ndax.io) Canadian cryptocurrency exchange. Its primary distinguishing traits compared to most other connectors are:

1.  **Custom WebSocket envelope format** — all WebSocket messages (requests and events alike) use a four-field JSON envelope handled by `NdaxWebSocketAdaptor`.
2.  **Session-token REST authentication** — private REST requests carry an `APToken` HTTP header populated with a short-lived session token obtained by calling the exchange's `Authenticate` endpoint.
3.  **WebSocket HMAC authentication** — the user stream connection requires an explicit `AuthenticateUser` message before account events are streamed.
4.  **Integer `InstrumentId` symbols** — trading pairs are identified by numeric IDs in all API requests.

**Sources:** [hummingbot/connector/exchange/ndax/ndax_exchange.py:31-35](), [hummingbot/connector/exchange/ndax/ndax_constants.py:5-13]()

---

## Module Layout

| File | Primary Class / Artifact |
| :--- | :--- |
| `ndax_exchange.py` | `NdaxExchange` — top-level connector |
| `ndax_auth.py` | `NdaxAuth` — REST & WebSocket authentication |
| `ndax_websocket_adaptor.py` | `NdaxWebSocketAdaptor`, `NdaxMessageType` |
| `ndax_api_order_book_data_source.py` | `NdaxAPIOrderBookDataSource` |
| `ndax_api_user_stream_data_source.py` | `NdaxAPIUserStreamDataSource` |
| `ndax_order_book.py` | `NdaxOrderBook` |
| `ndax_order_book_message.py` | `NdaxOrderBookMessage`, `NdaxOrderBookEntry` |
| `ndax_constants.py` | Endpoint paths, WS channel names, order state map, rate limits |
| `ndax_utils.py` | `NdaxConfigMap`, `NdaxTestnetConfigMap`, `is_exchange_information_valid` |

**Sources:** [hummingbot/connector/exchange/ndax/ndax_exchange.py:7-12](), [hummingbot/connector/exchange/ndax/ndax_auth.py:15-15](), [hummingbot/connector/exchange/ndax/ndax_websocket_adaptor.py:20-20]()

---

## Class Relationships

**Class hierarchy and composition diagram**

```mermaid
classDiagram
    class NdaxExchange {
        +_ndax_uid: str
        +_ndax_api_key: str
        +_ndax_secret_key: str
        +_ndax_account_name: str
        +_product_id_map: dict
        +_authenticator: NdaxAuth
        +initialized_account_id()
        +_create_order()
        +_execute_cancel()
        +_user_stream_event_listener()
    }
    class ExchangePyBase {
        <<abstract>>
    }
    class NdaxAuth {
        +_uid: str
        +_api_key: str
        +_secret_key: str
        +_account_name: str
        +_token: str
        +_token_expiration: int
        +_account_id: int
        +rest_authenticate()
        +ws_authenticate()
        +header_for_authentication()
    }
    class NdaxAPIOrderBookDataSource {
        +_connector: NdaxExchange
        +_subscribe_channels()
        +_parse_order_book_snapshot_message()
        +_parse_order_book_diff_message()
    }
    class NdaxAPIUserStreamDataSource {
        +_auth_assistant: NdaxAuth
        +_account_id: int
        +_oms_id: int
        +_authenticate()
        +_subscribe_channels()
        +listen_for_user_stream()
    }
    class NdaxWebSocketAdaptor {
        +_websocket: WSAssistant
        +_messages_counter: int
        +send_request()
        +endpoint_from_message()
        +payload_from_message()
        +process_websocket_messages()
    }
    class NdaxOrderBook {
        +snapshot_message_from_exchange()
        +diff_message_from_exchange()
    }
    class NdaxOrderBookMessage {
        +update_id: int
        +trading_pair: str
        +asks: List
        +bids: List
    }

    ExchangePyBase <|-- NdaxExchange
    NdaxExchange *-- NdaxAuth
    NdaxExchange *-- NdaxAPIOrderBookDataSource
    NdaxExchange *-- NdaxAPIUserStreamDataSource
    NdaxAPIOrderBookDataSource ..> NdaxWebSocketAdaptor
    NdaxAPIUserStreamDataSource ..> NdaxWebSocketAdaptor
    NdaxAPIOrderBookDataSource ..> NdaxOrderBook
    NdaxOrderBook ..> NdaxOrderBookMessage
```

**Sources:** [hummingbot/connector/exchange/ndax/ndax_exchange.py:31-77](), [hummingbot/connector/exchange/ndax/ndax_auth.py:15-124](), [hummingbot/connector/exchange/ndax/ndax_websocket_adaptor.py:20-103]()

---

## Configuration

`NdaxExchange` requires four credentials, each stored as a `SecretStr` field in `NdaxConfigMap`:

| Config Key | Description |
| :--- | :--- |
| `ndax_uid` | Numeric user ID of the account |
| `ndax_account_name` | Name of the sub-account to trade under |
| `ndax_api_key` | API key issued by NDAX |
| `ndax_secret_key` | HMAC-SHA256 secret key |

A testnet variant `NdaxTestnetConfigMap` exists with the same fields prefixed `ndax_testnet_`.

```python
# Constructor signature [hummingbot/connector/exchange/ndax/ndax_exchange.py:42-53]
NdaxExchange(
    ndax_uid="...",
    ndax_api_key="...",
    ndax_secret_key="...",
    ndax_account_name="...",
    trading_pairs=["BTC-CAD"],
    domain=None,           # None → "ndax_main"; "ndax_testnet" for staging
)
```

Two environment domains are supported:

| Domain key | REST base URL | WebSocket URL |
| :--- | :--- | :--- |
| `ndax_main` | `https://api.ndax.io:8443/AP/` | `wss://api.ndax.io/WSGateway` |
| `ndax_testnet` | `https://ndaxmarginstaging.cdnhop.net:8443/AP/` | `wss://ndaxmarginstaging.cdnhop.net/WSGateway` |

**Sources:** [hummingbot/connector/exchange/ndax/ndax_utils.py:35-125](), [hummingbot/connector/exchange/ndax/ndax_constants.py:9-13]()

---

## Authentication

### REST Authentication — `NdaxAuth`

`NdaxAuth` is implemented as a singleton with double-checked locking to manage shared session tokens across connector components.

**REST authentication sequence**

```mermaid
sequenceDiagram
    participant C as "NdaxExchange"
    participant A as "NdaxAuth.rest_authenticate()"
    participant E as "NDAX /AP/Authenticate"
    C->>A: "REST request (is_auth_required=True)"
    A->>A: "Check: _token is None or expired?"
    alt "Token missing or expired"
        A->>E: "POST /AP/Authenticate (header_for_authentication payload)"
        E-->>A: "{Authenticated, SessionToken, User:{AccountId, ...}}"
        A->>A: "_token = SessionToken"
        A->>A: "_token_expiration = now + 3590s"
        A->>A: "_account_id = AccountId"
    end
    A->>C: "request with headers {APToken: token, Content-Type: application/json}"
```

The `header_for_authentication()` method constructs the HMAC-SHA256 authentication payload:

```
nonce = generate_nonce()                     # get_tracking_nonce_low_res()
raw_signature = nonce + uid + api_key
signature = HMAC-SHA256(secret_key, raw_signature).hexdigest()

payload = {Nonce, APIKey, Signature, UserId}
```

**Sources:** [hummingbot/connector/exchange/ndax/ndax_auth.py:20-29](), [hummingbot/connector/exchange/ndax/ndax_auth.py:69-124]()

### WebSocket Authentication

For the user stream, `NdaxAPIUserStreamDataSource._authenticate()` sends the same `header_for_authentication()` payload as the body of an `AuthenticateUser` WebSocket request. On success, the response provides `AccountId` and `OMSId`, which are cached and used to subscribe to `SubscribeAccountEvents`.

**Sources:** [hummingbot/connector/exchange/ndax/ndax_api_user_stream_data_source.py:59-77](), [hummingbot/connector/exchange/ndax/ndax_api_user_stream_data_source.py:84-97]()

---

## WebSocket Message Format — `NdaxWebSocketAdaptor`

NDAX uses a custom four-field JSON envelope for all WebSocket communication. `NdaxWebSocketAdaptor` wraps a `WSAssistant` and handles serialization and deserialization of this format.

### Envelope Fields

| Field | Key | Description |
| :--- | :--- | :--- |
| Message type | `m` | Integer from `NdaxMessageType` enum |
| Message number | `i` | Monotonically increasing sequence counter |
| Endpoint name | `n` | Identifies the API endpoint or event name |
| Payload | `o` | JSON-encoded string of the actual message body |

**Sources:** [hummingbot/connector/exchange/ndax/ndax_websocket_adaptor.py:22-25]()

### `NdaxMessageType` Enum

| Name | Value | Usage |
| :--- | :--- | :--- |
| `REQUEST_TYPE` | 0 | Outgoing requests |
| `REPLY_TYPE` | 1 | Synchronous replies |
| `SUBSCRIBE_TO_EVENT_TYPE` | 2 | Subscribe messages |
| `EVENT` | 3 | Unsolicited server events |
| `ERROR` | 5 | Error responses |

**Sources:** [hummingbot/connector/exchange/ndax/ndax_websocket_adaptor.py:11-17]()

---

## Order Book Data Source — `NdaxAPIOrderBookDataSource`

**Order book data flow**

```mermaid
flowchart TD
    subgraph "REST"
        R1["GET /AP/GetL2Snapshot"]
        R2["_request_order_book_snapshot()"]
        R3["NdaxOrderBook.snapshot_message_from_exchange()"]
        R4["NdaxOrderBookMessage (SNAPSHOT)"]
        R1 --> R2 --> R3 --> R4
    end

    subgraph "WebSocket"
        W1["_connected_websocket_assistant()"]
        W2["NdaxWebSocketAdaptor(ws)"]
        W3["_subscribe_channels()"]
        W4["send_request(SubscribeLevel2, payload)"]
        W5["_process_websocket_messages()"]
        W6["_message_queue[WS_ORDER_BOOK_CHANNEL]"]
        W7["_message_queue[WS_ORDER_BOOK_L2_UPDATE_EVENT]"]
        W8["_parse_order_book_snapshot_message()"]
        W9["_parse_order_book_diff_message()"]
        W1 --> W2 --> W3 --> W4
        W5 --> W6 --> W8
        W5 --> W7 --> W9
    end
```

### Subscription

`_subscribe_channels()` sends a `SubscribeLevel2` request per trading pair with the instrument's `InstrumentId`. The subscription channel name (`SubscribeLevel2`) is defined in `CONSTANTS.WS_ORDER_BOOK_CHANNEL`.

**Sources:** [hummingbot/connector/exchange/ndax/ndax_api_order_book_data_source.py:87-101](), [hummingbot/connector/exchange/ndax/ndax_constants.py:40-40]()

### Order Book Entry Format

Raw WS messages contain a JSON-encoded array of arrays. Each element maps to `NdaxOrderBookEntry`:

```python
# [hummingbot/connector/exchange/ndax/ndax_order_book_message.py:9]
NdaxOrderBookEntry = namedtuple(
    "NdaxOrderBookEntry", 
    "mdUpdateId accountId actionDateTime actionType lastTradePrice orderId price productPairCode quantity side"
)
```

`side=0` is a bid; `side=1` is an ask. An `actionType=2` entry represents a deletion and yields `amount=0.0`.

**Sources:** [hummingbot/connector/exchange/ndax/ndax_order_book_message.py:15-17](), [hummingbot/connector/exchange/ndax/ndax_order_book_message.py:74-78]()

---

## User Stream Data Source — `NdaxAPIUserStreamDataSource`

**User stream lifecycle**

```mermaid
sequenceDiagram
    participant L as "listen_for_user_stream(output)"
    participant W as "NdaxWebSocketAdaptor"
    participant E as "NDAX WSGateway"
    L->>W: "_connected_websocket_assistant()"
    W->>E: "TCP connect to WSS_URLS[domain]"
    L->>W: "_authenticate(ws)"
    W->>E: "send_request(AuthenticateUser, header_for_authentication())"
    E-->>W: "{Authenticated:true, User:{AccountId, OMSId, ...}}"
    W->>L: "_account_id, _oms_id extracted"
    L->>W: "_subscribe_channels(ws)"
    W->>E: "send_request(SubscribeAccountEvents, {AccountId, OMSId})"
    loop "while connected"
        E-->>W: "AccountPositionEvent / OrderStateEvent / OrderTradeEvent"
        W-->>L: "process_websocket_messages(queue=output)"
    end
```

**Sources:** [hummingbot/connector/exchange/ndax/ndax_api_user_stream_data_source.py:50-125]()

---

## REST API Endpoints

### Public

| Constant | Path | Used for |
| :--- | :--- | :--- |
| `MARKETS_URL` | `GetInstruments` | Trading pairs, trading rules |
| `ORDER_BOOK_URL` | `GetL2Snapshot` | Order book snapshots |
| `TICKER_PATH_URL` | `Ticker` | Last traded price |
| `PING_PATH_URL` | `Ping` | Network health check |

### Private

| Constant | Path | Used for |
| :--- | :--- | :--- |
| `ACCOUNT_POSITION_PATH_URL` | `GetAccountPositions` | Account balances |
| `SEND_ORDER_PATH_URL` | `SendOrder` | Place an order |
| `CANCEL_ORDER_PATH_URL` | `CancelOrder` | Cancel an order |
| `GET_ORDER_STATUS_PATH_URL` | `GetOrderStatus` | Poll order status |
| `GET_TRADES_HISTORY_PATH_URL` | `GetTradesHistory` | Fill history for an order |

**Sources:** [hummingbot/connector/exchange/ndax/ndax_constants.py:17-31]()

---

## Order State Mapping

NDAX uses numeric and string states. `ORDER_STATE` and `ORDER_STATE_STRINGS` in `ndax_constants.py` map these to Hummingbot `OrderState`:

| NDAX Key | `OrderState` |
| :--- | :--- |
| `"Working"` / `"1"` | `OPEN` |
| `"Rejected"` / `"2"` | `FAILED` |
| `"Canceled"` / `"3"` | `CANCELED` |
| `"Expired"` / `"4"` | `FAILED` |
| `"FullyExecuted"` / `"5"` | `FILLED` |

**Sources:** [hummingbot/connector/exchange/ndax/ndax_constants.py:65-80]()

---

## Fee Model

NDAX fees are expressed as percent values. Default fees are defined as `0.2%` for both maker and taker.

```python
# [hummingbot/connector/exchange/ndax/ndax_utils.py:14]
DEFAULT_FEES = [0.2, 0.2]
```

`NdaxExchange` uses `DeductedFromReturnsTradeFee`, meaning fees are deducted from the asset received in the trade.

**Sources:** [hummingbot/connector/exchange/ndax/ndax_exchange.py:18-18](), [hummingbot/connector/exchange/ndax/ndax_utils.py:12-14]()

---

## Rate Limits

The NDAX connector implements a pooled rate limiting strategy where multiple endpoints share global HTTP and WebSocket limits.

| Pool | Limit | Interval |
| :--- | :--- | :--- |
| `AllHTTP` | 600 requests | 60 s |
| `AllWs` | 500 messages | 60 s |
| `AllWsAuth` | 50 messages | 60 s |

Every individual endpoint `RateLimit` entry adds a `LinkedLimitWeightPair` pointing to one of these global pools.

**Sources:** [hummingbot/connector/exchange/ndax/ndax_constants.py:83-210]()

---

# Page: Additional Connectors

# Additional Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/connector/derivative/aevo_perpetual/aevo_perpetual_api_order_book_data_source.py](hummingbot/connector/derivative/aevo_perpetual/aevo_perpetual_api_order_book_data_source.py)
- [hummingbot/connector/derivative/aevo_perpetual/aevo_perpetual_api_user_stream_data_source.py](hummingbot/connector/derivative/aevo_perpetual/aevo_perpetual_api_user_stream_data_source.py)
- [hummingbot/connector/derivative/aevo_perpetual/aevo_perpetual_auth.py](hummingbot/connector/derivative/aevo_perpetual/aevo_perpetual_auth.py)
- [hummingbot/connector/derivative/aevo_perpetual/aevo_perpetual_constants.py](hummingbot/connector/derivative/aevo_perpetual/aevo_perpetual_constants.py)
- [hummingbot/connector/derivative/aevo_perpetual/aevo_perpetual_derivative.py](hummingbot/connector/derivative/aevo_perpetual/aevo_perpetual_derivative.py)
- [hummingbot/connector/derivative/architect_perpetual/__init__.py](hummingbot/connector/derivative/architect_perpetual/__init__.py)
- [hummingbot/connector/derivative/architect_perpetual/architect_perpetual_api_order_book_data_source.py](hummingbot/connector/derivative/architect_perpetual/architect_perpetual_api_order_book_data_source.py)
- [hummingbot/connector/derivative/architect_perpetual/architect_perpetual_auth.py](hummingbot/connector/derivative/architect_perpetual/architect_perpetual_auth.py)
- [hummingbot/connector/derivative/architect_perpetual/architect_perpetual_constants.py](hummingbot/connector/derivative/architect_perpetual/architect_perpetual_constants.py)
- [hummingbot/connector/derivative/architect_perpetual/architect_perpetual_derivative.py](hummingbot/connector/derivative/architect_perpetual/architect_perpetual_derivative.py)
- [hummingbot/connector/derivative/architect_perpetual/architect_perpetual_user_stream_data_source.py](hummingbot/connector/derivative/architect_perpetual/architect_perpetual_user_stream_data_source.py)
- [hummingbot/connector/derivative/architect_perpetual/architect_perpetual_utils.py](hummingbot/connector/derivative/architect_perpetual/architect_perpetual_utils.py)
- [hummingbot/connector/derivative/architect_perpetual/architect_perpetual_web_utils.py](hummingbot/connector/derivative/architect_perpetual/architect_perpetual_web_utils.py)
- [hummingbot/connector/derivative/backpack_perpetual/__init__.py](hummingbot/connector/derivative/backpack_perpetual/__init__.py)
- [hummingbot/connector/derivative/backpack_perpetual/backpack_perpetual_api_order_book_data_source.py](hummingbot/connector/derivative/backpack_perpetual/backpack_perpetual_api_order_book_data_source.py)
- [hummingbot/connector/derivative/backpack_perpetual/backpack_perpetual_api_user_stream_data_source.py](hummingbot/connector/derivative/backpack_perpetual/backpack_perpetual_api_user_stream_data_source.py)
- [hummingbot/connector/derivative/backpack_perpetual/backpack_perpetual_auth.py](hummingbot/connector/derivative/backpack_perpetual/backpack_perpetual_auth.py)
- [hummingbot/connector/derivative/backpack_perpetual/backpack_perpetual_constants.py](hummingbot/connector/derivative/backpack_perpetual/backpack_perpetual_constants.py)
- [hummingbot/connector/derivative/backpack_perpetual/backpack_perpetual_derivative.py](hummingbot/connector/derivative/backpack_perpetual/backpack_perpetual_derivative.py)
- [hummingbot/connector/derivative/backpack_perpetual/backpack_perpetual_order_book.py](hummingbot/connector/derivative/backpack_perpetual/backpack_perpetual_order_book.py)
- [hummingbot/connector/derivative/backpack_perpetual/backpack_perpetual_utils.py](hummingbot/connector/derivative/backpack_perpetual/backpack_perpetual_utils.py)
- [hummingbot/connector/derivative/backpack_perpetual/backpack_perpetual_web_utils.py](hummingbot/connector/derivative/backpack_perpetual/backpack_perpetual_web_utils.py)
- [hummingbot/connector/derivative/bitget_perpetual/bitget_perpetual_api_order_book_data_source.py](hummingbot/connector/derivative/bitget_perpetual/bitget_perpetual_api_order_book_data_source.py)
- [hummingbot/connector/derivative/bitget_perpetual/bitget_perpetual_api_user_stream_data_source.py](hummingbot/connector/derivative/bitget_perpetual/bitget_perpetual_api_user_stream_data_source.py)
- [hummingbot/connector/derivative/bitget_perpetual/bitget_perpetual_auth.py](hummingbot/connector/derivative/bitget_perpetual/bitget_perpetual_auth.py)
- [hummingbot/connector/derivative/bitget_perpetual/bitget_perpetual_constants.py](hummingbot/connector/derivative/bitget_perpetual/bitget_perpetual_constants.py)
- [hummingbot/connector/derivative/bitget_perpetual/bitget_perpetual_derivative.py](hummingbot/connector/derivative/bitget_perpetual/bitget_perpetual_derivative.py)
- [hummingbot/connector/derivative/bitget_perpetual/bitget_perpetual_utils.py](hummingbot/connector/derivative/bitget_perpetual/bitget_perpetual_utils.py)
- [hummingbot/connector/derivative/bitget_perpetual/bitget_perpetual_web_utils.py](hummingbot/connector/derivative/bitget_perpetual/bitget_perpetual_web_utils.py)
- [hummingbot/connector/derivative/bitmart_perpetual/__init__.py](hummingbot/connector/derivative/bitmart_perpetual/__init__.py)
- [hummingbot/connector/derivative/bitmart_perpetual/bitmart_perpetual_api_order_book_data_source.py](hummingbot/connector/derivative/bitmart_perpetual/bitmart_perpetual_api_order_book_data_source.py)
- [hummingbot/connector/derivative/bitmart_perpetual/bitmart_perpetual_auth.py](hummingbot/connector/derivative/bitmart_perpetual/bitmart_perpetual_auth.py)
- [hummingbot/connector/derivative/bitmart_perpetual/bitmart_perpetual_constants.py](hummingbot/connector/derivative/bitmart_perpetual/bitmart_perpetual_constants.py)
- [hummingbot/connector/derivative/bitmart_perpetual/bitmart_perpetual_derivative.py](hummingbot/connector/derivative/bitmart_perpetual/bitmart_perpetual_derivative.py)
- [hummingbot/connector/derivative/bitmart_perpetual/bitmart_perpetual_user_stream_data_source.py](hummingbot/connector/derivative/bitmart_perpetual/bitmart_perpetual_user_stream_data_source.py)
- [hummingbot/connector/derivative/bitmart_perpetual/bitmart_perpetual_web_utils.py](hummingbot/connector/derivative/bitmart_perpetual/bitmart_perpetual_web_utils.py)
- [hummingbot/connector/derivative/derive_perpetual/derive_perpetual_api_order_book_data_source.py](hummingbot/connector/derivative/derive_perpetual/derive_perpetual_api_order_book_data_source.py)
- [hummingbot/connector/derivative/derive_perpetual/derive_perpetual_auth.py](hummingbot/connector/derivative/derive_perpetual/derive_perpetual_auth.py)
- [hummingbot/connector/derivative/derive_perpetual/derive_perpetual_constants.py](hummingbot/connector/derivative/derive_perpetual/derive_perpetual_constants.py)
- [hummingbot/connector/derivative/derive_perpetual/derive_perpetual_derivative.py](hummingbot/connector/derivative/derive_perpetual/derive_perpetual_derivative.py)
- [hummingbot/connector/derivative/derive_perpetual/derive_perpetual_utils.py](hummingbot/connector/derivative/derive_perpetual/derive_perpetual_utils.py)
- [hummingbot/connector/derivative/derive_perpetual/derive_perpetual_web_utils.py](hummingbot/connector/derivative/derive_perpetual/derive_perpetual_web_utils.py)
- [hummingbot/connector/derivative/dydx_v4_perpetual/data_sources/dydx_v4_data_source.py](hummingbot/connector/derivative/dydx_v4_perpetual/data_sources/dydx_v4_data_source.py)
- [hummingbot/connector/derivative/dydx_v4_perpetual/data_sources/keypairs.py](hummingbot/connector/derivative/dydx_v4_perpetual/data_sources/keypairs.py)
- [hummingbot/connector/derivative/dydx_v4_perpetual/data_sources/tx.py](hummingbot/connector/derivative/dydx_v4_perpetual/data_sources/tx.py)
- [hummingbot/connector/derivative/dydx_v4_perpetual/dydx_v4_perpetual_api_order_book_data_source.py](hummingbot/connector/derivative/dydx_v4_perpetual/dydx_v4_perpetual_api_order_book_data_source.py)
- [hummingbot/connector/derivative/dydx_v4_perpetual/dydx_v4_perpetual_constants.py](hummingbot/connector/derivative/dydx_v4_perpetual/dydx_v4_perpetual_constants.py)
- [hummingbot/connector/derivative/dydx_v4_perpetual/dydx_v4_perpetual_derivative.py](hummingbot/connector/derivative/dydx_v4_perpetual/dydx_v4_perpetual_derivative.py)
- [hummingbot/connector/derivative/dydx_v4_perpetual/dydx_v4_perpetual_user_stream_data_source.py](hummingbot/connector/derivative/dydx_v4_perpetual/dydx_v4_perpetual_user_stream_data_source.py)
- [hummingbot/connector/derivative/dydx_v4_perpetual/dydx_v4_perpetual_web_utils.py](hummingbot/connector/derivative/dydx_v4_perpetual/dydx_v4_perpetual_web_utils.py)
- [hummingbot/connector/derivative/evedex_perpetual/__init__.py](hummingbot/connector/derivative/evedex_perpetual/__init__.py)
- [hummingbot/connector/derivative/evedex_perpetual/evedex_perpetual_api_order_book_data_source.py](hummingbot/connector/derivative/evedex_perpetual/evedex_perpetual_api_order_book_data_source.py)
- [hummingbot/connector/derivative/evedex_perpetual/evedex_perpetual_auth.py](hummingbot/connector/derivative/evedex_perpetual/evedex_perpetual_auth.py)
- [hummingbot/connector/derivative/evedex_perpetual/evedex_perpetual_constants.py](hummingbot/connector/derivative/evedex_perpetual/evedex_perpetual_constants.py)
- [hummingbot/connector/derivative/evedex_perpetual/evedex_perpetual_derivative.py](hummingbot/connector/derivative/evedex_perpetual/evedex_perpetual_derivative.py)
- [hummingbot/connector/derivative/evedex_perpetual/evedex_perpetual_user_stream_data_source.py](hummingbot/connector/derivative/evedex_perpetual/evedex_perpetual_user_stream_data_source.py)
- [hummingbot/connector/derivative/evedex_perpetual/evedex_perpetual_utils.py](hummingbot/connector/derivative/evedex_perpetual/evedex_perpetual_utils.py)
- [hummingbot/connector/derivative/evedex_perpetual/evedex_perpetual_web_utils.py](hummingbot/connector/derivative/evedex_perpetual/evedex_perpetual_web_utils.py)
- [hummingbot/connector/derivative/gate_io_perpetual/gate_io_perpetual_api_order_book_data_source.py](hummingbot/connector/derivative/gate_io_perpetual/gate_io_perpetual_api_order_book_data_source.py)
- [hummingbot/connector/derivative/gate_io_perpetual/gate_io_perpetual_derivative.py](hummingbot/connector/derivative/gate_io_perpetual/gate_io_perpetual_derivative.py)
- [hummingbot/connector/derivative/grvt_perpetual/grvt_perpetual_api_order_book_data_source.py](hummingbot/connector/derivative/grvt_perpetual/grvt_perpetual_api_order_book_data_source.py)
- [hummingbot/connector/derivative/grvt_perpetual/grvt_perpetual_api_user_stream_data_source.py](hummingbot/connector/derivative/grvt_perpetual/grvt_perpetual_api_user_stream_data_source.py)
- [hummingbot/connector/derivative/grvt_perpetual/grvt_perpetual_auth.py](hummingbot/connector/derivative/grvt_perpetual/grvt_perpetual_auth.py)
- [hummingbot/connector/derivative/grvt_perpetual/grvt_perpetual_constants.py](hummingbot/connector/derivative/grvt_perpetual/grvt_perpetual_constants.py)
- [hummingbot/connector/derivative/grvt_perpetual/grvt_perpetual_derivative.py](hummingbot/connector/derivative/grvt_perpetual/grvt_perpetual_derivative.py)
- [hummingbot/connector/derivative/grvt_perpetual/grvt_perpetual_order_book.py](hummingbot/connector/derivative/grvt_perpetual/grvt_perpetual_order_book.py)
- [hummingbot/connector/derivative/grvt_perpetual/grvt_perpetual_utils.py](hummingbot/connector/derivative/grvt_perpetual/grvt_perpetual_utils.py)
- [hummingbot/connector/derivative/grvt_perpetual/grvt_perpetual_web_utils.py](hummingbot/connector/derivative/grvt_perpetual/grvt_perpetual_web_utils.py)
- [hummingbot/connector/derivative/injective_v2_perpetual/injective_v2_perpetual_derivative.py](hummingbot/connector/derivative/injective_v2_perpetual/injective_v2_perpetual_derivative.py)
- [hummingbot/connector/derivative/kucoin_perpetual/__init__.py](hummingbot/connector/derivative/kucoin_perpetual/__init__.py)
- [hummingbot/connector/derivative/kucoin_perpetual/dummy.pxd](hummingbot/connector/derivative/kucoin_perpetual/dummy.pxd)
- [hummingbot/connector/derivative/kucoin_perpetual/dummy.pyx](hummingbot/connector/derivative/kucoin_perpetual/dummy.pyx)
- [hummingbot/connector/derivative/kucoin_perpetual/kucoin_perpetual_api_order_book_data_source.py](hummingbot/connector/derivative/kucoin_perpetual/kucoin_perpetual_api_order_book_data_source.py)
- [hummingbot/connector/derivative/kucoin_perpetual/kucoin_perpetual_api_user_stream_data_source.py](hummingbot/connector/derivative/kucoin_perpetual/kucoin_perpetual_api_user_stream_data_source.py)
- [hummingbot/connector/derivative/kucoin_perpetual/kucoin_perpetual_auth.py](hummingbot/connector/derivative/kucoin_perpetual/kucoin_perpetual_auth.py)
- [hummingbot/connector/derivative/kucoin_perpetual/kucoin_perpetual_constants.py](hummingbot/connector/derivative/kucoin_perpetual/kucoin_perpetual_constants.py)
- [hummingbot/connector/derivative/kucoin_perpetual/kucoin_perpetual_derivative.py](hummingbot/connector/derivative/kucoin_perpetual/kucoin_perpetual_derivative.py)
- [hummingbot/connector/derivative/kucoin_perpetual/kucoin_perpetual_utils.py](hummingbot/connector/derivative/kucoin_perpetual/kucoin_perpetual_utils.py)
- [hummingbot/connector/derivative/kucoin_perpetual/kucoin_perpetual_web_utils.py](hummingbot/connector/derivative/kucoin_perpetual/kucoin_perpetual_web_utils.py)
- [hummingbot/connector/derivative/lighter_perpetual/lighter_perpetual_api_utils.py](hummingbot/connector/derivative/lighter_perpetual/lighter_perpetual_api_utils.py)
- [hummingbot/connector/derivative/lighter_perpetual/lighter_perpetual_constants.py](hummingbot/connector/derivative/lighter_perpetual/lighter_perpetual_constants.py)
- [hummingbot/connector/derivative/lighter_perpetual/lighter_perpetual_derivative.py](hummingbot/connector/derivative/lighter_perpetual/lighter_perpetual_derivative.py)
- [hummingbot/connector/derivative/lighter_perpetual/lighter_perpetual_user_stream_data_source.py](hummingbot/connector/derivative/lighter_perpetual/lighter_perpetual_user_stream_data_source.py)
- [hummingbot/connector/derivative/lighter_perpetual/lighter_perpetual_utils.py](hummingbot/connector/derivative/lighter_perpetual/lighter_perpetual_utils.py)
- [hummingbot/connector/exchange/ascend_ex/ascend_ex_api_order_book_data_source.py](hummingbot/connector/exchange/ascend_ex/ascend_ex_api_order_book_data_source.py)
- [hummingbot/connector/exchange/ascend_ex/ascend_ex_api_user_stream_data_source.py](hummingbot/connector/exchange/ascend_ex/ascend_ex_api_user_stream_data_source.py)
- [hummingbot/connector/exchange/ascend_ex/ascend_ex_auth.py](hummingbot/connector/exchange/ascend_ex/ascend_ex_auth.py)
- [hummingbot/connector/exchange/ascend_ex/ascend_ex_constants.py](hummingbot/connector/exchange/ascend_ex/ascend_ex_constants.py)
- [hummingbot/connector/exchange/ascend_ex/ascend_ex_utils.py](hummingbot/connector/exchange/ascend_ex/ascend_ex_utils.py)
- [hummingbot/connector/exchange/backpack/backpack_api_order_book_data_source.py](hummingbot/connector/exchange/backpack/backpack_api_order_book_data_source.py)
- [hummingbot/connector/exchange/backpack/backpack_api_user_stream_data_source.py](hummingbot/connector/exchange/backpack/backpack_api_user_stream_data_source.py)
- [hummingbot/connector/exchange/backpack/backpack_auth.py](hummingbot/connector/exchange/backpack/backpack_auth.py)
- [hummingbot/connector/exchange/backpack/backpack_constants.py](hummingbot/connector/exchange/backpack/backpack_constants.py)
- [hummingbot/connector/exchange/backpack/backpack_exchange.py](hummingbot/connector/exchange/backpack/backpack_exchange.py)
- [hummingbot/connector/exchange/backpack/backpack_order_book.py](hummingbot/connector/exchange/backpack/backpack_order_book.py)
- [hummingbot/connector/exchange/backpack/backpack_utils.py](hummingbot/connector/exchange/backpack/backpack_utils.py)
- [hummingbot/connector/exchange/backpack/backpack_web_utils.py](hummingbot/connector/exchange/backpack/backpack_web_utils.py)
- [hummingbot/connector/exchange/bitget/__init__.py](hummingbot/connector/exchange/bitget/__init__.py)
- [hummingbot/connector/exchange/bitget/bitget_api_order_book_data_source.py](hummingbot/connector/exchange/bitget/bitget_api_order_book_data_source.py)
- [hummingbot/connector/exchange/bitget/bitget_api_user_stream_data_source.py](hummingbot/connector/exchange/bitget/bitget_api_user_stream_data_source.py)
- [hummingbot/connector/exchange/bitget/bitget_auth.py](hummingbot/connector/exchange/bitget/bitget_auth.py)
- [hummingbot/connector/exchange/bitget/bitget_constants.py](hummingbot/connector/exchange/bitget/bitget_constants.py)
- [hummingbot/connector/exchange/bitget/bitget_exchange.py](hummingbot/connector/exchange/bitget/bitget_exchange.py)
- [hummingbot/connector/exchange/bitget/bitget_utils.py](hummingbot/connector/exchange/bitget/bitget_utils.py)
- [hummingbot/connector/exchange/bitget/bitget_web_utils.py](hummingbot/connector/exchange/bitget/bitget_web_utils.py)
- [hummingbot/connector/exchange/bitmart/bitmart_api_order_book_data_source.py](hummingbot/connector/exchange/bitmart/bitmart_api_order_book_data_source.py)
- [hummingbot/connector/exchange/bitmart/bitmart_api_user_stream_data_source.py](hummingbot/connector/exchange/bitmart/bitmart_api_user_stream_data_source.py)
- [hummingbot/connector/exchange/bitmart/bitmart_auth.py](hummingbot/connector/exchange/bitmart/bitmart_auth.py)
- [hummingbot/connector/exchange/bitmart/bitmart_constants.py](hummingbot/connector/exchange/bitmart/bitmart_constants.py)
- [hummingbot/connector/exchange/bitmart/bitmart_exchange.py](hummingbot/connector/exchange/bitmart/bitmart_exchange.py)
- [hummingbot/connector/exchange/bitmart/bitmart_utils.py](hummingbot/connector/exchange/bitmart/bitmart_utils.py)
- [hummingbot/connector/exchange/bitmart/bitmart_web_utils.py](hummingbot/connector/exchange/bitmart/bitmart_web_utils.py)
- [hummingbot/connector/exchange/bitstamp/bitstamp_api_order_book_data_source.py](hummingbot/connector/exchange/bitstamp/bitstamp_api_order_book_data_source.py)
- [hummingbot/connector/exchange/bitstamp/bitstamp_api_user_stream_data_source.py](hummingbot/connector/exchange/bitstamp/bitstamp_api_user_stream_data_source.py)
- [hummingbot/connector/exchange/bitstamp/bitstamp_auth.py](hummingbot/connector/exchange/bitstamp/bitstamp_auth.py)
- [hummingbot/connector/exchange/bitstamp/bitstamp_constants.py](hummingbot/connector/exchange/bitstamp/bitstamp_constants.py)
- [hummingbot/connector/exchange/bitstamp/bitstamp_exchange.py](hummingbot/connector/exchange/bitstamp/bitstamp_exchange.py)
- [hummingbot/connector/exchange/bitstamp/bitstamp_order_book.py](hummingbot/connector/exchange/bitstamp/bitstamp_order_book.py)
- [hummingbot/connector/exchange/bitstamp/bitstamp_utils.py](hummingbot/connector/exchange/bitstamp/bitstamp_utils.py)
- [hummingbot/connector/exchange/bitstamp/bitstamp_web_utils.py](hummingbot/connector/exchange/bitstamp/bitstamp_web_utils.py)
- [hummingbot/connector/exchange/coinbase_advanced_trade/coinbase_advanced_trade_api_order_book_data_source.py](hummingbot/connector/exchange/coinbase_advanced_trade/coinbase_advanced_trade_api_order_book_data_source.py)
- [hummingbot/connector/exchange/coinbase_advanced_trade/coinbase_advanced_trade_api_user_stream_data_source.py](hummingbot/connector/exchange/coinbase_advanced_trade/coinbase_advanced_trade_api_user_stream_data_source.py)
- [hummingbot/connector/exchange/coinbase_advanced_trade/coinbase_advanced_trade_auth.py](hummingbot/connector/exchange/coinbase_advanced_trade/coinbase_advanced_trade_auth.py)
- [hummingbot/connector/exchange/coinbase_advanced_trade/coinbase_advanced_trade_constants.py](hummingbot/connector/exchange/coinbase_advanced_trade/coinbase_advanced_trade_constants.py)
- [hummingbot/connector/exchange/coinbase_advanced_trade/coinbase_advanced_trade_exchange.py](hummingbot/connector/exchange/coinbase_advanced_trade/coinbase_advanced_trade_exchange.py)
- [hummingbot/connector/exchange/coinbase_advanced_trade/coinbase_advanced_trade_order_book.py](hummingbot/connector/exchange/coinbase_advanced_trade/coinbase_advanced_trade_order_book.py)
- [hummingbot/connector/exchange/coinbase_advanced_trade/coinbase_advanced_trade_web_utils.py](hummingbot/connector/exchange/coinbase_advanced_trade/coinbase_advanced_trade_web_utils.py)
- [hummingbot/connector/exchange/cube/cube_api_order_book_data_source.py](hummingbot/connector/exchange/cube/cube_api_order_book_data_source.py)
- [hummingbot/connector/exchange/cube/cube_api_user_stream_data_source.py](hummingbot/connector/exchange/cube/cube_api_user_stream_data_source.py)
- [hummingbot/connector/exchange/cube/cube_auth.py](hummingbot/connector/exchange/cube/cube_auth.py)
- [hummingbot/connector/exchange/cube/cube_constants.py](hummingbot/connector/exchange/cube/cube_constants.py)
- [hummingbot/connector/exchange/cube/cube_exchange.py](hummingbot/connector/exchange/cube/cube_exchange.py)
- [hummingbot/connector/exchange/cube/cube_order_book.py](hummingbot/connector/exchange/cube/cube_order_book.py)
- [hummingbot/connector/exchange/cube/cube_utils.py](hummingbot/connector/exchange/cube/cube_utils.py)
- [hummingbot/connector/exchange/cube/cube_web_utils.py](hummingbot/connector/exchange/cube/cube_web_utils.py)
- [hummingbot/connector/exchange/cube/cube_ws_protobufs/__init__.py](hummingbot/connector/exchange/cube/cube_ws_protobufs/__init__.py)
- [hummingbot/connector/exchange/cube/cube_ws_protobufs/market_data_pb2.py](hummingbot/connector/exchange/cube/cube_ws_protobufs/market_data_pb2.py)
- [hummingbot/connector/exchange/cube/cube_ws_protobufs/market_data_pb2.pyi](hummingbot/connector/exchange/cube/cube_ws_protobufs/market_data_pb2.pyi)
- [hummingbot/connector/exchange/derive/derive_api_order_book_data_source.py](hummingbot/connector/exchange/derive/derive_api_order_book_data_source.py)
- [hummingbot/connector/exchange/derive/derive_api_user_stream_data_source.py](hummingbot/connector/exchange/derive/derive_api_user_stream_data_source.py)
- [hummingbot/connector/exchange/derive/derive_auth.py](hummingbot/connector/exchange/derive/derive_auth.py)
- [hummingbot/connector/exchange/derive/derive_constants.py](hummingbot/connector/exchange/derive/derive_constants.py)
- [hummingbot/connector/exchange/derive/derive_exchange.py](hummingbot/connector/exchange/derive/derive_exchange.py)
- [hummingbot/connector/exchange/derive/derive_utils.py](hummingbot/connector/exchange/derive/derive_utils.py)
- [hummingbot/connector/exchange/derive/derive_web_utils.py](hummingbot/connector/exchange/derive/derive_web_utils.py)
- [hummingbot/connector/exchange/dexalot/__init__.py](hummingbot/connector/exchange/dexalot/__init__.py)
- [hummingbot/connector/exchange/dexalot/data_sources/__init__.py](hummingbot/connector/exchange/dexalot/data_sources/__init__.py)
- [hummingbot/connector/exchange/dexalot/data_sources/dexalot_data_source.py](hummingbot/connector/exchange/dexalot/data_sources/dexalot_data_source.py)
- [hummingbot/connector/exchange/dexalot/dexalot_api_order_book_data_source.py](hummingbot/connector/exchange/dexalot/dexalot_api_order_book_data_source.py)
- [hummingbot/connector/exchange/dexalot/dexalot_api_user_stream_data_source.py](hummingbot/connector/exchange/dexalot/dexalot_api_user_stream_data_source.py)
- [hummingbot/connector/exchange/dexalot/dexalot_auth.py](hummingbot/connector/exchange/dexalot/dexalot_auth.py)
- [hummingbot/connector/exchange/dexalot/dexalot_constants.py](hummingbot/connector/exchange/dexalot/dexalot_constants.py)
- [hummingbot/connector/exchange/dexalot/dexalot_exchange.py](hummingbot/connector/exchange/dexalot/dexalot_exchange.py)
- [hummingbot/connector/exchange/dexalot/dexalot_utils.py](hummingbot/connector/exchange/dexalot/dexalot_utils.py)
- [hummingbot/connector/exchange/dexalot/dexalot_web_utils.py](hummingbot/connector/exchange/dexalot/dexalot_web_utils.py)
- [hummingbot/connector/exchange/foxbit/__init__.py](hummingbot/connector/exchange/foxbit/__init__.py)
- [hummingbot/connector/exchange/foxbit/foxbit_api_order_book_data_source.py](hummingbot/connector/exchange/foxbit/foxbit_api_order_book_data_source.py)
- [hummingbot/connector/exchange/foxbit/foxbit_api_user_stream_data_source.py](hummingbot/connector/exchange/foxbit/foxbit_api_user_stream_data_source.py)
- [hummingbot/connector/exchange/foxbit/foxbit_auth.py](hummingbot/connector/exchange/foxbit/foxbit_auth.py)
- [hummingbot/connector/exchange/foxbit/foxbit_connector.pxd](hummingbot/connector/exchange/foxbit/foxbit_connector.pxd)
- [hummingbot/connector/exchange/foxbit/foxbit_connector.pyx](hummingbot/connector/exchange/foxbit/foxbit_connector.pyx)
- [hummingbot/connector/exchange/foxbit/foxbit_constants.py](hummingbot/connector/exchange/foxbit/foxbit_constants.py)
- [hummingbot/connector/exchange/foxbit/foxbit_exchange.py](hummingbot/connector/exchange/foxbit/foxbit_exchange.py)
- [hummingbot/connector/exchange/foxbit/foxbit_order_book.py](hummingbot/connector/exchange/foxbit/foxbit_order_book.py)
- [hummingbot/connector/exchange/foxbit/foxbit_utils.py](hummingbot/connector/exchange/foxbit/foxbit_utils.py)
- [hummingbot/connector/exchange/foxbit/foxbit_web_utils.py](hummingbot/connector/exchange/foxbit/foxbit_web_utils.py)
- [hummingbot/connector/exchange/injective_v2/data_sources/injective_data_source.py](hummingbot/connector/exchange/injective_v2/data_sources/injective_data_source.py)
- [hummingbot/connector/exchange/injective_v2/data_sources/injective_grantee_data_source.py](hummingbot/connector/exchange/injective_v2/data_sources/injective_grantee_data_source.py)
- [hummingbot/connector/exchange/injective_v2/data_sources/injective_read_only_data_source.py](hummingbot/connector/exchange/injective_v2/data_sources/injective_read_only_data_source.py)
- [hummingbot/connector/exchange/injective_v2/injective_constants.py](hummingbot/connector/exchange/injective_v2/injective_constants.py)
- [hummingbot/connector/exchange/injective_v2/injective_query_executor.py](hummingbot/connector/exchange/injective_v2/injective_query_executor.py)
- [hummingbot/connector/exchange/injective_v2/injective_v2_exchange.py](hummingbot/connector/exchange/injective_v2/injective_v2_exchange.py)
- [hummingbot/connector/exchange/injective_v2/injective_v2_utils.py](hummingbot/connector/exchange/injective_v2/injective_v2_utils.py)
- [hummingbot/connector/exchange/kraken/kraken_api_order_book_data_source.py](hummingbot/connector/exchange/kraken/kraken_api_order_book_data_source.py)
- [hummingbot/connector/exchange/kraken/kraken_api_user_stream_data_source.py](hummingbot/connector/exchange/kraken/kraken_api_user_stream_data_source.py)
- [hummingbot/connector/exchange/kraken/kraken_auth.py](hummingbot/connector/exchange/kraken/kraken_auth.py)
- [hummingbot/connector/exchange/kraken/kraken_constants.py](hummingbot/connector/exchange/kraken/kraken_constants.py)
- [hummingbot/connector/exchange/kraken/kraken_exchange.py](hummingbot/connector/exchange/kraken/kraken_exchange.py)
- [hummingbot/connector/exchange/kraken/kraken_order_book.py](hummingbot/connector/exchange/kraken/kraken_order_book.py)
- [hummingbot/connector/exchange/kraken/kraken_utils.py](hummingbot/connector/exchange/kraken/kraken_utils.py)
- [hummingbot/connector/exchange/kraken/kraken_web_utils.py](hummingbot/connector/exchange/kraken/kraken_web_utils.py)
- [hummingbot/connector/exchange/kucoin/kucoin_utils.py](hummingbot/connector/exchange/kucoin/kucoin_utils.py)
- [hummingbot/connector/exchange/lighter/lighter_api_utils.py](hummingbot/connector/exchange/lighter/lighter_api_utils.py)
- [hummingbot/connector/exchange/lighter/lighter_constants.py](hummingbot/connector/exchange/lighter/lighter_constants.py)
- [hummingbot/connector/exchange/lighter/lighter_exchange.py](hummingbot/connector/exchange/lighter/lighter_exchange.py)
- [hummingbot/connector/exchange/lighter/lighter_utils.py](hummingbot/connector/exchange/lighter/lighter_utils.py)
- [hummingbot/connector/exchange/mexc/mexc_api_order_book_data_source.py](hummingbot/connector/exchange/mexc/mexc_api_order_book_data_source.py)
- [hummingbot/connector/exchange/mexc/mexc_api_user_stream_data_source.py](hummingbot/connector/exchange/mexc/mexc_api_user_stream_data_source.py)
- [hummingbot/connector/exchange/mexc/mexc_auth.py](hummingbot/connector/exchange/mexc/mexc_auth.py)
- [hummingbot/connector/exchange/mexc/mexc_constants.py](hummingbot/connector/exchange/mexc/mexc_constants.py)
- [hummingbot/connector/exchange/mexc/mexc_exchange.py](hummingbot/connector/exchange/mexc/mexc_exchange.py)
- [hummingbot/connector/exchange/mexc/mexc_utils.py](hummingbot/connector/exchange/mexc/mexc_utils.py)
- [hummingbot/connector/exchange/vertex/vertex_api_order_book_data_source.py](hummingbot/connector/exchange/vertex/vertex_api_order_book_data_source.py)
- [hummingbot/connector/exchange/vertex/vertex_api_user_stream_data_source.py](hummingbot/connector/exchange/vertex/vertex_api_user_stream_data_source.py)
- [hummingbot/connector/exchange/vertex/vertex_auth.py](hummingbot/connector/exchange/vertex/vertex_auth.py)
- [hummingbot/connector/exchange/vertex/vertex_constants.py](hummingbot/connector/exchange/vertex/vertex_constants.py)
- [hummingbot/connector/exchange/vertex/vertex_eip712_structs.py](hummingbot/connector/exchange/vertex/vertex_eip712_structs.py)
- [hummingbot/connector/exchange/vertex/vertex_exchange.py](hummingbot/connector/exchange/vertex/vertex_exchange.py)
- [hummingbot/connector/exchange/vertex/vertex_order_book.py](hummingbot/connector/exchange/vertex/vertex_order_book.py)
- [hummingbot/connector/exchange/vertex/vertex_utils.py](hummingbot/connector/exchange/vertex/vertex_utils.py)
- [hummingbot/connector/exchange/vertex/vertex_web_utils.py](hummingbot/connector/exchange/vertex/vertex_web_utils.py)
- [hummingbot/connector/other/derive_common_utils.py](hummingbot/connector/other/derive_common_utils.py)
- [hummingbot/connector/test_support/oms_exchange_connector_test.py](hummingbot/connector/test_support/oms_exchange_connector_test.py)
- [hummingbot/connector/utilities/oms_connector/oms_connector_api_order_book_data_source.py](hummingbot/connector/utilities/oms_connector/oms_connector_api_order_book_data_source.py)
- [hummingbot/connector/utilities/oms_connector/oms_connector_api_user_stream_data_source.py](hummingbot/connector/utilities/oms_connector/oms_connector_api_user_stream_data_source.py)
- [hummingbot/connector/utilities/oms_connector/oms_connector_constants.py](hummingbot/connector/utilities/oms_connector/oms_connector_constants.py)
- [hummingbot/connector/utilities/oms_connector/oms_connector_exchange.py](hummingbot/connector/utilities/oms_connector/oms_connector_exchange.py)
- [hummingbot/connector/utils.py](hummingbot/connector/utils.py)
- [hummingbot/core/rate_oracle/sources/aevo_rate_source.py](hummingbot/core/rate_oracle/sources/aevo_rate_source.py)
- [hummingbot/core/rate_oracle/sources/architect_perpetual_rate_source.py](hummingbot/core/rate_oracle/sources/architect_perpetual_rate_source.py)
- [hummingbot/data_feed/candles_feed/evedex_perpetual_candles/evedex_perpetual_candles.py](hummingbot/data_feed/candles_feed/evedex_perpetual_candles/evedex_perpetual_candles.py)
- [hummingbot/data_feed/candles_feed/lighter_perpetual_candles/constants.py](hummingbot/data_feed/candles_feed/lighter_perpetual_candles/constants.py)
- [hummingbot/data_feed/candles_feed/lighter_spot_candles/constants.py](hummingbot/data_feed/candles_feed/lighter_spot_candles/constants.py)
- [hummingbot/data_feed/candles_feed/lighter_spot_candles/lighter_spot_candles.py](hummingbot/data_feed/candles_feed/lighter_spot_candles/lighter_spot_candles.py)
- [hummingbot/logger/logger.py](hummingbot/logger/logger.py)
- [test/hummingbot/client/test_settings.py](test/hummingbot/client/test_settings.py)
- [test/hummingbot/connector/derivative/aevo_perpetual/test_aevo_perpetual_api_order_book_data_source.py](test/hummingbot/connector/derivative/aevo_perpetual/test_aevo_perpetual_api_order_book_data_source.py)
- [test/hummingbot/connector/derivative/aevo_perpetual/test_aevo_perpetual_api_user_stream_data_source.py](test/hummingbot/connector/derivative/aevo_perpetual/test_aevo_perpetual_api_user_stream_data_source.py)
- [test/hummingbot/connector/derivative/aevo_perpetual/test_aevo_perpetual_derivative.py](test/hummingbot/connector/derivative/aevo_perpetual/test_aevo_perpetual_derivative.py)
- [test/hummingbot/connector/derivative/architect_perpetual/__init__.py](test/hummingbot/connector/derivative/architect_perpetual/__init__.py)
- [test/hummingbot/connector/derivative/architect_perpetual/test_architect_perpetual_api_order_book_data_source.py](test/hummingbot/connector/derivative/architect_perpetual/test_architect_perpetual_api_order_book_data_source.py)
- [test/hummingbot/connector/derivative/backpack_perpetual/test_backpack_perpetual_api_order_book_data_source.py](test/hummingbot/connector/derivative/backpack_perpetual/test_backpack_perpetual_api_order_book_data_source.py)
- [test/hummingbot/connector/derivative/backpack_perpetual/test_backpack_perpetual_api_user_stream_data_source.py](test/hummingbot/connector/derivative/backpack_perpetual/test_backpack_perpetual_api_user_stream_data_source.py)
- [test/hummingbot/connector/derivative/backpack_perpetual/test_backpack_perpetual_derivative.py](test/hummingbot/connector/derivative/backpack_perpetual/test_backpack_perpetual_derivative.py)
- [test/hummingbot/connector/derivative/backpack_perpetual/test_backpack_perpetual_utils.py](test/hummingbot/connector/derivative/backpack_perpetual/test_backpack_perpetual_utils.py)
- [test/hummingbot/connector/derivative/bitget_perpetual/test_bitget_perpetual_auth.py](test/hummingbot/connector/derivative/bitget_perpetual/test_bitget_perpetual_auth.py)
- [test/hummingbot/connector/derivative/bitget_perpetual/test_bitget_perpetual_derivative.py](test/hummingbot/connector/derivative/bitget_perpetual/test_bitget_perpetual_derivative.py)
- [test/hummingbot/connector/derivative/bitget_perpetual/test_bitget_perpetual_order_book_data_source.py](test/hummingbot/connector/derivative/bitget_perpetual/test_bitget_perpetual_order_book_data_source.py)
- [test/hummingbot/connector/derivative/bitget_perpetual/test_bitget_perpetual_user_stream_data_source.py](test/hummingbot/connector/derivative/bitget_perpetual/test_bitget_perpetual_user_stream_data_source.py)
- [test/hummingbot/connector/derivative/bitget_perpetual/test_bitget_perpetual_web_utils.py](test/hummingbot/connector/derivative/bitget_perpetual/test_bitget_perpetual_web_utils.py)
- [test/hummingbot/connector/derivative/bitmart_perpetual/test_bitmart_perpetual_api_order_book_data_source.py](test/hummingbot/connector/derivative/bitmart_perpetual/test_bitmart_perpetual_api_order_book_data_source.py)
- [test/hummingbot/connector/derivative/bitmart_perpetual/test_bitmart_perpetual_auth.py](test/hummingbot/connector/derivative/bitmart_perpetual/test_bitmart_perpetual_auth.py)
- [test/hummingbot/connector/derivative/bitmart_perpetual/test_bitmart_perpetual_derivative.py](test/hummingbot/connector/derivative/bitmart_perpetual/test_bitmart_perpetual_derivative.py)
- [test/hummingbot/connector/derivative/bitmart_perpetual/test_bitmart_perpetual_user_stream_data_source.py](test/hummingbot/connector/derivative/bitmart_perpetual/test_bitmart_perpetual_user_stream_data_source.py)
- [test/hummingbot/connector/derivative/bitmart_perpetual/test_bitmart_perpetual_utils.py](test/hummingbot/connector/derivative/bitmart_perpetual/test_bitmart_perpetual_utils.py)
- [test/hummingbot/connector/derivative/bitmart_perpetual/test_bitmart_perpetual_web_utils.py](test/hummingbot/connector/derivative/bitmart_perpetual/test_bitmart_perpetual_web_utils.py)
- [test/hummingbot/connector/derivative/derive_perpetual/test_derive_perpetual_api_order_book_data_source.py](test/hummingbot/connector/derivative/derive_perpetual/test_derive_perpetual_api_order_book_data_source.py)
- [test/hummingbot/connector/derivative/derive_perpetual/test_derive_perpetual_api_user_stream_data_source.py](test/hummingbot/connector/derivative/derive_perpetual/test_derive_perpetual_api_user_stream_data_source.py)
- [test/hummingbot/connector/derivative/derive_perpetual/test_derive_perpetual_auth.py](test/hummingbot/connector/derivative/derive_perpetual/test_derive_perpetual_auth.py)
- [test/hummingbot/connector/derivative/derive_perpetual/test_derive_perpetual_derivative.py](test/hummingbot/connector/derivative/derive_perpetual/test_derive_perpetual_derivative.py)
- [test/hummingbot/connector/derivative/derive_perpetual/test_derive_perpetual_web_utils.py](test/hummingbot/connector/derivative/derive_perpetual/test_derive_perpetual_web_utils.py)
- [test/hummingbot/connector/derivative/dydx_v4_perpetual/data_sources/__init__.py](test/hummingbot/connector/derivative/dydx_v4_perpetual/data_sources/__init__.py)
- [test/hummingbot/connector/derivative/dydx_v4_perpetual/data_sources/test_dydx_v4_data_source.py](test/hummingbot/connector/derivative/dydx_v4_perpetual/data_sources/test_dydx_v4_data_source.py)
- [test/hummingbot/connector/derivative/dydx_v4_perpetual/test_dydx_v4_perpetual_api_order_book_data_source.py](test/hummingbot/connector/derivative/dydx_v4_perpetual/test_dydx_v4_perpetual_api_order_book_data_source.py)
- [test/hummingbot/connector/derivative/dydx_v4_perpetual/test_dydx_v4_perpetual_derivative.py](test/hummingbot/connector/derivative/dydx_v4_perpetual/test_dydx_v4_perpetual_derivative.py)
- [test/hummingbot/connector/derivative/dydx_v4_perpetual/test_dydx_v4_perpetual_user_stream_data_source.py](test/hummingbot/connector/derivative/dydx_v4_perpetual/test_dydx_v4_perpetual_user_stream_data_source.py)
- [test/hummingbot/connector/derivative/evedex_perpetual/test_evedex_perpetual_api_order_book_data_source.py](test/hummingbot/connector/derivative/evedex_perpetual/test_evedex_perpetual_api_order_book_data_source.py)
- [test/hummingbot/connector/derivative/evedex_perpetual/test_evedex_perpetual_auth.py](test/hummingbot/connector/derivative/evedex_perpetual/test_evedex_perpetual_auth.py)
- [test/hummingbot/connector/derivative/evedex_perpetual/test_evedex_perpetual_derivative.py](test/hummingbot/connector/derivative/evedex_perpetual/test_evedex_perpetual_derivative.py)
- [test/hummingbot/connector/derivative/evedex_perpetual/test_evedex_perpetual_user_stream_data_source.py](test/hummingbot/connector/derivative/evedex_perpetual/test_evedex_perpetual_user_stream_data_source.py)
- [test/hummingbot/connector/derivative/gate_io_perpetual/test_gate_io_perpetual_api_order_book_data_source.py](test/hummingbot/connector/derivative/gate_io_perpetual/test_gate_io_perpetual_api_order_book_data_source.py)
- [test/hummingbot/connector/derivative/gate_io_perpetual/test_gate_io_perpetual_derivative.py](test/hummingbot/connector/derivative/gate_io_perpetual/test_gate_io_perpetual_derivative.py)
- [test/hummingbot/connector/derivative/gate_io_perpetual/test_gate_io_perpetual_user_stream_data_source.py](test/hummingbot/connector/derivative/gate_io_perpetual/test_gate_io_perpetual_user_stream_data_source.py)
- [test/hummingbot/connector/derivative/grvt_perpetual/test_grvt_perpetual_api_order_book_data_source.py](test/hummingbot/connector/derivative/grvt_perpetual/test_grvt_perpetual_api_order_book_data_source.py)
- [test/hummingbot/connector/derivative/grvt_perpetual/test_grvt_perpetual_derivative.py](test/hummingbot/connector/derivative/grvt_perpetual/test_grvt_perpetual_derivative.py)
- [test/hummingbot/connector/derivative/grvt_perpetual/test_grvt_perpetual_utils.py](test/hummingbot/connector/derivative/grvt_perpetual/test_grvt_perpetual_utils.py)
- [test/hummingbot/connector/derivative/injective_v2_perpetual/test_injective_v2_perpetual_derivative_for_delegated_account.py](test/hummingbot/connector/derivative/injective_v2_perpetual/test_injective_v2_perpetual_derivative_for_delegated_account.py)
- [test/hummingbot/connector/derivative/injective_v2_perpetual/test_injective_v2_perpetual_order_book_data_source.py](test/hummingbot/connector/derivative/injective_v2_perpetual/test_injective_v2_perpetual_order_book_data_source.py)
- [test/hummingbot/connector/derivative/injective_v2_perpetual/test_injective_v2_perpetual_utils.py](test/hummingbot/connector/derivative/injective_v2_perpetual/test_injective_v2_perpetual_utils.py)
- [test/hummingbot/connector/derivative/kucoin_perpetual/__init__.py](test/hummingbot/connector/derivative/kucoin_perpetual/__init__.py)
- [test/hummingbot/connector/derivative/kucoin_perpetual/test_kucoin_perpetual_api_order_book_data_source.py](test/hummingbot/connector/derivative/kucoin_perpetual/test_kucoin_perpetual_api_order_book_data_source.py)
- [test/hummingbot/connector/derivative/kucoin_perpetual/test_kucoin_perpetual_api_user_stream_data_source.py](test/hummingbot/connector/derivative/kucoin_perpetual/test_kucoin_perpetual_api_user_stream_data_source.py)
- [test/hummingbot/connector/derivative/kucoin_perpetual/test_kucoin_perpetual_auth.py](test/hummingbot/connector/derivative/kucoin_perpetual/test_kucoin_perpetual_auth.py)
- [test/hummingbot/connector/derivative/kucoin_perpetual/test_kucoin_perpetual_derivative.py](test/hummingbot/connector/derivative/kucoin_perpetual/test_kucoin_perpetual_derivative.py)
- [test/hummingbot/connector/derivative/kucoin_perpetual/test_kucoin_perpetual_utils.py](test/hummingbot/connector/derivative/kucoin_perpetual/test_kucoin_perpetual_utils.py)
- [test/hummingbot/connector/derivative/lighter_perpetual/test_lighter_perpetual_api_utils.py](test/hummingbot/connector/derivative/lighter_perpetual/test_lighter_perpetual_api_utils.py)
- [test/hummingbot/connector/derivative/lighter_perpetual/test_lighter_perpetual_derivative.py](test/hummingbot/connector/derivative/lighter_perpetual/test_lighter_perpetual_derivative.py)
- [test/hummingbot/connector/exchange/ascend_ex/test_ascend_ex_api_order_book_data_source.py](test/hummingbot/connector/exchange/ascend_ex/test_ascend_ex_api_order_book_data_source.py)
- [test/hummingbot/connector/exchange/ascend_ex/test_ascend_ex_utils.py](test/hummingbot/connector/exchange/ascend_ex/test_ascend_ex_utils.py)
- [test/hummingbot/connector/exchange/backpack/test_backpack_api_order_book_data_source.py](test/hummingbot/connector/exchange/backpack/test_backpack_api_order_book_data_source.py)
- [test/hummingbot/connector/exchange/backpack/test_backpack_api_user_stream_data_source.py](test/hummingbot/connector/exchange/backpack/test_backpack_api_user_stream_data_source.py)
- [test/hummingbot/connector/exchange/backpack/test_backpack_auth.py](test/hummingbot/connector/exchange/backpack/test_backpack_auth.py)
- [test/hummingbot/connector/exchange/backpack/test_backpack_exchange.py](test/hummingbot/connector/exchange/backpack/test_backpack_exchange.py)
- [test/hummingbot/connector/exchange/backpack/test_backpack_order_book.py](test/hummingbot/connector/exchange/backpack/test_backpack_order_book.py)
- [test/hummingbot/connector/exchange/backpack/test_backpack_utils.py](test/hummingbot/connector/exchange/backpack/test_backpack_utils.py)
- [test/hummingbot/connector/exchange/backpack/test_backpack_web_utils.py](test/hummingbot/connector/exchange/backpack/test_backpack_web_utils.py)
- [test/hummingbot/connector/exchange/bitget/test_bitget_api_order_book_data_source.py](test/hummingbot/connector/exchange/bitget/test_bitget_api_order_book_data_source.py)
- [test/hummingbot/connector/exchange/bitget/test_bitget_api_user_stream_data_source.py](test/hummingbot/connector/exchange/bitget/test_bitget_api_user_stream_data_source.py)
- [test/hummingbot/connector/exchange/bitget/test_bitget_exchange.py](test/hummingbot/connector/exchange/bitget/test_bitget_exchange.py)
- [test/hummingbot/connector/exchange/bitmart/test_bitmart_api_order_book_data_source.py](test/hummingbot/connector/exchange/bitmart/test_bitmart_api_order_book_data_source.py)
- [test/hummingbot/connector/exchange/bitmart/test_bitmart_api_user_stream_data_source.py](test/hummingbot/connector/exchange/bitmart/test_bitmart_api_user_stream_data_source.py)
- [test/hummingbot/connector/exchange/bitmart/test_bitmart_exchange.py](test/hummingbot/connector/exchange/bitmart/test_bitmart_exchange.py)
- [test/hummingbot/connector/exchange/bitstamp/test_bitstamp_api_order_book_data_source.py](test/hummingbot/connector/exchange/bitstamp/test_bitstamp_api_order_book_data_source.py)
- [test/hummingbot/connector/exchange/bitstamp/test_bitstamp_api_user_stream_data_source.py](test/hummingbot/connector/exchange/bitstamp/test_bitstamp_api_user_stream_data_source.py)
- [test/hummingbot/connector/exchange/bitstamp/test_bitstamp_auth.py](test/hummingbot/connector/exchange/bitstamp/test_bitstamp_auth.py)
- [test/hummingbot/connector/exchange/bitstamp/test_bitstamp_exchange.py](test/hummingbot/connector/exchange/bitstamp/test_bitstamp_exchange.py)
- [test/hummingbot/connector/exchange/bitstamp/test_bitstamp_utils.py](test/hummingbot/connector/exchange/bitstamp/test_bitstamp_utils.py)
- [test/hummingbot/connector/exchange/bitstamp/test_bitstamp_web_utils.py](test/hummingbot/connector/exchange/bitstamp/test_bitstamp_web_utils.py)
- [test/hummingbot/connector/exchange/coinbase_advanced_trade/test_coinbase_advanced_trade_api_order_book_data_source.py](test/hummingbot/connector/exchange/coinbase_advanced_trade/test_coinbase_advanced_trade_api_order_book_data_source.py)
- [test/hummingbot/connector/exchange/coinbase_advanced_trade/test_coinbase_advanced_trade_api_user_stream_data_source.py](test/hummingbot/connector/exchange/coinbase_advanced_trade/test_coinbase_advanced_trade_api_user_stream_data_source.py)
- [test/hummingbot/connector/exchange/coinbase_advanced_trade/test_coinbase_advanced_trade_auth.py](test/hummingbot/connector/exchange/coinbase_advanced_trade/test_coinbase_advanced_trade_auth.py)
- [test/hummingbot/connector/exchange/coinbase_advanced_trade/test_coinbase_advanced_trade_exchange.py](test/hummingbot/connector/exchange/coinbase_advanced_trade/test_coinbase_advanced_trade_exchange.py)
- [test/hummingbot/connector/exchange/coinbase_advanced_trade/test_coinbase_advanced_trade_order_book.py](test/hummingbot/connector/exchange/coinbase_advanced_trade/test_coinbase_advanced_trade_order_book.py)
- [test/hummingbot/connector/exchange/coinbase_advanced_trade/test_coinbase_advanced_trade_utils.py](test/hummingbot/connector/exchange/coinbase_advanced_trade/test_coinbase_advanced_trade_utils.py)
- [test/hummingbot/connector/exchange/cube/test_cube_api_order_book_data_source.py](test/hummingbot/connector/exchange/cube/test_cube_api_order_book_data_source.py)
- [test/hummingbot/connector/exchange/cube/test_cube_api_user_stream_data_source.py](test/hummingbot/connector/exchange/cube/test_cube_api_user_stream_data_source.py)
- [test/hummingbot/connector/exchange/cube/test_cube_exchange.py](test/hummingbot/connector/exchange/cube/test_cube_exchange.py)
- [test/hummingbot/connector/exchange/cube/test_cube_order_book.py](test/hummingbot/connector/exchange/cube/test_cube_order_book.py)
- [test/hummingbot/connector/exchange/derive/__init__.py](test/hummingbot/connector/exchange/derive/__init__.py)
- [test/hummingbot/connector/exchange/derive/test_derive_api_order_book_data_source.py](test/hummingbot/connector/exchange/derive/test_derive_api_order_book_data_source.py)
- [test/hummingbot/connector/exchange/derive/test_derive_api_user_stream_data_source.py](test/hummingbot/connector/exchange/derive/test_derive_api_user_stream_data_source.py)
- [test/hummingbot/connector/exchange/derive/test_derive_auth.py](test/hummingbot/connector/exchange/derive/test_derive_auth.py)
- [test/hummingbot/connector/exchange/derive/test_derive_exchange.py](test/hummingbot/connector/exchange/derive/test_derive_exchange.py)
- [test/hummingbot/connector/exchange/derive/test_derive_utils.py](test/hummingbot/connector/exchange/derive/test_derive_utils.py)
- [test/hummingbot/connector/exchange/dexalot/data_sources/test_dexalot_data_source.py](test/hummingbot/connector/exchange/dexalot/data_sources/test_dexalot_data_source.py)
- [test/hummingbot/connector/exchange/dexalot/programmable_client.py](test/hummingbot/connector/exchange/dexalot/programmable_client.py)
- [test/hummingbot/connector/exchange/dexalot/test_dexalot_exchange.py](test/hummingbot/connector/exchange/dexalot/test_dexalot_exchange.py)
- [test/hummingbot/connector/exchange/foxbit/__init__.py](test/hummingbot/connector/exchange/foxbit/__init__.py)
- [test/hummingbot/connector/exchange/foxbit/test_foxbit_api_order_book_data_source.py](test/hummingbot/connector/exchange/foxbit/test_foxbit_api_order_book_data_source.py)
- [test/hummingbot/connector/exchange/foxbit/test_foxbit_auth.py](test/hummingbot/connector/exchange/foxbit/test_foxbit_auth.py)
- [test/hummingbot/connector/exchange/foxbit/test_foxbit_exchange.py](test/hummingbot/connector/exchange/foxbit/test_foxbit_exchange.py)
- [test/hummingbot/connector/exchange/foxbit/test_foxbit_order_book.py](test/hummingbot/connector/exchange/foxbit/test_foxbit_order_book.py)
- [test/hummingbot/connector/exchange/foxbit/test_foxbit_user_stream_data_source.py](test/hummingbot/connector/exchange/foxbit/test_foxbit_user_stream_data_source.py)
- [test/hummingbot/connector/exchange/foxbit/test_foxbit_utils.py](test/hummingbot/connector/exchange/foxbit/test_foxbit_utils.py)
- [test/hummingbot/connector/exchange/foxbit/test_foxbit_web_utils.py](test/hummingbot/connector/exchange/foxbit/test_foxbit_web_utils.py)
- [test/hummingbot/connector/exchange/injective_v2/data_sources/test_injective_data_source.py](test/hummingbot/connector/exchange/injective_v2/data_sources/test_injective_data_source.py)
- [test/hummingbot/connector/exchange/injective_v2/programmable_query_executor.py](test/hummingbot/connector/exchange/injective_v2/programmable_query_executor.py)
- [test/hummingbot/connector/exchange/injective_v2/test_injective_v2_api_order_book_data_source.py](test/hummingbot/connector/exchange/injective_v2/test_injective_v2_api_order_book_data_source.py)
- [test/hummingbot/connector/exchange/injective_v2/test_injective_v2_exchange_for_delegated_account.py](test/hummingbot/connector/exchange/injective_v2/test_injective_v2_exchange_for_delegated_account.py)
- [test/hummingbot/connector/exchange/injective_v2/test_injective_v2_utils.py](test/hummingbot/connector/exchange/injective_v2/test_injective_v2_utils.py)
- [test/hummingbot/connector/exchange/kraken/test_kraken_api_order_book_data_source.py](test/hummingbot/connector/exchange/kraken/test_kraken_api_order_book_data_source.py)
- [test/hummingbot/connector/exchange/kraken/test_kraken_api_user_stream_data_source.py](test/hummingbot/connector/exchange/kraken/test_kraken_api_user_stream_data_source.py)
- [test/hummingbot/connector/exchange/kraken/test_kraken_auth.py](test/hummingbot/connector/exchange/kraken/test_kraken_auth.py)
- [test/hummingbot/connector/exchange/kraken/test_kraken_exchange.py](test/hummingbot/connector/exchange/kraken/test_kraken_exchange.py)
- [test/hummingbot/connector/exchange/kraken/test_kraken_order_book.py](test/hummingbot/connector/exchange/kraken/test_kraken_order_book.py)
- [test/hummingbot/connector/exchange/kraken/test_kraken_utils.py](test/hummingbot/connector/exchange/kraken/test_kraken_utils.py)
- [test/hummingbot/connector/exchange/kraken/test_kraken_web_utils.py](test/hummingbot/connector/exchange/kraken/test_kraken_web_utils.py)
- [test/hummingbot/connector/exchange/lighter/test_lighter_api_utils.py](test/hummingbot/connector/exchange/lighter/test_lighter_api_utils.py)
- [test/hummingbot/connector/exchange/lighter/test_lighter_exchange.py](test/hummingbot/connector/exchange/lighter/test_lighter_exchange.py)
- [test/hummingbot/connector/exchange/mexc/test_mexc_api_order_book_data_source.py](test/hummingbot/connector/exchange/mexc/test_mexc_api_order_book_data_source.py)
- [test/hummingbot/connector/exchange/mexc/test_mexc_exchange.py](test/hummingbot/connector/exchange/mexc/test_mexc_exchange.py)
- [test/hummingbot/connector/exchange/mexc/test_mexc_order_book.py](test/hummingbot/connector/exchange/mexc/test_mexc_order_book.py)
- [test/hummingbot/connector/exchange/mexc/test_mexc_user_stream_data_source.py](test/hummingbot/connector/exchange/mexc/test_mexc_user_stream_data_source.py)
- [test/hummingbot/connector/exchange/mexc/test_mexc_utils.py](test/hummingbot/connector/exchange/mexc/test_mexc_utils.py)
- [test/hummingbot/connector/exchange/vertex/test_vertex_api_order_book_data_source.py](test/hummingbot/connector/exchange/vertex/test_vertex_api_order_book_data_source.py)
- [test/hummingbot/connector/exchange/vertex/test_vertex_api_user_stream_data_source.py](test/hummingbot/connector/exchange/vertex/test_vertex_api_user_stream_data_source.py)
- [test/hummingbot/connector/exchange/vertex/test_vertex_auth.py](test/hummingbot/connector/exchange/vertex/test_vertex_auth.py)
- [test/hummingbot/connector/exchange/vertex/test_vertex_exchange.py](test/hummingbot/connector/exchange/vertex/test_vertex_exchange.py)
- [test/hummingbot/connector/exchange/vertex/test_vertex_order_book.py](test/hummingbot/connector/exchange/vertex/test_vertex_order_book.py)
- [test/hummingbot/connector/exchange/vertex/test_vertex_utils.py](test/hummingbot/connector/exchange/vertex/test_vertex_utils.py)
- [test/hummingbot/connector/exchange/vertex/test_vertex_web_utils.py](test/hummingbot/connector/exchange/vertex/test_vertex_web_utils.py)
- [test/hummingbot/connector/other/test_derive_common_utils.py](test/hummingbot/connector/other/test_derive_common_utils.py)
- [test/hummingbot/connector/test_utils.py](test/hummingbot/connector/test_utils.py)
- [test/hummingbot/connector/utilities/oms_connector/test_oms_connector_api_order_book_data_source.py](test/hummingbot/connector/utilities/oms_connector/test_oms_connector_api_order_book_data_source.py)
- [test/hummingbot/connector/utilities/oms_connector/test_oms_connector_api_user_stream_data_source.py](test/hummingbot/connector/utilities/oms_connector/test_oms_connector_api_user_stream_data_source.py)
- [test/hummingbot/core/rate_oracle/sources/test_aevo_rate_source.py](test/hummingbot/core/rate_oracle/sources/test_aevo_rate_source.py)
- [test/hummingbot/core/rate_oracle/sources/test_cube_rate_source.py](test/hummingbot/core/rate_oracle/sources/test_cube_rate_source.py)
- [test/hummingbot/core/rate_oracle/sources/test_derive_rate_source.py](test/hummingbot/core/rate_oracle/sources/test_derive_rate_source.py)
- [test/hummingbot/data_feed/candles_feed/evedex_perpetual_candles/test_evedex_perpetual_candles.py](test/hummingbot/data_feed/candles_feed/evedex_perpetual_candles/test_evedex_perpetual_candles.py)
- [test/hummingbot/data_feed/candles_feed/lighter_spot_candles/test_lighter_spot_candles.py](test/hummingbot/data_feed/candles_feed/lighter_spot_candles/test_lighter_spot_candles.py)
- [test/hummingbot/strategy/test_strategy_base.py](test/hummingbot/strategy/test_strategy_base.py)

</details>



This section surveys the secondary exchange connectors within the Hummingbot repository. While they follow the standard architecture of `ExchangePyBase` or `PerpetualDerivativePyBase`, these connectors implement unique authentication schemes, specialized data sources (such as Injective's grantee model), or protocol-specific design choices required by their respective infrastructures.

## 1. Injective V2 (Spot and Perpetual)

The Injective V2 connector is built on a modular data source architecture to support various account access modes, including standard private keys, read-only access, and grantee (delegated) accounts.

### 1.1 Data Source Architecture
The connector uses `InjectiveDataSource` [hummingbot/connector/exchange/injective_v2/data_sources/injective_data_source.py:48-50]() as an abstract base. Specialized implementations include:
*   **Grantee Data Source**: `InjectiveGranteeDataSource` allows a bot to trade on behalf of another account using Injective's Authz module [hummingbot/connector/exchange/injective_v2/injective_v2_utils.py:19-21]().
*   **Read-Only Data Source**: `InjectiveReadOnlyDataSource` provides market data without requiring private keys [hummingbot/connector/exchange/injective_v2/injective_v2_utils.py:22-24]().

### 1.2 Key Components
*   **Query Executor**: `InjectiveQueryExecutor` handles gRPC and REST interactions with the Injective chain [hummingbot/connector/exchange/injective_v2/injective_query_executor.py:20]().
*   **Composer**: Uses `pyinjective.composer_v2.Composer` to construct on-chain messages for spot and derivative markets [hummingbot/connector/exchange/injective_v2/data_sources/injective_data_source.py:13]().
*   **Fee Calculation**: Supports both simulated and message-based gas heuristics [hummingbot/connector/exchange/injective_v2/injective_v2_utils.py:54-88]().

**Sources:** [hummingbot/connector/exchange/injective_v2/data_sources/injective_data_source.py](), [hummingbot/connector/exchange/injective_v2/injective_v2_utils.py](), [hummingbot/connector/exchange/injective_v2/injective_query_executor.py]()

---

## 2. Coinbase Advanced Trade

The `CoinbaseAdvancedTradeExchange` replaces the legacy Coinbase Pro connector. It utilizes a modern WebSocket implementation and a specific authentication pattern.

### 2.1 Authentication and Data Flow
Authentication requires a `C-B-ACCESS-KEY`, `C-B-ACCESS-SIGN`, and `C-B-ACCESS-TIMESTAMP`.
The order book implementation (`CoinbaseAdvancedTradeOrderBook`) manages sequence numbers across different channels to ensure data integrity [hummingbot/connector/exchange/coinbase_advanced_trade/coinbase_advanced_trade_order_book.py:21]().

### 2.2 Order Book Logic
| Function | Role |
| :--- | :--- |
| `snapshot_message_from_exchange` | Parses the `pricebook` snapshot from REST/WS [hummingbot/connector/exchange/coinbase_advanced_trade/coinbase_advanced_trade_order_book.py:33-51]() |
| `diff_message_from_exchange` | Processes `l2_data` channel updates [hummingbot/connector/exchange/coinbase_advanced_trade/coinbase_advanced_trade_order_book.py:54-118]() |
| `trade_message_from_exchange` | Processes `market_trades` channel updates [hummingbot/connector/exchange/coinbase_advanced_trade/coinbase_advanced_trade_order_book.py:121-166]() |

**Sources:** [hummingbot/connector/exchange/coinbase_advanced_trade/coinbase_advanced_trade_exchange.py](), [hummingbot/connector/exchange/coinbase_advanced_trade/coinbase_advanced_trade_order_book.py]()

---

## 3. Specialized Spot Connectors (Kraken, BitMart, Backpack, Cube)

These connectors implement standard CEX patterns but feature unique ID generation and rate-limiting tiers.

### 3.1 Kraken
Kraken utilizes an API tier system (Starter, Intermediate, Pro) which dictates rate limits [hummingbot/connector/exchange/kraken/kraken_exchange.py:51-62]().
*   **Order IDs**: Uses `get_new_numeric_client_order_id` for compatibility with Kraken's integer-based `userref` [hummingbot/connector/exchange/kraken/kraken_exchange.py:22]().
*   **Throttler**: The `AsyncThrottler` is dynamically built based on the `KrakenAPITier` [hummingbot/connector/exchange/kraken/kraken_exchange.py:129-137]().

### 3.2 BitMart
*   **Authentication**: Uses `BitmartAuth` requiring an API Key, Secret, and a Memo [hummingbot/connector/exchange/bitmart/bitmart_exchange.py:41-43]().
*   **Balance Updates**: `real_time_balance_update` is set to `False` [hummingbot/connector/exchange/bitmart/bitmart_exchange.py:62](), meaning it relies on REST polling for account balances.

### 3.3 Backpack & Cube
Both connectors emphasize high-performance WebSocket usage and numeric client order IDs.
*   **Backpack**: Overrides `buy()` and `sell()` to ensure `uint32` order IDs are generated via `NonceCreator` [hummingbot/connector/exchange/backpack/backpack_exchange.py:122-161]().
*   **Cube**: Uses Protobuf-based WebSocket messages (via `trade_pb2`) for low-latency trade execution [hummingbot/connector/exchange/cube/cube_exchange.py:14]().

**Sources:** [hummingbot/connector/exchange/kraken/kraken_exchange.py](), [hummingbot/connector/exchange/bitmart/bitmart_exchange.py](), [hummingbot/connector/exchange/backpack/backpack_exchange.py](), [hummingbot/connector/exchange/cube/cube_exchange.py]()

---

## 4. Derivative Connectors (Evedex, KuCoin, BitMart Perp, Derive)

These connectors extend `PerpetualDerivativePyBase` and handle position management.

### 4.1 Evedex Perpetual
*   **Authentication**: Uses `EvedexPerpetualAuth` which fetches a temporary access token from `/api/dx-feed/auth` for WebSocket authentication [hummingbot/connector/derivative/evedex_perpetual/evedex_perpetual_derivative.py:92-106]().
*   **Position Mode**: Exclusively supports `PositionMode.ONEWAY` [hummingbot/connector/derivative/evedex_perpetual/evedex_perpetual_derivative.py:68]().

### 4.2 KuCoin Perpetual
*   **Position Modes**: Only supports `PositionMode.ONEWAY` [hummingbot/connector/derivative/kucoin_perpetual/kucoin_perpetual_derivative.py:124-126]().
*   **Contract Logic**: Implements `get_quantity_of_contracts` and `get_value_of_contracts` to translate between base asset amounts and contract counts based on `min_base_amount_increment` [hummingbot/connector/derivative/kucoin_perpetual/kucoin_perpetual_derivative.py:136-150]().

### 4.3 BitMart Perpetual
*   **Position Modes**: Supports both `PositionMode.ONEWAY` and `PositionMode.HEDGE` [hummingbot/connector/derivative/bitmart_perpetual/bitmart_perpetual_derivative.py:130]().
*   **Error Handling**: Specifically detects "Order not exist" (code 40039) during status updates [hummingbot/connector/derivative/bitmart_perpetual/bitmart_perpetual_derivative.py:146-150]().

### 4.4 Derive Perpetual
*   **Sub-accounts**: Requires a `sub_id` and `account_type` during initialization to route requests to the correct collateral pool [hummingbot/connector/derivative/derive_perpetual/derive_perpetual_derivative.py:44-55]().
*   **Instrument Metadata**: Fetches instrument details (like `perp` type) via `_make_trading_pairs_request` [hummingbot/connector/derivative/derive_perpetual/derive_perpetual_derivative.py:159-171]().

**Sources:** [hummingbot/connector/derivative/evedex_perpetual/evedex_perpetual_derivative.py](), [hummingbot/connector/derivative/kucoin_perpetual/kucoin_perpetual_derivative.py](), [hummingbot/connector/derivative/bitmart_perpetual/bitmart_perpetual_derivative.py](), [hummingbot/connector/derivative/derive_perpetual/derive_perpetual_derivative.py]()

---

## 5. Data Flow and Entity Mapping

The following diagrams illustrate how these connectors map exchange-specific concepts to the Hummingbot internal framework.

### Connector Authentication and Initialization Flow
This diagram shows the relationship between the Exchange class, the Auth class, and the Web Assistants.

```mermaid
graph TD
    subgraph "Hummingbot_Core"
        A["ExchangePyBase"]
    end

    subgraph "Specific_Connector_Bitmart"
        B["BitmartExchange"]
        C["BitmartAuth"]
        D["BitmartAPIUserStreamDataSource"]
    end

    subgraph "Web_Layer"
        E["WebAssistantsFactory"]
        F["AsyncThrottler"]
    end

    B -- "inherits" --> A
    B -- "creates" --> C
    B -- "uses" --> E
    E -- "injects" --> C
    E -- "injects" --> F
    B -- "provides_auth_to" --> D
    D -- "calls" --> C["BitmartAuth.generate_auth_dict_websocket"]
```
**Sources:** [hummingbot/connector/exchange/bitmart/bitmart_exchange.py:142-160](), [hummingbot/connector/exchange/bitmart/bitmart_auth.py]()

### Order Lifecycle Mapping (Backpack Example)
This diagram bridges the Natural Language space of "Placing an Order" to the specific Code Entities used in the Backpack connector.

```mermaid
sequenceDiagram
    participant S as Strategy
    participant B as BackpackExchange
    participant N as NonceCreator
    participant W as WebAssistantsFactory
    participant E as Backpack_API

    S->>B: buy(trading_pair, amount, price)
    B->>N: get_new_numeric_client_order_id()
    Note over B,N: Uses MAX_ORDER_ID_LEN (32-bit)
    B->>B: _create_order()
    B->>W: get_rest_assistant()
    W->>E: POST /api/v1/order (signed)
    E-->>B: {"id": "exchange_id", "status": "New"}
    B->>B: _order_tracker.start_tracking_order()
```
**Sources:** [hummingbot/connector/exchange/backpack/backpack_exchange.py:122-141](), [hummingbot/connector/exchange/backpack/backpack_constants.py]()

---

## 6. Summary of Connector Attributes

| Connector | Base Class | Unique Feature | ID Pattern |
| :--- | :--- | :--- | :--- |
| **Injective V2** | `ExchangePyBase` | Grantee/Authz support | On-chain Hash |
| **Coinbase Adv** | `ExchangePyBase` | L2 Sequence Tracking | UUID |
| **Kraken** | `ExchangePyBase` | Tier-based Throttling | Numeric `userref` |
| **Backpack** | `ExchangePyBase` | High-perf Rust backend | Numeric `uint32` |
| **KuCoin Perp** | `PerpetualDerivativePyBase` | ONEWAY only | HB Partner Prefix |
| **BitMart Perp** | `PerpetualDerivativePyBase` | HEDGE mode support | HB Broker ID |
| **Derive Perp** | `PerpetualDerivativePyBase` | Sub-account ID routing | HB Broker ID |

**Sources:** [hummingbot/connector/exchange/kraken/kraken_exchange.py:129](), [hummingbot/connector/exchange/backpack/backpack_exchange.py:126](), [hummingbot/connector/derivative/kucoin_perpetual/kucoin_perpetual_derivative.py:88](), [hummingbot/connector/derivative/bitmart_perpetual/bitmart_perpetual_derivative.py:89](), [hummingbot/connector/derivative/derive_perpetual/derive_perpetual_derivative.py:102]()

---

# Page: Gateway System

# Gateway System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/client/command/__init__.py](hummingbot/client/command/__init__.py)
- [hummingbot/client/command/balance_command.py](hummingbot/client/command/balance_command.py)
- [hummingbot/client/command/command_utils.py](hummingbot/client/command/command_utils.py)
- [hummingbot/client/command/config_command.py](hummingbot/client/command/config_command.py)
- [hummingbot/client/command/connect_command.py](hummingbot/client/command/connect_command.py)
- [hummingbot/client/command/create_command.py](hummingbot/client/command/create_command.py)
- [hummingbot/client/command/exit_command.py](hummingbot/client/command/exit_command.py)
- [hummingbot/client/command/gateway_api_manager.py](hummingbot/client/command/gateway_api_manager.py)
- [hummingbot/client/command/gateway_approve_command.py](hummingbot/client/command/gateway_approve_command.py)
- [hummingbot/client/command/gateway_command.py](hummingbot/client/command/gateway_command.py)
- [hummingbot/client/command/gateway_lp_command.py](hummingbot/client/command/gateway_lp_command.py)
- [hummingbot/client/command/gateway_pool_command.py](hummingbot/client/command/gateway_pool_command.py)
- [hummingbot/client/command/gateway_swap_command.py](hummingbot/client/command/gateway_swap_command.py)
- [hummingbot/client/command/import_command.py](hummingbot/client/command/import_command.py)
- [hummingbot/client/command/lp_command_utils.py](hummingbot/client/command/lp_command_utils.py)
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
- [hummingbot/connector/gateway/gateway.py](hummingbot/connector/gateway/gateway.py)
- [hummingbot/connector/gateway/gateway_base.py](hummingbot/connector/gateway/gateway_base.py)
- [hummingbot/core/gateway/__init__.py](hummingbot/core/gateway/__init__.py)
- [hummingbot/core/gateway/gateway_http_client.py](hummingbot/core/gateway/gateway_http_client.py)
- [hummingbot/core/rate_oracle/__init__.py](hummingbot/core/rate_oracle/__init__.py)
- [hummingbot/core/rate_oracle/utils.py](hummingbot/core/rate_oracle/utils.py)
- [hummingbot/core/utils/async_call_scheduler.py](hummingbot/core/utils/async_call_scheduler.py)
- [hummingbot/core/utils/gateway_config_utils.py](hummingbot/core/utils/gateway_config_utils.py)
- [hummingbot/core/utils/trading_pair_fetcher.py](hummingbot/core/utils/trading_pair_fetcher.py)
- [hummingbot/data_feed/amm_gateway_data_feed.py](hummingbot/data_feed/amm_gateway_data_feed.py)
- [hummingbot/data_feed/market_data_provider.py](hummingbot/data_feed/market_data_provider.py)
- [hummingbot/user/user_balances.py](hummingbot/user/user_balances.py)
- [test/hummingbot/client/command/test_gateway_lp_command.py](test/hummingbot/client/command/test_gateway_lp_command.py)
- [test/hummingbot/client/command/test_gateway_pool_command.py](test/hummingbot/client/command/test_gateway_pool_command.py)
- [test/hummingbot/client/config/test_security.py](test/hummingbot/client/config/test_security.py)
- [test/hummingbot/connector/gateway/test_command_utils_lp.py](test/hummingbot/connector/gateway/test_command_utils_lp.py)
- [test/hummingbot/data_feed/test_amm_gateway_data_feed.py](test/hummingbot/data_feed/test_amm_gateway_data_feed.py)
- [test/hummingbot/data_feed/test_market_data_provider.py](test/hummingbot/data_feed/test_market_data_provider.py)
- [test/hummingbot/data_feed/test_wallet_tracker_data_feed.py](test/hummingbot/data_feed/test_wallet_tracker_data_feed.py)

</details>



This page provides an overview of the Gateway middleware system: what it is, why it exists, how Hummingbot communicates with it, and how the internal components relate to each other. It covers the communication model, the connector class hierarchy, the status monitoring system, path management, and the error code taxonomy.

For the detailed `GatewayHttpClient` API reference, see [Gateway HTTP Client](#5.1).
For the `GatewayBase` and `Gateway` (unified swap/LP) connector classes, see [Gateway Connectors](#5.2).
For the CLI commands exposed to the user (`gateway connect`, `gateway swap`, `gateway lp`, etc.), see [Gateway Commands](#5.3).

---

## What Gateway Is

Gateway is a **separate process** (a Node.js/TypeScript service in a different repository) that acts as a middleware layer between Hummingbot and DeFi protocols. Hummingbot cannot directly speak the on-chain protocols needed to interact with DEXes like Uniswap or Raydium. Gateway abstracts that complexity by exposing a simple REST API that Hummingbot calls over HTTPS with mutual TLS (mTLS).

The separation of concerns is:

| Concern | Where it lives |
|---|---|
| Strategy logic, order tracking, event system | Hummingbot (this repo) |
| REST API client, connector abstraction | `hummingbot/core/gateway/` and `hummingbot/connector/gateway/` |
| Blockchain interactions, wallet signing, DEX SDKs | External Gateway service (separate repo) |

---

## Overall Communication Model

The communication flow starts from a Strategy calling standard connector methods, which are translated into REST API calls by a specialized HTTP client.

**Gateway communication stack:**

```mermaid
flowchart TD
    subgraph "Hummingbot Process"
    S["Strategy\n(e.g. AmmArbStrategy)"]
    C["Gateway\n(hummingbot.connector.gateway.gateway.Gateway)"]
    H["GatewayHttpClient\n(hummingbot.core.gateway.gateway_http_client.GatewayHttpClient)"]
    end

    subgraph "External Gateway Process"
    G["Gateway Service\n(Node.js REST API)"]
    end

    subgraph "Blockchain"
    N["Blockchain Node\n(RPC endpoint)"]
    D["DEX Protocol\n(Uniswap, Raydium, etc.)"]
    end

    S -->|"buy() / sell() / add_liquidity()"| C
    C -->|"get_price() / execute_swap() / clmm_open_position()"| H
    H -->|"HTTPS + mTLS\n(aiohttp.ClientSession)"| G
    G -->|"JSON-RPC"| N
    N -->|"on-chain tx"| D
```

Sources: [hummingbot/connector/gateway/gateway.py:94-113](), [hummingbot/core/gateway/gateway_http_client.py:409-483](), [hummingbot/core/gateway/gateway_http_client.py:105-141]()

---

## Connector Type System

Gateway connectors are identified by a string in the format `{protocol}/{type}`, such as `uniswap/amm`, `raydium/clmm`, or `jupiter/router`. The type suffix determines how `GatewayHttpClient` constructs its API paths and which operations the connector supports.

| Suffix | Connector Category | Liquidity model |
|---|---|---|
| `/clmm` | Concentrated Liquidity | Range-bound liquidity (e.g. Uniswap V3) |
| `/amm` | Automated Market Maker | Constant-product pools (e.g. Uniswap V2) |
| `/router` | Aggregator/Router | Swap-only pathfinding (e.g. Jupiter) |

Sources: [hummingbot/client/settings.py:158-166](), [hummingbot/core/gateway/gateway_http_client.py:14-22]()

---

## Component Map

**Key classes in the Gateway subsystem:**

```mermaid
classDiagram
    class GatewayHttpClient {
        <<Singleton>>
        +_gateway_status GatewayStatus
        +_gateway_ready_event asyncio.Event
        +_monitor_task asyncio.Task
        +get_instance() GatewayHttpClient
        +ping_gateway() bool
        +start_monitor()
        +get_price(chain, network, connector, base, quote, amount, side)
        +execute_swap(chain, network, connector, address, base, quote, amount, side, price)
        +get_balances(chain, network, address, tokens)
    }

    class GatewayBase {
        <<Abstract>>
        +_connector_name str
        +_chain str
        +_network str
        +_wallet_address str
        +start_network()
        +update_balances()
        +_get_gateway_instance() GatewayHttpClient
    }

    class Gateway {
        +buy(pair, amount, order_type, price)
        +sell(pair, amount, order_type, price)
        +add_liquidity(pair, amount, lower_price, upper_price)
        +remove_liquidity(pair, token_id)
    }

    class GatewayPaths {
        +local_conf_path Path
        +local_certs_path Path
        +local_logs_path Path
        +mount_conf_path Path
    }

    GatewayBase --> GatewayHttpClient : "calls REST API via"
    Gateway --|> GatewayBase : "implements Swap/LP"
    GatewayPaths --* GatewayHttpClient : "provides cert/config paths"
```

Sources: [hummingbot/core/gateway/gateway_http_client.py:63-97](), [hummingbot/connector/gateway/gateway_base.py:64-119](), [hummingbot/connector/gateway/gateway.py:94-113](), [hummingbot/core/gateway/__init__.py:20-41]()

---

## `GatewayHttpClient` — Singleton HTTP Client

`GatewayHttpClient` (in [hummingbot/core/gateway/gateway_http_client.py]()) is the single point of contact for all communication with the external Gateway service.

### mTLS Connection
To ensure security, Gateway requires mutual TLS. The client session is configured in `_http_client()` using certificates located in the `certs/` directory. It uses the password from `Security.secrets_manager` to decrypt the client key.

Sources: [hummingbot/core/gateway/gateway_http_client.py:105-141]()

### Status Monitor Loop
The `start_monitor()` method initiates a background loop that polls the Gateway `/` (ping) and `/status` endpoints. It transitions the `_gateway_status` between `ONLINE` and `OFFLINE`, and populates `_gateway_config_keys` with available configuration options from the middleware.

Sources: [hummingbot/core/gateway/gateway_http_client.py:178-202](), [hummingbot/core/gateway/gateway_http_client.py:203-240]()

---

## Gateway Connector Hierarchy

Hummingbot uses a unified connector architecture for Gateway to handle the variety of DeFi protocols.

### `GatewayBase`
The base class [hummingbot/connector/gateway/gateway_base.py:64-143]() manages common boilerplate:
- **Wallet/Network Detection**: Automatically fetches the default wallet and network for a given chain if not specified.
- **Balance Polling**: Periodically calls the Gateway `/chain/balance` endpoint to update the bot's inventory.
- **Order Tracking**: Uses `ClientOrderTracker` to manage the lifecycle of on-chain transactions.

### `Gateway` (Unified Connector)
The `Gateway` class [hummingbot/connector/gateway/gateway.py:94-113]() implements both the `GatewaySwap` and `GatewayLp` interfaces. This allows a single connector instance to perform standard swaps (AMM/Router) and manage liquidity positions (AMM/CLMM).

---

## Path Management

`GatewayPaths` handles the directory structure for Hummingbot and Gateway coordination, ensuring that Docker volume mounts or local source paths are correctly mapped for certificates and configurations.

| Path Type | Purpose | Default Location |
|---|---|---|
| `conf` | YAML configuration files for chains/connectors | `gateway/conf` |
| `certs` | mTLS CA, Client Cert, and Client Key | `certs/` |
| `logs` | Logs generated by the Gateway Node.js process | `gateway/logs` |

Sources: [hummingbot/core/gateway/__init__.py:50-82](), [hummingbot/client/settings.py:45-52]()

---

## Error Handling

Gateway uses a specific set of error codes defined in `GatewayError` to communicate on-chain failures back to Hummingbot.

| Error Code | Enum Name | Description |
|---|---|---|
| 1003 | `OutOfGas` | The transaction failed because the gas limit was hit. |
| 1007 | `TradeFailed` | General execution failure on the DEX. |
| 1012 | `InvalidNonceError` | The account nonce is out of sync with the blockchain. |
| 1024 | `SimulationError` | The pre-flight transaction simulation failed. |

Sources: [hummingbot/core/gateway/gateway_http_client.py:38-61]()

---

## Gateway Commands

The Hummingbot CLI provides a suite of `gateway` commands to manage the middleware without leaving the terminal. These are implemented in `GatewayCommand` and delegated to specific managers like `GatewayChainApiManager`.

- `gateway connect`: Manages wallets and chain connections.
- `gateway balance`: Displays on-chain balances.
- `gateway config`: Interactively updates Gateway's internal configuration (e.g., RPC nodes, gas limits).
- `gateway generate-certs`: Creates the mTLS certificates required for the HTTPS connection.

For details, see [Gateway Commands](#5.3).

Sources: [hummingbot/client/command/gateway_command.py:46-67](), [hummingbot/client/command/gateway_api_manager.py:20-50]()

---

# Page: Gateway HTTP Client

# Gateway HTTP Client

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
- [hummingbot/core/gateway/__init__.py](hummingbot/core/gateway/__init__.py)
- [hummingbot/core/gateway/gateway_http_client.py](hummingbot/core/gateway/gateway_http_client.py)
- [hummingbot/core/utils/async_call_scheduler.py](hummingbot/core/utils/async_call_scheduler.py)
- [hummingbot/core/utils/gateway_config_utils.py](hummingbot/core/utils/gateway_config_utils.py)
- [hummingbot/core/utils/ssl_cert.py](hummingbot/core/utils/ssl_cert.py)
- [hummingbot/core/utils/trading_pair_fetcher.py](hummingbot/core/utils/trading_pair_fetcher.py)
- [hummingbot/user/user_balances.py](hummingbot/user/user_balances.py)
- [test/hummingbot/client/config/test_security.py](test/hummingbot/client/config/test_security.py)
- [test/hummingbot/core/utils/__init__.py](test/hummingbot/core/utils/__init__.py)
- [test/hummingbot/core/utils/test_ssl_cert.py](test/hummingbot/core/utils/test_ssl_cert.py)

</details>



The `GatewayHttpClient` is a singleton HTTP client that provides the communication layer between Hummingbot core and the external Gateway service. It handles all REST API requests to Gateway, monitors Gateway availability via a polling loop, manages mutual TLS (mTLS) connections with client certificates, and maintains metadata about available connectors, chains, and networks.

**Sources:** [hummingbot/core/gateway/gateway_http_client.py:64-142](), [hummingbot/client/command/gateway_command.py:19-19]()

## Architecture Overview

The `GatewayHttpClient` acts as the centralized bridge to all DeFi and blockchain interactions. It provides a unified interface for wallet management, token swaps, liquidity provision, balance queries, and transaction monitoring across multiple blockchain networks.

### System Diagram

```mermaid
graph TB
    subgraph "Hummingbot Client Process"
        APP["HummingbotApplication"]
        G_CMD["GatewayCommand<br/>gateway_command.py"]
        
        subgraph "Gateway Client Singleton"
            GHC["GatewayHttpClient<br/>gateway_http_client.py"]
            MONITOR["_monitor_loop()<br/>Polls Gateway every 2s"]
            SSL["_http_client()<br/>mTLS Cert Management"]
        end
        
        subgraph "Gateway Connectors"
            G_BASE["GatewayBase"]
            G_CONN["Gateway Connector<br/>(Unified)"]
        end
    end
    
    subgraph "External Gateway Service"
        G_API["Express API Server<br/>Port 15888 (mTLS)"]
        G_CORE["Gateway Core Logic"]
    end
    
    APP --> G_CMD
    G_CMD --> GHC
    G_BASE --> GHC
    G_CONN --> GHC
    
    GHC --> MONITOR
    GHC --> SSL
    
    SSL -.->|"mTLS (client_cert.pem)"| G_API
    MONITOR --> G_API
    GHC -->|"api_request()"| G_API
    
    G_API --> G_CORE
```

**Sources:** [hummingbot/core/gateway/gateway_http_client.py:64-142](), [hummingbot/client/command/gateway_command.py:36-67](), [hummingbot/client/hummingbot_application.py:116-117]()

### Component Responsibilities

| Component | Responsibility | Key Entities |
|-----------|---------------|-------------|
| **GatewayHttpClient** | Singleton HTTP client for Gateway API | `GatewayHttpClient.get_instance()` |
| **Status Monitor** | Polls Gateway health and updates chain metadata | `_monitor_loop()`, `GatewayStatus` |
| **mTLS Manager** | Manages SSL contexts and client certificates | `_http_client()`, `reload_certs()` |
| **API Dispatcher** | Core method for all REST communication | `api_request()` |
| **GatewayCommand** | CLI entry points for manual Gateway interaction | `GatewayCommand.gateway_status()` |

**Sources:** [hummingbot/core/gateway/gateway_http_client.py:33-37](), [hummingbot/core/gateway/gateway_http_client.py:79-83](), [hummingbot/client/command/gateway_command.py:70-133]()

## mTLS Connection Model

Hummingbot uses mutual TLS (mTLS) to secure communication with Gateway. This requires both the server and the client to present valid certificates.

### Certificate Management
The client loads certificates from the local `certs/` directory, which are typically generated via the `gateway generate-certs` command.

- **CA Certificate**: `ca_cert.pem` used to verify the Gateway server.
- **Client Certificate**: `client_cert.pem` presented by Hummingbot to Gateway.
- **Client Key**: `client_key.pem` used for signing, encrypted with the Hummingbot client password.

**Sources:** [hummingbot/core/gateway/gateway_http_client.py:112-127](), [hummingbot/client/settings.py:50-52](), [hummingbot/client/command/gateway_command.py:105-106]()

### SSL Context Initialization
The `_http_client` method creates a shared `aiohttp.ClientSession` with a specific SSL context:

1. Retrieves the client password from `Security.secrets_manager`.
2. Loads the CA certificate to verify Gateway.
3. Loads the client certificate and private key chain.
4. Configures a `TCPConnector` with the SSL context and connection limits (100 total, 30 per host).

**Sources:** [hummingbot/core/gateway/gateway_http_client.py:105-140](), [hummingbot/client/config/security.py:17-17]()

## Status Monitor Loop

The `_monitor_loop` is an asynchronous task started by `start_monitor()` that ensures Hummingbot stays synchronized with the Gateway service's state.

### Polling Logic
- **Interval**: Runs every 2.0 seconds (`POLL_INTERVAL`).
- **Health Check**: Calls `ping_gateway()` to check basic connectivity.
- **Metadata Sync**: When Gateway transitions from `OFFLINE` to `ONLINE`, the loop fetches:
    - **Connectors**: Available DEX implementations via `get_connectors()`.
    - **Chains**: Supported blockchain networks via `get_chains()`.
    - **Namespaces**: Configuration groups via `get_namespaces()`.
- **Status Update**: Updates `_gateway_status` and triggers `_gateway_ready_event.set()`.

**Sources:** [hummingbot/core/gateway/gateway_http_client.py:29-30](), [hummingbot/core/gateway/gateway_http_client.py:178-188](), [hummingbot/core/gateway/gateway_http_client.py:203-289]()

## Core API Request Methods

The `api_request` method is the low-level dispatcher for all HTTP calls. It handles URL construction, session management, and standardized error logging.

### Method Signature
`async def api_request(self, method: str, path_url: str, params: Dict[str, Any] = {}, fail_silently: bool = False, use_body: bool = False)`

**Sources:** [hummingbot/core/gateway/gateway_http_client.py:409-477]()

### Specialized Domain Methods

The client provides high-level wrappers for specific Gateway domains:

| Domain | Key Methods | Endpoint Patterns |
|--------|-------------|-------------------|
| **Wallets** | `add_wallet()`, `get_wallets()`, `remove_wallet()` | `/wallet/...` |
| **Balances** | `get_balances()`, `get_allowances()`, `approve_token()` | `/chains/...` |
| **AMM Swaps** | `quote_swap()`, `execute_swap()`, `get_price()` | `/connectors/{name}/...` |
| **Liquidity** | `clmm_open_position()`, `clmm_close_position()`, `clmm_collect_fees()` | `/connectors/{name}/clmm/...` |
| **Config** | `get_configuration()`, `update_config()`, `post_restart()` | `/config/...` |

**Sources:** [hummingbot/core/gateway/gateway_http_client.py:532-544](), [hummingbot/core/gateway/gateway_http_client.py:600-635](), [hummingbot/core/gateway/gateway_http_client.py:640-714](), [hummingbot/core/gateway/gateway_http_client.py:719-852](), [hummingbot/core/gateway/gateway_http_client.py:1260-1350]()

## Wallet and Balance Management

Hummingbot delegates blockchain wallet security and transaction signing to Gateway. The `GatewayHttpClient` facilitates this by managing the "connected" state of wallets.

### Data Flow: Balance Fetching

```mermaid
sequenceDiagram
    participant Strat as Strategy / CLI
    participant GHC as GatewayHttpClient
    participant G_API as Gateway API
    participant Node as Blockchain Node
    
    Strat->>GHC: get_balances(chain, network, address, tokens)
    GHC->>GHC: api_request("POST", "chains/ethereum/balances", ...)
    GHC->>G_API: mTLS POST /chains/ethereum/balances
    G_API->>Node: RPC eth_getBalance / getTokenBalance
    Node-->>G_API: Hex Values
    G_API-->>GHC: JSON { "balances": { "ETH": "1.5", "USDC": "100" } }
    GHC-->>Strat: Dict[str, Decimal]
```

**Sources:** [hummingbot/core/gateway/gateway_http_client.py:640-663](), [hummingbot/client/command/gateway_command.py:74-75]()

## AMM and LP Operations

Gateway supports both standard Automated Market Makers (AMM) and Concentrated Liquidity Market Makers (CLMM).

### Operation Types
1. **Swap Quotes**: `quote_swap` fetches the expected execution price and gas fees for a specific amount.
2. **Swap Execution**: `execute_swap` submits the transaction to the blockchain via Gateway's signer.
3. **CLMM Position Management**:
    - `clmm_positions`: Lists active concentrated liquidity ranges.
    - `clmm_open_position`: Adds liquidity within a specific price tick range.
    - `clmm_collect_fees`: Claims accumulated trading fees from a specific NFT/Position ID.

**Sources:** [hummingbot/core/gateway/gateway_http_client.py:719-753](), [hummingbot/core/gateway/gateway_http_client.py:789-823](), [hummingbot/core/gateway/gateway_http_client.py:1260-1350](), [hummingbot/client/command/gateway_command.py:59-59]()

## Error Handling and Status Codes

The client maps Gateway's internal error codes to human-readable logs to assist in debugging blockchain failures.

| Code | GatewayError Enum | Description |
|------|-------------------|-------------|
| 1001 | `Network` | Node communication failure |
| 1003 | `OutOfGas` | Transaction ran out of gas |
| 1005 | `LoadWallet` | Failed to access encrypted wallet |
| 1012 | `InvalidNonceError` | Blockchain nonce mismatch |
| 1022 | `InsufficientBaseBalance` | Not enough base token for trade |

**Sources:** [hummingbot/core/gateway/gateway_http_client.py:38-62](), [hummingbot/core/gateway/gateway_http_client.py:349-394]()

---

# Page: Gateway Connectors

# Gateway Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/client/command/command_utils.py](hummingbot/client/command/command_utils.py)
- [hummingbot/client/command/gateway_approve_command.py](hummingbot/client/command/gateway_approve_command.py)
- [hummingbot/client/command/gateway_lp_command.py](hummingbot/client/command/gateway_lp_command.py)
- [hummingbot/client/command/gateway_pool_command.py](hummingbot/client/command/gateway_pool_command.py)
- [hummingbot/client/command/gateway_swap_command.py](hummingbot/client/command/gateway_swap_command.py)
- [hummingbot/client/command/lp_command_utils.py](hummingbot/client/command/lp_command_utils.py)
- [hummingbot/connector/gateway/gateway.py](hummingbot/connector/gateway/gateway.py)
- [hummingbot/connector/gateway/gateway_base.py](hummingbot/connector/gateway/gateway_base.py)
- [hummingbot/connector/gateway/gateway_in_flight_order.py](hummingbot/connector/gateway/gateway_in_flight_order.py)
- [hummingbot/core/rate_oracle/__init__.py](hummingbot/core/rate_oracle/__init__.py)
- [hummingbot/core/rate_oracle/utils.py](hummingbot/core/rate_oracle/utils.py)
- [hummingbot/data_feed/amm_gateway_data_feed.py](hummingbot/data_feed/amm_gateway_data_feed.py)
- [hummingbot/data_feed/market_data_provider.py](hummingbot/data_feed/market_data_provider.py)
- [test/hummingbot/client/command/test_gateway_lp_command.py](test/hummingbot/client/command/test_gateway_lp_command.py)
- [test/hummingbot/client/command/test_gateway_pool_command.py](test/hummingbot/client/command/test_gateway_pool_command.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_balances.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_balances.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_base.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_base.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_cancel_order.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_cancel_order.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_network.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_network.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_order_status.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_order_status.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_place_order.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_place_order.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_pricing.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_pricing.py)
- [test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_trading_rules.py](test/hummingbot/connector/exchange/xrpl/test_xrpl_exchange_trading_rules.py)
- [test/hummingbot/connector/gateway/test_command_utils_lp.py](test/hummingbot/connector/gateway/test_command_utils_lp.py)
- [test/hummingbot/connector/gateway/test_gateway_in_flight_order.py](test/hummingbot/connector/gateway/test_gateway_in_flight_order.py)
- [test/hummingbot/data_feed/test_amm_gateway_data_feed.py](test/hummingbot/data_feed/test_amm_gateway_data_feed.py)
- [test/hummingbot/data_feed/test_market_data_provider.py](test/hummingbot/data_feed/test_market_data_provider.py)
- [test/hummingbot/data_feed/test_wallet_tracker_data_feed.py](test/hummingbot/data_feed/test_wallet_tracker_data_feed.py)

</details>



Gateway connectors are `ConnectorBase` subclasses that route all operations through the Gateway service via `GatewayHttpClient`. Unlike CEX connectors that directly implement REST/WebSocket communication, Gateway connectors delegate blockchain interactions (wallet management, transaction signing, gas estimation) to the external Gateway service.

For information about `GatewayHttpClient` and service communication, see [Gateway HTTP Client](#5.1). For CLI commands, see [Gateway Commands](#5.3).

## Overview

Gateway connectors implement a three-tier inheritance hierarchy:

```
ConnectorBase → GatewayBase → Gateway
```

The system has evolved from separate `GatewaySwap` and `GatewayLp` classes into a unified `Gateway` connector that handles both swap operations and liquidity provision (AMM/CLMM).

**Connector Naming Convention**: `<protocol>/<type>`

| Connector | Protocol | Type |
|-----------|----------|------|
| `uniswap/amm` | Uniswap v2 | AMM (constant product) |
| `uniswap/clmm` | Uniswap v3 | CLMM (concentrated liquidity) |
| `jupiter/router` | Jupiter | Router (aggregator) |
| `raydium/clmm` | Raydium | CLMM |

**Key Implementation Details**:
- All requests routed through singleton `GatewayHttpClient.get_instance()` [[hummingbot/connector/gateway/gateway_base.py:466-471]]()
- Auto-detection of chain, network, and wallet via Gateway API calls during `start_network()` [[hummingbot/connector/gateway/gateway_base.py:218-249]]()
- Order tracking via `GatewayInFlightOrder` with `OrderState.PENDING_CREATE → OPEN → FILLED/FAILED` [[hummingbot/connector/gateway/gateway_in_flight_order.py:17-46]]()
- Token metadata cached in `_token_data` dict and `_amount_quantum_dict` for decimal precision [[hummingbot/connector/gateway/gateway_base.py:139-141]]()

Sources: [[hummingbot/connector/gateway/gateway_base.py:64-143]](), [[hummingbot/connector/gateway/gateway.py:94-113]](), [[hummingbot/connector/gateway/gateway_in_flight_order.py:17-46]]()

---

## Connector Architecture

### Class Hierarchy

**Diagram: Gateway Connector Inheritance and Key Methods**

```mermaid
graph TB
    ConnectorBase["ConnectorBase<br/>(hummingbot/connector/connector_base.py)"]
    GatewayBase["GatewayBase<br/>(gateway/gateway_base.py)"]
    GatewayUnified["Gateway<br/>(gateway/gateway.py)"]
    
    ConnectorBase --> GatewayBase
    GatewayBase --> GatewayUnified
    
    GatewayBase --> BaseMethods["Key Methods:<br/>• start_network()<br/>• load_token_data()<br/>• update_balances()<br/>• update_order_status()<br/>• start_tracking_order()<br/>• _get_gateway_instance()"]
    
    GatewayUnified --> UnifiedMethods["Unified Methods:<br/>• get_quote_price()<br/>• buy() / sell()<br/>• add_liquidity()<br/>• remove_liquidity()<br/>• get_pool_info()<br/>• collect_fees()"]
```

**Class Responsibilities**:

| Class | File | Primary Responsibilities |
|-------|------|-------------------------|
| `GatewayBase` | `connector/gateway/gateway_base.py` | Wallet/balance management, transaction monitoring, token metadata caching, order tracking via `ClientOrderTracker` [[hummingbot/connector/gateway/gateway_base.py:64-143]]() |
| `Gateway` | `connector/gateway/gateway.py` | Unified entry point for all DEX operations. Handles both swaps (buy/sell) and liquidity provision (AMM/CLMM). [[hummingbot/connector/gateway/gateway.py:94-113]]() |

Sources: [[hummingbot/connector/gateway/gateway_base.py:64-143]](), [[hummingbot/connector/gateway/gateway.py:94-113]]()

### GatewayBase Core Functionality

`GatewayBase` provides the foundation for all Gateway connectors, implementing common blockchain interaction patterns.

#### Initialization and Configuration

**Diagram: `start_network()` Auto-detection Flow**

```mermaid
sequenceDiagram
    participant Strat as Strategy
    participant Base as GatewayBase
    participant Client as GatewayHttpClient
    participant Gateway as Gateway Service
    
    Strat->>Base: __init__(connector_name="uniswap/amm")
    Note over Base: chain=None, network=None, address=None
    
    Strat->>Base: start_network()
    
    alt chain/network not provided
        Base->>Client: get_connector_chain_network("uniswap/amm")
        Client->>Gateway: GET /config/connectors
        Gateway-->>Client: {chain: "ethereum", network: "mainnet"}
        Client-->>Base: ("ethereum", "mainnet", None)
        Note over Base: self._chain = "ethereum"<br/>self._network = "mainnet"
    end
    
    alt address not provided
        Base->>Client: get_default_wallet("ethereum")
        Client->>Gateway: GET /config (ethereum namespace)
        Gateway-->>Client: {defaultWallet: "0x123..."}
        Client-->>Base: ("0x123...", None)
        Note over Base: self._wallet_address = "0x123..."
    end
    
    Base->>Base: load_token_data()
    Base->>Client: get_tokens("ethereum", "mainnet")
    Client->>Gateway: GET /chains/ethereum/tokens?network=mainnet
    Gateway-->>Client: {tokens: [{symbol, address, decimals}]}
    Client-->>Base: Token list
    
    loop For each token
        Base->>Base: _amount_quantum_dict[symbol] = 10^-decimals
        Base->>Base: _token_data[symbol] = full_token_info
    end
    
    Base->>Base: _status_polling_task = _status_polling_loop()
```

**Initialization Parameters** [[hummingbot/connector/gateway/gateway_base.py:95-112]]():

| Parameter | Type | Required | Auto-detected If Missing |
|-----------|------|----------|--------------------------|
| `connector_name` | str | Yes | No - Format: `protocol/type` |
| `chain` | Optional[str] | No | Yes via `get_connector_chain_network()` |
| `network` | Optional[str] | No | Yes via `get_connector_chain_network()` |
| `address` | Optional[str] | No | Yes via `get_default_wallet(chain)` |
| `trading_pairs` | List[str] | No | No - Empty list if not provided |
| `trading_required` | bool | No | Defaults to `True` |

Sources: [[hummingbot/connector/gateway/gateway_base.py:95-143]](), [[hummingbot/connector/gateway/gateway_base.py:218-249]]()

#### Token Data Management

**Diagram: Token Metadata Caching in `load_token_data()`**

```mermaid
graph TB
    LoadTokens["load_token_data()"]
    GetTokens["gateway_client.get_tokens(chain, network)"]
    Response["Response: {tokens: [...]}"]
    
    LoadTokens --> GetTokens
    GetTokens --> Response
    
    Response --> Loop["for t in tokens"]
    Loop --> ExtractSymbol["symbol = t['symbol']"]
    Loop --> CalcQuantum["quantum = Decimal(10 ** -t['decimals'])"]
    Loop --> StoreQuantum["self._amount_quantum_dict[symbol] = quantum"]
    Loop --> StoreData["self._token_data[symbol] = t"]
    
    StoreQuantum --> QuantumDict["_amount_quantum_dict<br/>Dict[str, Decimal]<br/>Example:<br/>{'USDC': Decimal('0.000001')<br/> 'SOL': Decimal('0.000000001')}"]
    
    StoreData --> TokenDict["_token_data<br/>Dict[str, Dict]<br/>Example:<br/>{'USDC': {<br/>  'symbol': 'USDC',<br/>  'address': 'EPjF...',<br/>  'decimals': 6,<br/>  'name': 'USD Coin'<br/>}}"]
```

**Token Lookup Methods** [[hummingbot/connector/gateway/gateway_base.py:291-306]]():

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `get_order_size_quantum()` | `trading_pair: str, order_size: Decimal` | `Decimal` | Returns max quantum from base/quote tokens |
| `get_token_info()` | `token_symbol: str` | `Optional[Dict[str, Any]]` | Retrieves cached token data by symbol |
| `get_token_by_address()` | `token_address: str` | `Optional[Dict[str, Any]]` | Searches `_token_data` for matching address |

Sources: [[hummingbot/connector/gateway/gateway_base.py:277-284]](), [[hummingbot/connector/gateway/gateway_base.py:291-306]]()

#### Balance and Status Management

The connector maintains account balances and network status through periodic polling:

**Polling Configuration** [[hummingbot/connector/gateway/gateway_base.py:69-70]]():

| Constant | Value | Purpose |
|----------|-------|---------|
| `POLL_INTERVAL` | 1.0 sec | Status check frequency |
| `BALANCE_POLL_INTERVAL` | 60.0 sec | Balance update frequency |

Sources: [[hummingbot/connector/gateway/gateway_base.py:69-70]](), [[hummingbot/connector/gateway/gateway_base.py:421-452]]()

---

## Unified Gateway Connector

The `Gateway` class in `hummingbot/connector/gateway/gateway.py` provides a unified interface for both Swap and LP operations.

### Swap Operations

#### Price Quoting
The `get_quote_price` method retrieves volume-weighted average prices for swaps, utilizing an async TTL cache to reduce Gateway API load [[hummingbot/connector/gateway/gateway.py:176-184]]().

**Diagram: `get_quote_price()` Flow**

```mermaid
sequenceDiagram
    participant Strategy
    participant Gwy as Gateway (Connector)
    participant Cache as @async_ttl_cache
    participant Client as GatewayHttpClient
    
    Strategy->>Gwy: get_quote_price("SOL-USDC", is_buy=True, amount=1.0)
    Gwy->>Cache: Check cache (ttl=5s)
    
    alt Cache miss
        Cache->>Client: quote_swap(network, connector, base, quote, amount, side)
        Client-->>Gwy: {price: "150.25"}
        Gwy->>Cache: Store result
    end
    Gwy-->>Strategy: Decimal("150.25")
```

Sources: [[hummingbot/connector/gateway/gateway.py:176-224]]()

#### Trade Execution
The `buy` and `sell` methods trigger `_create_order`, which handles the transaction submission to Gateway [[hummingbot/connector/gateway/gateway.py:269-327]]().

Sources: [[hummingbot/connector/gateway/gateway.py:226-327]]()

### Liquidity Provision (LP) Operations

Gateway supports both AMM (Automated Market Maker) and CLMM (Concentrated Liquidity Market Maker) protocols.

**Position Identification Models** [[hummingbot/connector/gateway/gateway.py:41-92]]():
- `AMMPoolInfo` / `AMMPositionInfo`: For constant-product pools (e.g., Uniswap v2).
- `CLMMPoolInfo` / `CLMMPositionInfo`: For concentrated liquidity (e.g., Orca, Meteora).

#### LP Management Methods

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `add_liquidity()` | Add tokens to a pool | Calls `amm_add_liquidity` or `clmm_open_position` [[hummingbot/connector/gateway/gateway.py:382-501]]() |
| `remove_liquidity()` | Withdraw from a pool | Calls `amm_remove_liquidity` or `clmm_close_position` [[hummingbot/connector/gateway/gateway.py:573-653]]() |
| `collect_fees()` | Collect rewards (CLMM) | Calls `clmm_collect_fees` [[hummingbot/connector/gateway/gateway.py:734-785]]() |
| `get_user_positions()` | List active positions | Queries `clmm_get_positions` or `amm_position_info` [[hummingbot/connector/gateway/gateway.py:655-732]]() |

Sources: [[hummingbot/connector/gateway/gateway.py:382-785]]()

---

## Transaction Lifecycle and Error Handling

### Status Monitoring
Gateway connectors implement `update_order_status` which polls the Gateway `get_transaction_status` endpoint for all `tracked_orders` [[hummingbot/connector/gateway/gateway_base.py:528-603]]().

### Error Handling Logic
The connector distinguishes between retryable and non-retryable errors using specific codes [[hummingbot/connector/gateway/gateway_base.py:43-52]]():

| Category | Codes | Action |
|----------|-------|--------|
| **Retryable** | `TRANSACTION_TIMEOUT` | Increment retry counter [[hummingbot/connector/gateway/gateway_base.py:52]]() |
| **Non-Retryable** | `SIMULATION_FAILED`, `INSUFFICIENT_BALANCE`, `SLIPPAGE_EXCEEDED` | Fail immediately [[hummingbot/connector/gateway/gateway_base.py:43-49]]() |

**Diagram: Error Processing Flow**

```mermaid
graph TD
    Response["Gateway API Response"]
    CheckErr{"Error in Response?"}
    Extract["extract_error_code()"]
    RetryCheck{"Is Retryable?"}
    
    Response --> CheckErr
    CheckErr -->|Yes| Extract
    Extract --> RetryCheck
    RetryCheck -->|Yes| Retry["Action: RETRY"]
    RetryCheck -->|No| Fail["Action: FAIL_IMMEDIATE"]
```

Sources: [[hummingbot/connector/gateway/gateway_base.py:35-61]](), [[hummingbot/connector/gateway/gateway_base.py:528-603]]()

---

## Market Data Provider Integration

The `MarketDataProvider` utilizes Gateway connectors to fetch prices for Strategy V2. It handles parallelization of price requests across multiple networks.

**Price Update Logic**:
- Gateway connectors are identified by chain names (e.g., `solana-mainnet-beta`) [[hummingbot/data_feed/market_data_provider.py:114-117]]().
- The provider uses `gateway_client.get_price` to fetch quotes for specified trading pairs [[hummingbot/data_feed/market_data_provider.py:130-136]]().
- Prices are cached in the `RateOracle` for consumption by strategies [[hummingbot/data_feed/market_data_provider.py:155]]().

Sources: [[hummingbot/data_feed/market_data_provider.py:108-155]](), [[hummingbot/connector/gateway/gateway.py:114-134]]()

---

# Page: Gateway Commands

# Gateway Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/client/command/__init__.py](hummingbot/client/command/__init__.py)
- [hummingbot/client/command/balance_command.py](hummingbot/client/command/balance_command.py)
- [hummingbot/client/command/command_utils.py](hummingbot/client/command/command_utils.py)
- [hummingbot/client/command/config_command.py](hummingbot/client/command/config_command.py)
- [hummingbot/client/command/connect_command.py](hummingbot/client/command/connect_command.py)
- [hummingbot/client/command/create_command.py](hummingbot/client/command/create_command.py)
- [hummingbot/client/command/exit_command.py](hummingbot/client/command/exit_command.py)
- [hummingbot/client/command/gateway_api_manager.py](hummingbot/client/command/gateway_api_manager.py)
- [hummingbot/client/command/gateway_approve_command.py](hummingbot/client/command/gateway_approve_command.py)
- [hummingbot/client/command/gateway_command.py](hummingbot/client/command/gateway_command.py)
- [hummingbot/client/command/gateway_lp_command.py](hummingbot/client/command/gateway_lp_command.py)
- [hummingbot/client/command/gateway_pool_command.py](hummingbot/client/command/gateway_pool_command.py)
- [hummingbot/client/command/gateway_swap_command.py](hummingbot/client/command/gateway_swap_command.py)
- [hummingbot/client/command/import_command.py](hummingbot/client/command/import_command.py)
- [hummingbot/client/command/lp_command_utils.py](hummingbot/client/command/lp_command_utils.py)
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
- [hummingbot/connector/gateway/gateway.py](hummingbot/connector/gateway/gateway.py)
- [hummingbot/connector/gateway/gateway_base.py](hummingbot/connector/gateway/gateway_base.py)
- [hummingbot/core/gateway/__init__.py](hummingbot/core/gateway/__init__.py)
- [hummingbot/core/gateway/gateway_http_client.py](hummingbot/core/gateway/gateway_http_client.py)
- [hummingbot/core/rate_oracle/__init__.py](hummingbot/core/rate_oracle/__init__.py)
- [hummingbot/core/rate_oracle/utils.py](hummingbot/core/rate_oracle/utils.py)
- [hummingbot/core/utils/async_call_scheduler.py](hummingbot/core/utils/async_call_scheduler.py)
- [hummingbot/core/utils/gateway_config_utils.py](hummingbot/core/utils/gateway_config_utils.py)
- [hummingbot/core/utils/trading_pair_fetcher.py](hummingbot/core/utils/trading_pair_fetcher.py)
- [hummingbot/data_feed/amm_gateway_data_feed.py](hummingbot/data_feed/amm_gateway_data_feed.py)
- [hummingbot/data_feed/market_data_provider.py](hummingbot/data_feed/market_data_provider.py)
- [hummingbot/user/user_balances.py](hummingbot/user/user_balances.py)
- [test/hummingbot/client/command/test_gateway_lp_command.py](test/hummingbot/client/command/test_gateway_lp_command.py)
- [test/hummingbot/client/command/test_gateway_pool_command.py](test/hummingbot/client/command/test_gateway_pool_command.py)
- [test/hummingbot/client/config/test_security.py](test/hummingbot/client/config/test_security.py)
- [test/hummingbot/connector/gateway/test_command_utils_lp.py](test/hummingbot/connector/gateway/test_command_utils_lp.py)
- [test/hummingbot/data_feed/test_amm_gateway_data_feed.py](test/hummingbot/data_feed/test_amm_gateway_data_feed.py)
- [test/hummingbot/data_feed/test_market_data_provider.py](test/hummingbot/data_feed/test_market_data_provider.py)
- [test/hummingbot/data_feed/test_wallet_tracker_data_feed.py](test/hummingbot/data_feed/test_wallet_tracker_data_feed.py)

</details>



This page documents the Gateway CLI commands available in Hummingbot for managing DEX (decentralized exchange) connectivity through the Gateway middleware. These commands enable users to configure wallets, check balances, approve tokens, manage liquidity, and execute swaps on blockchain networks.

For information about the Gateway HTTP client that these commands use internally, see [Gateway HTTP Client](5.1).

---

## Overview

Gateway commands provide a command-line interface for interacting with the Gateway middleware service. The Gateway service acts as a bridge between Hummingbot and blockchain networks, enabling DEX trading and liquidity management operations.

All Gateway commands are accessed through the `gateway` command prefix and include:
- Wallet management (`connect`)
- Balance checking (`balance`)
- Token approval for smart contracts (`approve`, `allowance`)
- Configuration management (`config`)
- Liquidity operations (`pool`, `lp`)
- Token swaps (`swap`)
- Network connectivity testing (`ping`)

**Sources:** [hummingbot/client/command/gateway_command.py:46-68]()

---

## Command Architecture

### Class Hierarchy

The Gateway command system is organized into a main `GatewayCommand` class that delegates specialized operations to dedicated command classes. `GatewayCommand` itself inherits from `GatewayChainApiManager` to share common API management logic.

```mermaid
graph TB
    subgraph "Command Entry Point"
        Parser["ThrowingArgumentParser<br/>(parser.py:11)"]
        HBApp["HummingbotApplication<br/>(hummingbot_application.py:39)"]
    end
    
    subgraph "Main Gateway Command Class"
        GatewayCommand["GatewayCommand<br/>(gateway_command.py:36)"]
    end
    
    subgraph "Delegated Command Classes"
        ApproveCmd["GatewayApproveCommand<br/>(gateway_approve_command.py)"]
        TokenCmd["GatewayTokenCommand<br/>(gateway_token_command.py)"]
        PoolCmd["GatewayPoolCommand<br/>(gateway_pool_command.py)"]
        ConfigCmd["GatewayConfigCommand<br/>(gateway_config_command.py)"]
        LPCmd["GatewayLPCommand<br/>(gateway_lp_command.py)"]
        SwapCmd["GatewaySwapCommand<br/>(gateway_swap_command.py)"]
    end
    
    subgraph "Gateway HTTP Client"
        GatewayHTTP["GatewayHttpClient<br/>(gateway_http_client.py:63)"]
    end
    
    subgraph "Helper Utilities"
        CommandUtils["GatewayCommandUtils<br/>(command_utils.py)"]
        ApiManager["GatewayChainApiManager<br/>(gateway_api_manager.py:24)"]
    end
    
    Parser --> HBApp
    HBApp -.inherits.-> GatewayCommand
    GatewayCommand --> ApproveCmd
    GatewayCommand --> TokenCmd
    GatewayCommand --> PoolCmd
    GatewayCommand --> ConfigCmd
    GatewayCommand --> LPCmd
    GatewayCommand --> SwapCmd
    
    GatewayCommand --> GatewayHTTP
    ApproveCmd --> GatewayHTTP
    TokenCmd --> GatewayHTTP
    PoolCmd --> GatewayHTTP
    ConfigCmd --> GatewayHTTP
    LPCmd --> GatewayHTTP
    SwapCmd --> GatewayHTTP
    
    GatewayCommand --> CommandUtils
    GatewayCommand -.inherits.-> ApiManager
```

**Sources:** [hummingbot/client/command/gateway_command.py:36-44](), [hummingbot/client/hummingbot_application.py:39](), [hummingbot/client/command/gateway_api_manager.py:24]()

### Gateway Online Decorator

All Gateway commands use the `ensure_gateway_online` decorator to verify that the Gateway service is accessible before executing. It checks the `gateway_status` from the `gateway_monitor` within `TradingCore`.

```mermaid
sequenceDiagram
    participant User
    participant Command as "Gateway Command Method"
    participant Decorator as "ensure_gateway_online<br/>(gateway_command.py:27)"
    participant Monitor as "gateway_monitor<br/>(gateway_monitor.py)"
    
    User->>Command: Execute gateway command
    Command->>Decorator: Check gateway status
    Decorator->>Monitor: Check gateway_status
    
    alt Gateway OFFLINE
        Monitor-->>Decorator: GatewayStatus.OFFLINE
        Decorator->>User: Log error: "Gateway is offline"
        Decorator-->>Command: Return early
    else Gateway ONLINE
        Monitor-->>Decorator: GatewayStatus.ONLINE
        Decorator->>Command: Execute command function
        Command->>User: Display results
    end
```

**Sources:** [hummingbot/client/command/gateway_command.py:27-33](), [hummingbot/core/gateway/gateway_http_client.py:33-35]()

---

## Core Commands

### Gateway Help Command

The `gateway` command without arguments displays help text listing all available subcommands.

**Implementation:** [hummingbot/client/command/gateway_command.py:46-68]()

---

### Wallet Management Commands

#### gateway connect

Adds wallets (regular or hardware) to a blockchain chain. This command is interactive and walks users through the wallet addition process using `begin_placeholder_mode`.

**Usage:**
```
gateway connect <chain>
```

**Interactive Flow:**
```mermaid
sequenceDiagram
    participant User
    participant Command as "gateway_connect<br/>(gateway_command.py:93)"
    participant Gateway as "GatewayHttpClient"
    participant PlaceholderMode as "begin_placeholder_mode<br/>(gateway_api_manager.py:11)"
    
    User->>Command: gateway connect ethereum
    Command->>Gateway: get_default_network_for_chain("ethereum")
    Gateway-->>Command: "mainnet"
    
    Command->>Gateway: get_wallets(show_hardware=True)
    Gateway-->>Command: List of existing wallets
    Command->>User: Display existing wallets
    
    Command->>PlaceholderMode: Enter placeholder mode
    PlaceholderMode->>User: Prompt: Select wallet type
    User->>PlaceholderMode: Choose: (1) Regular or (2) Hardware
    
    alt Regular Wallet
        PlaceholderMode->>User: Prompt: Enter private key (password masked)
        User->>PlaceholderMode: Provide private key
        PlaceholderMode->>Gateway: add_wallet(chain, private_key, set_default=True)
    else Hardware Wallet
        PlaceholderMode->>User: Prompt: Enter wallet address
        User->>PlaceholderMode: Provide address
        PlaceholderMode->>Gateway: add_hardware_wallet(chain, address, set_default=True)
    end
    
    Gateway-->>Command: Response with wallet address
    Command->>User: Display success message
```

**Sources:** [hummingbot/client/command/gateway_command.py:93-104](), [hummingbot/client/command/gateway_api_manager.py:11-21]()

---

### Balance and Allowance Commands

#### gateway balance

Checks token balances for gateway-connected wallets. It uses the `GatewayHttpClient` to fetch balances from the middleware and formats them using `PerformanceMetrics.smart_round`.

**Usage:**
```
gateway balance [chain] [tokens]
```

**Sources:** [hummingbot/client/command/gateway_command.py:74-75]()

#### gateway allowance

Checks token allowances for Ethereum-based connectors. This shows how much of each token a smart contract (spender) is allowed to spend on behalf of your wallet.

**Usage:**
```
gateway allowance [connector]
```

**Sources:** [hummingbot/client/command/gateway_command.py:78-83]()

#### gateway approve

Approves tokens for spending by a connector's smart contract. This is required before trading on DEXs.

**Usage:**
```
gateway approve <connector> <token>
```

This command is delegated to `GatewayApproveCommand`.

**Sources:** [hummingbot/client/command/gateway_command.py:86-89]()

---

### Network and Configuration Commands

#### gateway ping

Tests Gateway service connectivity and blockchain network status. It first checks basic connectivity via `ping_gateway()` and then verifies network status via `get_network_status()`.

**Usage:**
```
gateway ping [chain]
```

**Sources:** [hummingbot/client/command/gateway_command.py:109-110](), [hummingbot/client/command/gateway_command.py:134-194]()

#### gateway config

Shows or updates Gateway configuration settings. Delegated to `GatewayConfigCommand`.

**Usage:**
```
gateway config [namespace] [action] [path] [value]
```

**Sources:** [hummingbot/client/command/gateway_command.py:129-132]()

#### gateway list

Lists all available Gateway connectors with their supported chains and trading types.

**Usage:**
```
gateway list
```

**Sources:** [hummingbot/client/command/gateway_command.py:125-126]()

---

### Trading and Liquidity Commands

#### gateway pool

Views or updates pool information for AMM connectors. Delegated to `GatewayPoolCommand`.

**Usage:**
```
gateway pool <symbol_or_address> [action]
```

**Sources:** [hummingbot/client/command/gateway_command.py:119-122]()

#### gateway lp

Manages liquidity positions (add/remove liquidity, view positions) on AMM protocols. Delegated to `GatewayLPCommand`.

**Usage:**
```
gateway lp <connector> <action>
```

**Sources:** [hummingbot/client/command/gateway_command.py:59]()

#### gateway swap

Executes token swaps through Gateway connectors. Delegated to `GatewaySwapCommand`.

**Usage:**
```
gateway swap <connector> [pair] [side] [amount]
```

**Sources:** [hummingbot/client/command/gateway_command.py:63]()

#### gateway token

Views or updates token information in Gateway's token list. Delegated to `GatewayTokenCommand`.

**Usage:**
```
gateway token <symbol_or_address> [action]
```

**Sources:** [hummingbot/client/command/gateway_command.py:113-116]()

---

### SSL Certificate Management

#### gateway generate-certs

Generates SSL certificates for secure HTTPS communication between Hummingbot and Gateway. It uses `create_self_sign_certs` and then reloads certificates in `GatewayHttpClient`.

**Usage:**
```
gateway generate-certs
```

**Certificate Generation Flow:**
```mermaid
sequenceDiagram
    participant User
    participant Command as "generate_certs<br/>(gateway_command.py:105)"
    participant Security as "Security.secrets_manager<br/>(security.py)"
    participant CertUtil as "create_self_sign_certs<br/>(ssl_cert.py)"
    participant Gateway as "GatewayHttpClient<br/>(gateway_http_client.py:143)"
    
    User->>Command: gateway generate-certs
    Command->>Security: Get password
    Command->>CertUtil: create_self_sign_certs(passphrase)
    CertUtil-->>Command: .pem files created
    Command->>Gateway: reload_certs(gateway_config)
    Gateway->>Gateway: Re-init ClientSession
```

**Sources:** [hummingbot/client/command/gateway_command.py:105-106](), [hummingbot/core/gateway/gateway_http_client.py:143-149]()

---

## Integration and Parsing

### Parser Registration

Gateway commands are registered in `load_parser` using subparsers to handle the hierarchical command structure.

**Sources:** [hummingbot/client/ui/parser.py:103-159]()

### Auto-completion

The `HummingbotCompleter` provides context-aware suggestions for Gateway commands, chains, and connectors.

| Completer Property | Purpose |
|--------------------|---------|
| `_gateway_completer` | Top-level gateway subcommands |
| `_gateway_balance_completer` | Supported blockchain chains |
| `_gateway_config_completer` | Configuration namespaces |
| `_gateway_lp_action_completer` | Valid LP operations |

**Sources:** [hummingbot/client/ui/completer.py:57-72]()

### Compatibility with TradingCore

Gateway commands interact with `TradingCore` via the `gateway_monitor` to ensure the bot's internal state is synchronized with the Gateway middleware status.

**Sources:** [hummingbot/client/command/gateway_command.py:29-30](), [hummingbot/client/hummingbot_application.py:69]()

---

# Page: User Interface

# User Interface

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
- [hummingbot/client/command/start_command.py](hummingbot/client/command/start_command.py)
- [hummingbot/client/command/status_command.py](hummingbot/client/command/status_command.py)
- [hummingbot/client/command/stop_command.py](hummingbot/client/command/stop_command.py)
- [hummingbot/client/config/config_helpers.py](hummingbot/client/config/config_helpers.py)
- [hummingbot/client/config/global_config_map.py](hummingbot/client/config/global_config_map.py)
- [hummingbot/client/config/security.py](hummingbot/client/config/security.py)
- [hummingbot/client/hummingbot_application.py](hummingbot/client/hummingbot_application.py)
- [hummingbot/client/settings.py](hummingbot/client/settings.py)
- [hummingbot/client/ui/completer.py](hummingbot/client/ui/completer.py)
- [hummingbot/client/ui/custom_widgets.py](hummingbot/client/ui/custom_widgets.py)
- [hummingbot/client/ui/hummingbot_cli.py](hummingbot/client/ui/hummingbot_cli.py)
- [hummingbot/client/ui/keybindings.py](hummingbot/client/ui/keybindings.py)
- [hummingbot/client/ui/layout.py](hummingbot/client/ui/layout.py)
- [hummingbot/client/ui/parser.py](hummingbot/client/ui/parser.py)
- [hummingbot/client/ui/style.py](hummingbot/client/ui/style.py)
- [hummingbot/core/gateway/__init__.py](hummingbot/core/gateway/__init__.py)
- [hummingbot/core/gateway/gateway_http_client.py](hummingbot/core/gateway/gateway_http_client.py)
- [hummingbot/core/utils/async_call_scheduler.py](hummingbot/core/utils/async_call_scheduler.py)
- [hummingbot/core/utils/gateway_config_utils.py](hummingbot/core/utils/gateway_config_utils.py)
- [hummingbot/core/utils/trading_pair_fetcher.py](hummingbot/core/utils/trading_pair_fetcher.py)
- [hummingbot/user/user_balances.py](hummingbot/user/user_balances.py)
- [test/hummingbot/client/config/test_security.py](test/hummingbot/client/config/test_security.py)
- [test/hummingbot/client/ui/test_style.py](test/hummingbot/client/ui/test_style.py)

</details>



**Purpose**: This document describes Hummingbot's user interface system, including the terminal-based command-line interface (CLI), layout components, command parsing, input handling, and application launch modes.

**Scope**: Covers the `HummingbotCLI` class, UI layout management, command system, and both interactive and headless modes. For information about specific commands and their implementations, see the [Commands Reference](#6.3) page. For application startup and initialization, see [Application Launch and Lifecycle](#6.2).

---

## Architecture Overview

The user interface system is organized into several layers that work together to provide an interactive command-line experience:

```mermaid
graph TB
    subgraph "User Interface Layer"
        Entry["hummingbot_quickstart.py<br/>Entry Point"]
        CLI["HummingbotCLI<br/>Main UI Application"]
        App["HummingbotApplication<br/>Application Core"]
    end
    
    subgraph "UI Components"
        Layout["Layout System<br/>layout.py"]
        Parser["ThrowingArgumentParser<br/>Command Parser"]
        Completer["HummingbotCompleter<br/>Auto-completion"]
        Style["Style System<br/>Colors and Formatting"]
    end
    
    subgraph "Display Panes"
        Output["Output Pane<br/>Main Display"]
        Input["Input Field<br/>Command Entry"]
        Logs["Log Pane<br/>System Logs"]
        Timer["Timer/Status<br/>Runtime Info"]
        Tabs["Tab System<br/>Additional Views"]
    end
    
    subgraph "Command System"
        Commands["Command Classes<br/>StartCommand, StopCommand, etc."]
        Gateway["Gateway Commands<br/>gateway_command.py"]
        Config["Config Commands<br/>config_command.py"]
    end
    
    subgraph "Input Processing"
        Keybindings["Key Bindings<br/>Keyboard Shortcuts"]
        Validation["Input Validation<br/>config_validators.py"]
    end
    
    Entry -->|creates| App
    App -->|initializes| CLI
    CLI -->|uses| Layout
    CLI -->|uses| Parser
    CLI -->|uses| Completer
    CLI -->|uses| Style
    
    Layout -->|creates| Output
    Layout -->|creates| Input
    Layout -->|creates| Logs
    Layout -->|creates| Timer
    Layout -->|creates| Tabs
    
    Parser -->|routes to| Commands
    Commands -->|includes| Gateway
    Commands -->|includes| Config
    
    Input -->|processes via| Keybindings
    Input -->|validates via| Validation
    
    App -->|handles commands| Commands
```

**Sources**: [hummingbot/client/hummingbot_application.py:39-105](), [hummingbot/client/ui/hummingbot_cli.py:52-140](), [hummingbot/client/ui/layout.py:1-100]()

---

## HummingbotCLI - Main Interface Class

The `HummingbotCLI` class is the central UI component that manages the terminal interface using `prompt_toolkit`. It provides a multi-pane layout with interactive command input.

### Core Components

```mermaid
graph LR
    subgraph "HummingbotCLI Class"
        Init["__init__<br/>Initialization"]
        Layout["Layout Components"]
        App["prompt_toolkit.Application"]
        EventLoop["asyncio Event Loop"]
    end
    
    subgraph "Key Properties"
        InputField["input_field<br/>TextArea"]
        OutputField["output_field<br/>TextArea"]
        LogField["log_field<br/>TextArea"]
        Timer["timer<br/>Status Display"]
        Tabs["command_tabs<br/>Tab System"]
    end
    
    subgraph "Core Methods"
        Run["run<br/>Start UI Loop"]
        Log["log<br/>Output Messages"]
        Clear["clear_input<br/>Reset Input"]
    end
    
    Init -->|creates| Layout
    Init -->|configures| App
    Layout -->|includes| InputField
    Layout -->|includes| OutputField
    Layout -->|includes| LogField
    Layout -->|includes| Timer
    Layout -->|includes| Tabs
    
    App -->|runs on| EventLoop
    Run -->|starts| App
```

### Initialization Flow

The CLI is initialized with configuration, input handler, key bindings, and completer:

| Component | Type | Purpose |
|-----------|------|---------|
| `client_config_map` | `ClientConfigAdapter` | Global configuration settings |
| `input_handler` | `Callable` | Processes user commands (usually `HummingbotApplication._handle_command`) |
| `bindings` | `KeyBindings` | Keyboard shortcuts |
| `completer` | `HummingbotCompleter` | Auto-completion support |
| `command_tabs` | `Dict[str, CommandTab]` | Tab system for additional views |

The `HummingbotCLI._init_ui_components` in the main application orchestrates this setup.

**Sources**: [hummingbot/client/ui/hummingbot_cli.py:52-140](), [hummingbot/client/hummingbot_application.py:95-105]()

---

## UI Layout System

The layout system organizes the terminal into distinct panes using `prompt_toolkit` containers. The layout is dynamically generated based on configuration and active tabs.

### Layout Structure

```mermaid
graph TB
    Root["Root Container<br/>FloatContainer"]
    
    subgraph "Main Layout - HSplit"
        Top["Top Section<br/>Output + Tabs"]
        Middle["Middle Section<br/>Timer + Process Monitor"]
        Bottom["Bottom Section<br/>Input Field"]
    end
    
    subgraph "Top Section - VSplit"
        OutputPane["Output Pane<br/>create_output_field"]
        LogPane["Log Pane<br/>create_log_field"]
    end
    
    Root -->|contains| Top
    Root -->|contains| Middle
    Root -->|contains| Bottom
    
    Top -->|left| OutputPane
    Top -->|right| LogPane
```

### Pane Details

| Pane | Purpose |
|------|---------|
| **Output Pane** | Main display area for command results, status reports, and help text. |
| **Input Field** | Command entry area with real-time auto-completion and syntax highlighting. |
| **Log Pane** | Real-time display of system logs and debug messages. |
| **Timer** | Displays bot runtime and current connection status. |
| **Process Monitor** | Displays CPU and memory usage of the Hummingbot process. |

**Sources**: [hummingbot/client/ui/layout.py:1-150](), [hummingbot/client/ui/hummingbot_cli.py:52-140]()

---

## Command System

The command system uses a specialized argument parser to route user input to specific command implementations. Commands are organized as mixin classes that are inherited by `HummingbotApplication`.

### Command Parser Architecture

```mermaid
graph TB
    subgraph "Parser Layer"
        Parser["ThrowingArgumentParser<br/>Custom ArgumentParser"]
        Subparsers["Subparsers<br/>Command-specific definitions"]
    end
    
    subgraph "Command Classes"
        Start["StartCommand<br/>start_command.py"]
        Stop["StopCommand<br/>stop_command.py"]
        Config["ConfigCommand<br/>config_command.py"]
        Gateway["GatewayCommand<br/>gateway_command.py"]
        Create["CreateCommand<br/>create_command.py"]
    end
    
    subgraph "HummingbotApplication"
        App["HummingbotApplication<br/>Inherits mixins"]
        Handler["_handle_command<br/>Entry point for strings"]
    end
    
    Parser -->|defines| Subparsers
    Subparsers -->|routes to| Start
    Subparsers -->|routes to| Stop
    
    Start -.->|inherited by| App
    App -->|calls| Handler
    Handler -->|executes| Start
```

### Command Loading

The `load_parser` function defines the grammar for all CLI commands. It uses `ThrowingArgumentParser` to ensure errors are handled within the CLI rather than exiting the process.

| Command | Key Arguments | File Reference |
|---------|---------------|----------------|
| `start` | `--v2` | [hummingbot/client/ui/parser.py:72-77]() |
| `config` | `key`, `value` | [hummingbot/client/ui/parser.py:67-70]() |
| `balance` | `limit`, `paper` | [hummingbot/client/ui/parser.py:61-65]() |
| `gateway` | `allowance`, `approve`, `balance`, `config`, `connect`, `list` | [hummingbot/client/ui/parser.py:103-159]() |
| `create` | `--v2-config`, `--controller-config` | [hummingbot/client/ui/parser.py:48-51]() |

For details, see [Command Line Interface](#6.1).

**Sources**: [hummingbot/client/ui/parser.py:11-159](), [hummingbot/client/hummingbot_application.py:164-209](), [hummingbot/client/command/__init__.py:1-10]()

---

## Input Handling and Completion

The `HummingbotCompleter` provides context-aware tab completion. It dynamically fetches available options based on the current command state.

### Completion Sources

| Completer Type | Data Source |
|----------------|-------------|
| **Exchange Names** | `AllConnectorSettings.get_exchange_names()` |
| **Strategy Configs** | `file_name_list` from `STRATEGIES_CONF_DIR_PATH` |
| **Trading Pairs** | `TradingPairFetcher` (fetched from exchanges) |
| **Gateway Chains** | `GATEWAY_CHAINS` constant |
| **V2 Controllers** | `os.walk` on `CONTROLLERS_PATH` |

**Sources**: [hummingbot/client/ui/completer.py:40-117](), [hummingbot/core/utils/trading_pair_fetcher.py:12-65]()

---

## Application Launch and Lifecycle

Hummingbot supports several launch paths, including a standard interactive mode and a headless mode for server deployments.

### Launch Modes

| Mode | Trigger | Behavior |
|------|---------|----------|
| **Interactive** | Default | Initializes `HummingbotCLI` and starts the `prompt_toolkit` event loop. |
| **Headless** | `--headless` flag | Skips UI initialization; output is directed to logs and MQTT. |
| **Quickstart** | `-f` or `-c` flags | Automatically starts a specific strategy upon launch. |

### Lifecycle Flow

1. **Initialization**: `HummingbotApplication` creates `TradingCore` and loads configuration.
2. **UI Setup**: If not headless, `_init_ui_components` creates the parser and CLI.
3. **Start Check**: `StartCommand.start_check` validates strategy configuration and gateway readiness.
4. **Execution**: The `Clock` starts ticking, and the strategy logic begins.
5. **Shutdown**: `StopCommand` halts the strategy, and `ExitCommand` cleans up resources.

For details, see [Application Launch and Lifecycle](#6.2).

**Sources**: [hummingbot/client/hummingbot_application.py:59-94](), [hummingbot/client/command/start_command.py:50-147]()

---

## Configuration Interface

The `ConfigCommand` provides the `config` CLI command to view and modify settings at runtime.

### Config Interaction

```mermaid
graph LR
    subgraph "CLI"
        Input["config [key] [value]"]
    end
    
    subgraph "Config Logic"
        CC["ConfigCommand"]
        Adapter["ClientConfigAdapter"]
        Map["ClientConfigMap"]
    end
    
    subgraph "Persistence"
        YML["conf_client.yml"]
    end
    
    Input --> CC
    CC --> Adapter
    Adapter --> Map
    CC -->|save_to_yml| YML
```

The interface uses `ClientConfigAdapter` to provide a consistent view of nested configuration models, including validation and printable (masked) values for sensitive data.

**Sources**: [hummingbot/client/command/config_command.py:99-151](), [hummingbot/client/config/config_helpers.py:58-130]()

---

# Page: Command Line Interface

# Command Line Interface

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
- [hummingbot/client/command/start_command.py](hummingbot/client/command/start_command.py)
- [hummingbot/client/command/status_command.py](hummingbot/client/command/status_command.py)
- [hummingbot/client/command/stop_command.py](hummingbot/client/command/stop_command.py)
- [hummingbot/client/config/config_helpers.py](hummingbot/client/config/config_helpers.py)
- [hummingbot/client/config/global_config_map.py](hummingbot/client/config/global_config_map.py)
- [hummingbot/client/config/security.py](hummingbot/client/config/security.py)
- [hummingbot/client/hummingbot_application.py](hummingbot/client/hummingbot_application.py)
- [hummingbot/client/settings.py](hummingbot/client/settings.py)
- [hummingbot/client/ui/completer.py](hummingbot/client/ui/completer.py)
- [hummingbot/client/ui/custom_widgets.py](hummingbot/client/ui/custom_widgets.py)
- [hummingbot/client/ui/hummingbot_cli.py](hummingbot/client/ui/hummingbot_cli.py)
- [hummingbot/client/ui/keybindings.py](hummingbot/client/ui/keybindings.py)
- [hummingbot/client/ui/layout.py](hummingbot/client/ui/layout.py)
- [hummingbot/client/ui/parser.py](hummingbot/client/ui/parser.py)
- [hummingbot/client/ui/style.py](hummingbot/client/ui/style.py)
- [hummingbot/core/gateway/__init__.py](hummingbot/core/gateway/__init__.py)
- [hummingbot/core/gateway/gateway_http_client.py](hummingbot/core/gateway/gateway_http_client.py)
- [hummingbot/core/utils/async_call_scheduler.py](hummingbot/core/utils/async_call_scheduler.py)
- [hummingbot/core/utils/gateway_config_utils.py](hummingbot/core/utils/gateway_config_utils.py)
- [hummingbot/core/utils/trading_pair_fetcher.py](hummingbot/core/utils/trading_pair_fetcher.py)
- [hummingbot/user/user_balances.py](hummingbot/user/user_balances.py)
- [test/hummingbot/client/config/test_security.py](test/hummingbot/client/config/test_security.py)
- [test/hummingbot/client/ui/test_style.py](test/hummingbot/client/ui/test_style.py)

</details>



This document covers Hummingbot's command line interface (CLI) system, including command parsing, execution flow, tab completion, and the various command categories available to users. The CLI serves as the primary interface for configuring strategies, managing connections, monitoring performance, and controlling the trading bot.

## CLI Architecture Overview

The Hummingbot CLI is built around the `HummingbotApplication` class, which orchestrates command parsing, execution, and user interaction. The system supports both interactive terminal mode and headless mode for remote operation.

**CLI Architecture**
```mermaid
graph TD
    subgraph "CLI Core"
        HBApp["HummingbotApplication"]
        CLI["HummingbotCLI"]
        Parser["ThrowingArgumentParser"]
        Completer["HummingbotCompleter"]
    end
    
    subgraph "Command Layer"
        BalanceCmd["BalanceCommand"]
        ConfigCmd["ConfigCommand"]
        GatewayCmd["GatewayCommand"]
        StartCmd["StartCommand"]
        StopCmd["StopCommand"]
        ConnectCmd["ConnectCommand"]
        CreateCmd["CreateCommand"]
        ImportCmd["ImportCommand"]
    end
    
    subgraph "UI Components"
        KeyBindings["load_key_bindings"]
        Interface["HummingbotCLI"]
        TabCompletion["HummingbotCompleter"]
    end
    
    subgraph "Execution Context"
        TradingCore["TradingCore"]
        EventLoop["asyncio.AbstractEventLoop"]
        ConfigMap["ClientConfigMap"]
    end
    
    HBApp --> CLI
    HBApp --> Parser
    HBApp --> TradingCore
    CLI --> Completer
    CLI --> KeyBindings
    Parser --> Command_Layer
    Command_Layer --> TradingCore
    Completer --> TabCompletion
```

Sources: [hummingbot/client/hummingbot_application.py:39-105](), [hummingbot/client/ui/parser.py:40-42](), [hummingbot/client/ui/completer.py:40-45]()

The `HummingbotApplication` initializes UI components only in non-headless mode [hummingbot/client/hummingbot_application.py:83-86](). It manages the `asyncio` event loop, core trading functionality via `TradingCore` [hummingbot/client/hummingbot_application.py:69](), and delegates command execution to specialized command classes via mixins [hummingbot/client/hummingbot_application.py:39-40]().

## Command Parser System

Hummingbot uses a custom `ThrowingArgumentParser` that extends Python's `argparse.ArgumentParser` to handle command parsing with custom error handling.

**Command Parser Structure**
```mermaid
graph TD
    subgraph "Parser Framework"
        TAP["ThrowingArgumentParser"]
        SubParsers["argparse._SubParsersAction"]
        Commands["Individual Command Parsers"]
    end
    
    subgraph "Core Commands"
        Connect["connect"]
        Create["create"]
        Import["import"]
        Config["config"]
        Start["start"]
        Stop["stop"]
        Balance["balance"]
        Status["status"]
        History["history"]
    end
    
    subgraph "Gateway Commands"
        GWBalance["gateway balance"]
        GWConnect["gateway connect"]
        GWConfig["gateway config"]
        GWList["gateway list"]
        GWApprove["gateway approve"]
    end
    
    TAP --> SubParsers
    SubParsers --> Commands
    Commands --> Core_Commands
    Commands --> Gateway_Commands
```

Sources: [hummingbot/client/ui/parser.py:11-38](), [hummingbot/client/ui/parser.py:40-140]()

The `ThrowingArgumentParser` is designed to raise `ArgumentParserError` instead of exiting the process when a parsing error occurs [hummingbot/client/ui/parser.py:12-13](). It also provides helper methods like `subcommands_from` to assist with autocompletion logic [hummingbot/client/ui/parser.py:31-37]().

## Command Execution Flow

Command execution flows from user input through parsing to method invocation on the application instance.

**Command Execution Flow**
```mermaid
graph TD
    UserInput["raw_command"]
    HandleCommand["HummingbotApplication._handle_command"]
    ParseArgs["ThrowingArgumentParser.parse_args"]
    ExecuteFunc["args.func(**kwargs)"]
    
    subgraph "Execution Context"
        MainThreadCheck["threading.current_thread()"]
        SafeFuture["safe_ensure_future"]
        CommandMethod["Mixin Method (e.g., StartCommand.start)"]
    end
    
    UserInput --> HandleCommand
    HandleCommand --> ParseArgs
    ParseArgs --> ExecuteFunc
    ExecuteFunc --> MainThreadCheck
    MainThreadCheck --> SafeFuture
    SafeFuture --> CommandMethod
```

Sources: [hummingbot/client/hummingbot_application.py:164-209](), [hummingbot/client/command/start_command.py:50-57]()

The `_handle_command` method processes raw command strings, handles help requests [hummingbot/client/hummingbot_application.py:182-184](), and uses the parser to dispatch the command to the associated mixin method [hummingbot/client/hummingbot_application.py:194-200](). Many commands (like `start` or `balance`) perform a thread check and use `safe_ensure_future` to run asynchronous logic on the application's event loop [hummingbot/client/command/start_command.py:54-57]().

## Command Categories

Hummingbot commands are implemented as mixin classes inherited by `HummingbotApplication`.

| Category | Key Class | Purpose |
| :--- | :--- | :--- |
| **Core** | `StartCommand` | Validates strategy requirements (like `RateOracle` rates) and starts the strategy via `TradingCore` [hummingbot/client/command/start_command.py:71-129](). |
| **Config** | `ConfigCommand` | Displays and updates `ClientConfigMap` and strategy configurations using `ClientConfigAdapter` [hummingbot/client/command/config_command.py:99-150](). |
| **Gateway** | `GatewayCommand` | Interfaces with the `GatewayHttpClient` for DEX operations, ensuring gateway is online [hummingbot/client/command/gateway_command.py:27-33](). |
| **Account** | `BalanceCommand` | Fetches balances from `UserBalances` and displays them in formatted tables [hummingbot/client/command/balance_command.py:75-150](). |
| **Setup** | `CreateCommand` | Interactive prompts for creating V1 and V2 strategy configuration files [hummingbot/client/command/create_command.py:50-137](). |

Sources: [hummingbot/client/hummingbot_application.py:39](), [hummingbot/client/command/gateway_command.py:19](), [hummingbot/client/config/config_helpers.py:58]()

## Tab Completion System

The `HummingbotCompleter` provides context-aware tab completion by inspecting the current input state and available system data.

**Completer Logic**
```mermaid
graph TD
    subgraph "Completion Engine"
        HBCompleter["HummingbotCompleter"]
        Parser["ThrowingArgumentParser"]
        T_Fetcher["TradingPairFetcher"]
    end
    
    subgraph "Contextual Completion"
        CmdComp["_command_completer"]
        ExchComp["_spot_exchange_completer"]
        PairComp["TradingPairFetcher.trading_pairs"]
        ConfigComp["_scripts_config_completer"]
    end
    
    HBCompleter --> Parser
    HBCompleter --> T_Fetcher
    HBCompleter --> CmdComp
    HBCompleter --> ExchComp
    HBCompleter --> PairComp
    HBCompleter --> ConfigComp
```

Sources: [hummingbot/client/ui/completer.py:40-82](), [hummingbot/core/utils/trading_pair_fetcher.py:12-33]()

The completer uses `WordCompleter` instances for static commands and dynamically populates others. It uses `TradingPairFetcher` to provide autocompletion for trading pairs based on connected exchanges [hummingbot/core/utils/trading_pair_fetcher.py:31](). It also scans the filesystem for available strategy scripts in `scripts/` and configuration files in `conf/scripts/` [hummingbot/client/ui/completer.py:83-117]().

## UI Layout and Panels

The UI is built using `prompt_toolkit` and managed by `HummingbotCLI`. It consists of several panels defined in the layout:

*   **Input Pane:** Where the user types commands; handles input via `input_handler` [hummingbot/client/hummingbot_application.py:101]().
*   **Output Pane:** Displays command results and bot notifications via `app.log()` [hummingbot/client/hummingbot_application.py:160]().
*   **Logs Pane:** Displays real-time application logs.
*   **Top Pane:** Displays global status information and active strategy details.

The UI components are initialized in `_init_ui_components` during application startup if not in headless mode [hummingbot/client/hummingbot_application.py:95-105]().

## Gateway Command Integration

Gateway commands are specialized for decentralized exchange interactions. They often use the `@ensure_gateway_online` decorator to verify the Gateway service status before execution [hummingbot/client/command/gateway_command.py:27-33]().

**Gateway Command Dispatch**
```mermaid
graph TD
    User["User Input: gateway balance"]
    HBApp["HummingbotApplication"]
    GWCmd["GatewayCommand.gateway_balance"]
    SafeF["safe_ensure_future"]
    GW_API["GatewayCommand._get_balances"]
    GW_Client["GatewayHttpClient"]
    
    User --> HBApp
    HBApp --> GWCmd
    GWCmd --> SafeF
    SafeF --> GW_API
    GW_API --> GW_Client
```

Sources: [hummingbot/client/command/gateway_command.py:74-75](), [hummingbot/core/gateway/gateway_http_client.py:63]()

Commands like `gateway_approve`, `gateway_token`, and `gateway_pool` delegate their logic to specific command classes (e.g., `GatewayApproveCommand`) to maintain modularity [hummingbot/client/command/gateway_command.py:87-133](). These commands interact with the `GatewayHttpClient` singleton to perform network requests to the Gateway service [hummingbot/core/gateway/gateway_http_client.py:79]().

---

# Page: Application Launch and Lifecycle

# Application Launch and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [bin/hummingbot.py](bin/hummingbot.py)
- [bin/hummingbot_quickstart.py](bin/hummingbot_quickstart.py)
- [clean](clean)
- [hummingbot/VERSION](hummingbot/VERSION)
- [hummingbot/__init__.py](hummingbot/__init__.py)
- [hummingbot/client/platform.py](hummingbot/client/platform.py)
- [hummingbot/connector/connector_metrics_collector.py](hummingbot/connector/connector_metrics_collector.py)
- [hummingbot/logger/log_server_client.py](hummingbot/logger/log_server_client.py)
- [hummingbot/templates/hummingbot_logs_TEMPLATE.yml](hummingbot/templates/hummingbot_logs_TEMPLATE.yml)
- [install](install)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [setup/environment.yml](setup/environment.yml)
- [setup/environment_dydx.yml](setup/environment_dydx.yml)
- [setup/pip_packages.txt](setup/pip_packages.txt)
- [start](start)
- [test/hummingbot/connector/test_connector_metrics_collector.py](test/hummingbot/connector/test_connector_metrics_collector.py)
- [uninstall](uninstall)

</details>



## Purpose and Scope

This page documents how the Hummingbot application launches, initializes, and enters its main execution loop. It covers the entry points, authentication flow, configuration loading, application initialization, and the differences between UI and headless modes.

For information about the application's internal architecture after launch, see **Application Framework (2.1)**. For details on strategy execution within the running application, see **Strategy Framework (2.4)**.

---

## Entry Points

Hummingbot provides two main entry scripts:

| Entry Script | Purpose | Use Case |
|-------------|---------|----------|
| `bin/hummingbot.py` | Standard interactive mode | Manual trading, development, testing |
| `bin/hummingbot_quickstart.py` | Quickstart mode with auto-load | Automated deployment, Docker containers |

Both scripts support **headless mode** (`--headless` flag) which runs without a CLI interface and requires MQTT for remote control.

### Command-Line Arguments

The quickstart script accepts:

| Argument | Description | Environment Variable |
|----------|-------------|---------------------|
| `--config-file-name`, `-f` | Strategy config file to load | `CONFIG_FILE_NAME` |
| `--v2` | V2 strategy config file name | `V2_CONF` |
| `--config-password`, `-p` | Password for encrypted configs | `CONFIG_PASSWORD` |
| `--headless` | Run without UI (requires MQTT) | `HEADLESS_MODE` |
| `--auto-set-permissions` | Fix file permissions (Docker) | - |

**Sources:** [bin/hummingbot_quickstart.py:40-63]()

---

## Launch Sequence Overview

### Launch Flow Diagram
```mermaid
sequenceDiagram
    participant User
    participant EntryScript as Entry Script<br/>(hummingbot_quickstart.py)
    participant Auth as Login/Security System
    participant Config as Configuration System
    participant HBApp as HummingbotApplication
    participant TradingCore
    participant UI as HummingbotCLI
    
    User->>EntryScript: Execute with args
    EntryScript->>EntryScript: Parse arguments
    
    alt Password not provided
        EntryScript->>Auth: login_prompt()
        Auth->>User: Prompt for password
        User->>Auth: Enter password
    end
    
    EntryScript->>Auth: Security.login(secrets_manager)
    Auth->>Auth: Verify password
    Auth->>Config: Decrypt config files
    
    EntryScript->>Config: load_client_config_map_from_file()
    Config-->>EntryScript: ClientConfigMap
    
    EntryScript->>EntryScript: init_logging()
    EntryScript->>Config: create_yml_files_legacy()
    EntryScript->>Config: read_system_configs_from_yml()
    
    alt Headless Mode
        EntryScript->>Config: Enable MQTT autostart
    end
    
    EntryScript->>HBApp: HummingbotApplication.main_application()
    HBApp->>TradingCore: Initialize TradingCore
    
    alt Not Headless
        HBApp->>UI: Initialize HummingbotCLI
        HBApp->>HBApp: Initialize parser, completer
    end
    
    alt Strategy file provided
        EntryScript->>EntryScript: load_and_start_strategy()
        EntryScript->>TradingCore: start_strategy()
    end
    
    EntryScript->>HBApp: run_application()
```

**Sources:** [bin/hummingbot_quickstart.py:86-122](), [bin/hummingbot_quickstart.py:143-181](), [bin/hummingbot.py:55-79]()

---

## Authentication and Security

### Login Flow

The application requires password authentication to decrypt sensitive configuration data (API keys, private keys).

```mermaid
graph TB
    Start[Application Start] --> CheckPassword{Password<br/>provided?}
    
    CheckPassword -->|No| LoginPrompt[login_prompt]
    CheckPassword -->|Yes| CreateManager[Create ETHKeyFileSecretManger]
    
    LoginPrompt --> UIPrompt[Display password dialog]
    UIPrompt --> CreateManager
    
    CreateManager --> SecurityLogin[Security.login]
    SecurityLogin --> ValidatePassword{Validate<br/>password}
    
    ValidatePassword -->|Invalid| Error[Log error, exit]
    ValidatePassword -->|Valid| InitManager[Initialize secrets_manager]
    
    InitManager --> Decrypt[Security.wait_til_decryption_done]
    Decrypt --> DecryptConfigs[Decrypt connector configs]
    
    DecryptConfigs --> Ready[Ready for app initialization]
```

**Password Storage:** The password is not stored. It is used to initialize the `BaseSecretsManager` (typically `ETHKeyFileSecretManger`) to decrypt API keys stored in connector config files.

**Sources:** [bin/hummingbot_quickstart.py:93-97](), [bin/hummingbot.py:84-99](), [bin/hummingbot.py:11-12](), [bin/hummingbot_quickstart.py:18-19]()

---

## Application Initialization

### HummingbotApplication Creation

The `HummingbotApplication` class is initialized as a singleton via the `main_application()` class method.

```mermaid
graph TB
    MainApp[HummingbotApplication.main_application] --> CheckInstance{Instance<br/>exists?}
    
    CheckInstance -->|Yes| ReturnInstance[Return existing instance]
    CheckInstance -->|No| CreateInstance[Create new instance]
    
    CreateInstance --> Init[HummingbotApplication.__init__]
    
    Init --> LoadConfig[load_client_config_map_from_file]
    Init --> SetHeadless[Set headless_mode flag]
    Init --> CreateTradingCore[Create TradingCore instance]
    
    Init --> CheckMode{headless_mode?}
    
    CheckMode -->|No| InitUI[_init_ui_components]
    InitUI --> CreateCLI[Create HummingbotCLI]
    InitUI --> CreateParser[load_parser]
    InitUI --> LoadCompleter[load_completer]
    InitUI --> InitTradingPairFetcher[TradingPairFetcher.get_instance]
    
    CheckMode -->|Yes| SkipUI[Skip UI initialization]
    
    CreateCLI --> CheckMQTT{MQTT<br/>autostart?}
    SkipUI --> CheckMQTT
    
    CheckMQTT -->|Yes| StartMQTT[mqtt_start]
```

**Key Components Initialized:**

| Component | Purpose | Location |
|-----------|---------|----------|
| `TradingCore` | Connector management, strategy execution, clock | [bin/hummingbot_quickstart.py:129]() |
| `AllConnectorSettings` | Initializes paper trade and exchange metadata | [bin/hummingbot.py:61](), [bin/hummingbot_quickstart.py:107]() |
| `UIStartListener` | Event listener for UI-triggered strategy starts | [bin/hummingbot.py:29-54]() |

**Sources:** [bin/hummingbot.py:55-79](), [bin/hummingbot_quickstart.py:109-122]()

---

## Strategy Loading and Initialization

### Quickstart Mode Strategy Loading

The `load_and_start_strategy` function in the quickstart script handles both V1 (YAML) and V2 (Script Config) strategies.

```mermaid
graph TB
    LoadStart[load_and_start_strategy] --> CheckType{Strategy Type?}
    
    CheckType -->|V2 Config| V2Start[V2 Strategy]
    CheckType -->|V1 Config| V1Start[V1 Strategy]
    
    V2Start --> PeekV2[Read script_file_name from YAML]
    PeekV2 --> StartV2[trading_core.start_strategy]
    
    V1Start --> LoadV1[load_strategy_config_map_from_file]
    LoadV1 --> StartV1[trading_core.start_strategy]
```

**V1 vs V2 Strategy Loading:**

| Strategy Type | Config File | Initialization Method |
|---------------|-------------|-----------------------|
| **V1 (Legacy)** | `conf/strategies/*.yml` | Uses `load_strategy_config_map_from_file` and `trading_core.start_strategy`. |
| **V2 (Scripts)** | `conf/scripts/*.yml` | Peeks at YAML for `script_file_name`, then starts via `trading_core.start_strategy`. |

**Sources:** [bin/hummingbot_quickstart.py:143-181]()

---

## UI Mode vs Headless Mode

### UIStartListener and UI Mode
In UI mode, a `UIStartListener` is attached to the `HummingbotUIEvent.Start` event. When the user types `start`, this listener triggers the actual application start logic.

```mermaid
graph TB
    UIStart[UI Mode] --> AttachListener[UIStartListener]
    AttachListener --> WaitInput[Wait for 'start' command]
    WaitInput --> TriggerEvent[HummingbotUIEvent.Start]
    TriggerEvent --> ui_start_handler[UIStartListener.ui_start_handler]
    ui_start_handler --> HBStart[HummingbotApplication.start]
```

**Sources:** [bin/hummingbot.py:29-54](), [bin/hummingbot.py:67-68]()

### Headless Mode and MQTT
Headless mode disables the CLI and forces MQTT autostart. The application is initialized with the `headless_mode` flag set to `True`.

```mermaid
graph TB
    Headless[Headless Mode] --> SetHeadlessFlag[headless_mode = True]
    SetHeadlessFlag --> EnableMQTT[mqtt_autostart = True]
    EnableMQTT --> HBMain[HummingbotApplication.main_application]
```

**Sources:** [bin/hummingbot_quickstart.py:104-105](), [bin/hummingbot_quickstart.py:110]()

---

## Gateway Readiness Check

Strategies using Gateway connectors (DEXs) must wait for the Gateway service to report a `READY` status before the strategy can tick.

1. **Detection**: The system checks if any active connector settings return `uses_gateway_generic_connector()`. [bin/hummingbot_quickstart.py:131]()
2. **Waiting**: The application waits for `hb.trading_core.gateway_monitor.ready_event.wait()`. [bin/hummingbot_quickstart.py:135]()
3. **Timeout**: If Gateway does not become ready within `GATEWAY_READY_TIMEOUT` (300s), the start is aborted. [bin/hummingbot_quickstart.py:135-140](), [bin/hummingbot_quickstart.py:17]()

**Sources:** [bin/hummingbot_quickstart.py:125-141]()

---

## Build and Installation

The application lifecycle begins with the build and environment setup process, managed via `setup.py` and the `install` script.

| Stage | Action | Code Entity |
|-------|--------|-------------|
| **Environment** | Create Conda env | `setup/environment.yml` |
| **Compilation** | Cythonize extensions | `setup.py:140-144` |
| **Installation** | Pip install deps | `setup/pip_packages.txt` |

**Sources:** [setup.py:151-171](), [install:48-52](), [setup/environment.yml:1-65]()

---

# Page: Commands Reference

# Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/client/command/export_command.py](hummingbot/client/command/export_command.py)
- [hummingbot/client/command/history_command.py](hummingbot/client/command/history_command.py)
- [hummingbot/client/command/order_book_command.py](hummingbot/client/command/order_book_command.py)
- [hummingbot/client/command/silly_commands.py](hummingbot/client/command/silly_commands.py)
- [hummingbot/client/command/silly_resources/money-fly_1.txt](hummingbot/client/command/silly_resources/money-fly_1.txt)
- [hummingbot/client/command/silly_resources/money-fly_2.txt](hummingbot/client/command/silly_resources/money-fly_2.txt)
- [hummingbot/client/command/silly_resources/rein_1.txt](hummingbot/client/command/silly_resources/rein_1.txt)
- [hummingbot/client/command/silly_resources/rein_2.txt](hummingbot/client/command/silly_resources/rein_2.txt)
- [hummingbot/client/command/silly_resources/rein_3.txt](hummingbot/client/command/silly_resources/rein_3.txt)
- [hummingbot/client/command/ticker_command.py](hummingbot/client/command/ticker_command.py)
- [hummingbot/client/performance.py](hummingbot/client/performance.py)
- [hummingbot/client/ui/interface_utils.py](hummingbot/client/ui/interface_utils.py)
- [hummingbot/core/network_iterator.pyx](hummingbot/core/network_iterator.pyx)
- [hummingbot/core/time_iterator.pyx](hummingbot/core/time_iterator.pyx)
- [hummingbot/core/utils/async_utils.py](hummingbot/core/utils/async_utils.py)
- [hummingbot/core/utils/kill_switch.py](hummingbot/core/utils/kill_switch.py)
- [test/hummingbot/client/command/test_balance_command.py](test/hummingbot/client/command/test_balance_command.py)
- [test/hummingbot/client/command/test_config_command.py](test/hummingbot/client/command/test_config_command.py)
- [test/hummingbot/client/command/test_connect_command.py](test/hummingbot/client/command/test_connect_command.py)
- [test/hummingbot/client/command/test_create_command.py](test/hummingbot/client/command/test_create_command.py)
- [test/hummingbot/client/command/test_history_command.py](test/hummingbot/client/command/test_history_command.py)
- [test/hummingbot/client/command/test_import_command.py](test/hummingbot/client/command/test_import_command.py)
- [test/hummingbot/client/command/test_order_book_command.py](test/hummingbot/client/command/test_order_book_command.py)
- [test/hummingbot/client/command/test_rate_command.py](test/hummingbot/client/command/test_rate_command.py)
- [test/hummingbot/client/command/test_status_command.py](test/hummingbot/client/command/test_status_command.py)
- [test/hummingbot/client/command/test_ticker_command.py](test/hummingbot/client/command/test_ticker_command.py)
- [test/hummingbot/client/config/test_config_data_types.py](test/hummingbot/client/config/test_config_data_types.py)
- [test/hummingbot/client/config/test_config_helpers.py](test/hummingbot/client/config/test_config_helpers.py)
- [test/hummingbot/client/test_performance.py](test/hummingbot/client/test_performance.py)
- [test/hummingbot/client/ui/test_interface_utils.py](test/hummingbot/client/ui/test_interface_utils.py)
- [test/hummingbot/client/ui/test_layout.py](test/hummingbot/client/ui/test_layout.py)
- [test/hummingbot/core/test_network_iterator.py](test/hummingbot/core/test_network_iterator.py)

</details>



This page is the reference for all CLI commands available in the Hummingbot interactive terminal. It covers command signatures, parameters, and the implementing code for each command. It does not describe the mechanics of the command-line UI itself (for that, see [6.1]()) or the Gateway-specific workflow in depth (see [5.3]()).

---

## Command Dispatch Architecture

Every line entered at the `>>>` prompt is routed through `HummingbotApplication._handle_command()` in [hummingbot/client/hummingbot_application.py:164-209](). The method hands the raw string to `ThrowingArgumentParser` (from [hummingbot/client/ui/parser.py:11-38]()), which raises `ArgumentParserError` instead of calling `sys.exit()`. The resolved `args.func` is then called with keyword arguments extracted from the parsed namespace.

`HummingbotApplication` is declared as a composite class that inherits from various command mix-ins:

```python
class HummingbotApplication(*commands):
```

where `commands` is the `__all__` list from [hummingbot/client/command/__init__.py](). This architecture makes every command class a direct base class—each command method is inherited directly onto the application object [hummingbot/client/hummingbot_application.py:39-39]().

**Diagram: Command Dispatch Flow**

```mermaid
flowchart LR
    A["User types at >>>"] --> B["HummingbotApplication._handle_command()"]
    B --> C{"placeholder_mode?"}
    C -- "yes" --> D["Ignore — waiting for interactive prompt"]
    C -- "no" --> E["ThrowingArgumentParser.parse_args()"]
    E --> F{"has args.func?"}
    F -- "yes" --> G["args.func(**kwargs)"]
    F -- "no" --> H["app.handle_tab_command()"]
    G --> I["Command handler method\n(StartCommand, StopCommand, etc.)"]
```

**Diagram: Command Class Mix-in Hierarchy**

```mermaid
classDiagram
    direction TB
    class BalanceCommand["BalanceCommand\nbalance_command.py"]
    class ConfigCommand["ConfigCommand\nconfig_command.py"]
    class ConnectCommand["ConnectCommand\nconnect_command.py"]
    class CreateCommand["CreateCommand\ncreate_command.py"]
    class ImportCommand["ImportCommand\nimport_command.py"]
    class StartCommand["StartCommand\nstart_command.py"]
    class StopCommand["StopCommand\nstop_command.py"]
    class StatusCommand["StatusCommand\nstatus_command.py"]
    class HistoryCommand["HistoryCommand\nhistory_command.py"]
    class GatewayCommand["GatewayCommand\ngateway_command.py"]
    class MQTTCommand["MQTTCommand\nmqtt_command.py"]
    class ExitCommand["ExitCommand\nexit_command.py"]
    class ExportCommand["ExportCommand\nexport_command.py"]
    class HummingbotApplication["HummingbotApplication\nhummingbot_application.py"]

    BalanceCommand <|-- HummingbotApplication
    ConfigCommand <|-- HummingbotApplication
    ConnectCommand <|-- HummingbotApplication
    CreateCommand <|-- HummingbotApplication
    ImportCommand <|-- HummingbotApplication
    StartCommand <|-- HummingbotApplication
    StopCommand <|-- HummingbotApplication
    StatusCommand <|-- HummingbotApplication
    HistoryCommand <|-- HummingbotApplication
    GatewayCommand <|-- HummingbotApplication
    MQTTCommand <|-- HummingbotApplication
    ExitCommand <|-- HummingbotApplication
    ExportCommand <|-- HummingbotApplication
```

Sources: [hummingbot/client/hummingbot_application.py:39-44](), [hummingbot/client/command/__init__.py](), [hummingbot/client/ui/parser.py:40-168]()

---

## Complete Command Reference Table

| Command | Parameters | Implementing Class | Handler Method |
|---|---|---|---|
| `start` | `--v2 <config>` | `StartCommand` | `start()` |
| `stop` | — | `StopCommand` | `stop()` |
| `status` | `--live` | `StatusCommand` | `status()` |
| `exit` | `-f` / `--force` | `ExitCommand` | `exit()` |
| `config` | `[key] [value]` | `ConfigCommand` | `config()` |
| `connect` | `[exchange]` | `ConnectCommand` | `connect()` |
| `create` | `[--v2-config] [--controller-config]` | `CreateCommand` | `create()` |
| `import` | `[file_name]` | `ImportCommand` | `import_command()` |
| `balance` | `[limit\|paper] [args...]` | `BalanceCommand` | `balance()` |
| `history` | `-d/--days` `-v/--verbose` `-p/--precision` | `HistoryCommand` | `history()` |
| `lphistory` | `-d/--days` `-v/--verbose` `-p/--precision` | `LPHistoryCommand` | `lphistory()` |
| `ticker` | `--live` `--exchange` `--market` | `TickerCommand` | `ticker()` |
| `rate` | `-p/--pair` `-t/--token` | `RateCommand` | `rate()` |
| `export` | `[keys\|trades]` | `ExportCommand` | `export()` |
| `help` | `[command]` | `HelpCommand` | `help()` |
| `gateway` | *(subcommands — see below)* | `GatewayCommand` | `gateway()` |
| `mqtt` | `[start\|stop\|restart]` | `MQTTCommand` | `mqtt_start/stop/restart()` |

Sources: [hummingbot/client/ui/parser.py:40-208]()

---

## Core Bot Lifecycle Commands

### `start`

Starts the active strategy. If no strategy config is loaded yet, the command validates required configuration before proceeding.

```bash
start [--v2 <config_file>]
```

| Parameter | Type | Description |
|---|---|---|
| `--v2` | `str` | Name of a V2 strategy YAML config file from `conf/scripts/`. |

**Behavior:**
- Without `--v2`: reads `trading_core.strategy_name` and `strategy_file_name`. Calls `status_check_all()` then `trading_core.start_strategy()` [hummingbot/client/command/start_command.py:102-129]().
- With `--v2 <file>`: reads `script_file_name` from the config YAML via `_peek_config`, sets `strategy_name`, and calls `trading_core.start_strategy()` [hummingbot/client/command/start_command.py:92-101]().
- If the strategy uses a Gateway connector, the command waits up to `GATEWAY_READY_TIMEOUT` (300 seconds) for Gateway to come online [hummingbot/client/command/start_command.py:80-90]().
- On macOS, disables App Nap via the `appnope` library [hummingbot/client/command/start_command.py:111-114]().
- If `paper_trade` is among the required exchanges, prints a paper trading notice [hummingbot/client/command/start_command.py:143-144]().
- If MQTT is enabled, patches loggers and calls `_mqtt.start_market_events_fw()` [hummingbot/client/command/start_command.py:150-153]().

Implementing class: `StartCommand` in [hummingbot/client/command/start_command.py:50-153]()

---

### `stop`

Stops the running strategy and cancels outstanding orders.

```bash
stop
```

**Behavior:**
1. Calls `trading_core.stop_strategy()`.
2. Cancels outstanding orders.
3. Removes connectors and stops the clock.
4. Clears all strategy references (`strategy`, `strategy_name`, `strategy_file_name`).

Implementing class: `StopCommand` in [hummingbot/client/command/stop_command.py]()

---

### `exit`

Exits the Hummingbot process.

```bash
exit [-f | --force]
```

| Parameter | Type | Description |
|---|---|---|
| `-f`, `--force` | flag | Exit immediately without canceling outstanding orders. |

Implementing class: `ExitCommand` in [hummingbot/client/command/exit_command.py]()

---

### `status`

Displays the current strategy's status output.

```bash
status [--live]
```

| Parameter | Type | Description |
|---|---|---|
| `--live` | flag | Continuously refresh the status display until Ctrl-C. |

Implementing class: `StatusCommand` in [hummingbot/client/command/status_command.py]()

---

## Configuration Commands

### `config`

Displays or updates bot configuration.

```bash
config [key [value]]
```

| Parameter | Type | Description |
|---|---|---|
| `key` | `str` (optional) | A dot-path config key (e.g. `bid_spread`, `kill_switch_mode.kill_switch_rate`). |
| `value` | `str` (optional) | New value for the key. |

**Behavior:**
- No arguments: calls `list_configs()`, which prints `Global Configurations` and `Strategy Configurations` [hummingbot/client/command/config_command.py:103-105]().
- For `PureMarketMakingStrategy` and `PerpetualMarketMakingStrategy`, a subset of keys listed in `no_restart_pmm_keys` can be updated on the running strategy without a restart [hummingbot/client/command/config_command.py:33-48]().

Implementing class: `ConfigCommand` in [hummingbot/client/command/config_command.py:98-111]()

---

### `connect`

Manages CEX connector API keys.

```bash
connect [exchange]
```

**Behavior:**
- Credentials are encrypted and stored via the `Security` module.
- Gateway connectors are excluded from this command; use `gateway connect` for those.

Implementing class: `ConnectCommand` in [hummingbot/client/command/connect_command.py]()

---

### `create`

Creates a new strategy configuration file interactively.

```bash
create [--v2-config <script_name>] [--controller-config <controller_name>]
```

| Parameter | Type | Description |
|---|---|---|
| `--v2-config` | `str` (optional) | Name of a V2 script from `conf/scripts/`. |
| `--controller-config` | `str` (optional) | Name of a controller from `controllers/`. |

**Behavior:**
- Uses `ClientConfigAdapter` to wrap the configuration model for interactive prompting [hummingbot/client/command/create_command.py:94-96]().
- Saves the resulting configuration to the appropriate directory (`conf/scripts/` or `conf/controllers/`) [hummingbot/client/command/create_command.py:125-126]().

Implementing class: `CreateCommand` in [hummingbot/client/command/create_command.py:50-67]()

---

### `import`

Loads an existing strategy configuration file.

```bash
import [file_name]
```

**Behavior:**
- Validates the strategy configuration and ensures all required API keys are present via `status_check_all()` [test/hummingbot/client/command/test_import_command.py:87-93]().
- Sets `strategy_file_name` and `strategy_name` on the application instance upon successful load [test/hummingbot/client/command/test_import_command.py:98-100]().

Implementing class: `ImportCommand` in [hummingbot/client/command/import_command.py]()

---

## Portfolio & History Commands

### `balance`

Displays asset balances or manages balance limits and paper trade balances.

```bash
balance [limit|paper] [args...]
```

**Behavior:**
- `balance limit`: Manages spending limits for assets [hummingbot/client/ui/parser.py:62-63]().
- `balance paper`: Manages simulated balances for paper trading.
- Includes `Total ({global_token_symbol})` valuation using `RateOracle`.

Implementing class: `BalanceCommand` in [hummingbot/client/command/balance_command.py]()

---

### `history`

Shows historical trade performance for the currently loaded strategy.

```bash
history [-d DAYS] [-v] [-p PRECISION]
```

| Parameter | Type | Default | Description |
|---|---|---|---|
| `-d`, `--days` | `float` | `0` | Days in the past to include. `0` means since session start. |
| `-v`, `--verbose` | flag | `False` | List individual trade fills. |
| `-p`, `--precision` | `int` | `None` | Precision for rounding numerical values. |

**Behavior:**
- Queries `TradeFill` records from the session database using `_get_trades_from_session` [hummingbot/client/command/history_command.py:42-46]().
- Calls `PerformanceMetrics.create()` to compute volumes, average prices, and return % [hummingbot/client/command/history_command.py:85-88]().
- Formats the output using `format_df_for_printout` for tabular display [hummingbot/client/ui/interface_utils.py:98-121]().

Implementing class: `HistoryCommand` in [hummingbot/client/command/history_command.py:28-52]()

---

## Gateway Commands

All `gateway` subcommands are implemented in `GatewayCommand` and require the Gateway service to be online. The `@ensure_gateway_online` decorator is used to verify connectivity [hummingbot/client/command/gateway_command.py:27-33]().

**Diagram: Gateway Command Subcommand Tree**

```mermaid
flowchart TD
    gateway["gateway"] --> allowance["allowance [connector]"]
    gateway --> approve["approve [connector] [token]"]
    gateway --> balance["balance [chain] [tokens]"]
    gateway --> config["config [namespace] [action] [args]"]
    gateway --> connect["connect <chain>"]
    gateway --> gencerts["generate-certs"]
    gateway --> list["list"]
    gateway --> lp["lp [connector] [action]"]
    gateway --> ping["ping [chain]"]
    gateway --> pool["pool [connector] [pair] [action]"]
    gateway --> swap["swap [connector] [pair] [side] [amount]"]
    gateway --> token["token [symbol_or_address] [action]"]
```

| Subcommand | Handler Method | Description |
|---|---|---|
| `allowance` | `gateway_allowance` | Check ERC-20 token allowances [hummingbot/client/command/gateway_command.py:79](). |
| `approve` | `gateway_approve` | Approve tokens for spending [hummingbot/client/command/gateway_command.py:87](). |
| `balance` | `gateway_balance` | Check on-chain token balances [hummingbot/client/command/gateway_command.py:75](). |
| `config` | `gateway_config` | Show/update Gateway configuration [hummingbot/client/command/gateway_command.py:130](). |
| `connect` | `gateway_connect` | Add wallets for a specific chain [hummingbot/client/command/gateway_command.py:93](). |
| `generate-certs` | `generate_certs` | Generate SSL certificates for Gateway communication [hummingbot/client/command/gateway_command.py:106](). |
| `list` | `gateway_list` | List available Gateway connectors [hummingbot/client/command/gateway_command.py:126](). |
| `ping` | `gateway_ping` | Test node and network status [hummingbot/client/command/gateway_command.py:110](). |

Implementing class: `GatewayCommand` in [hummingbot/client/command/gateway_command.py:36-133]()

---

## MQTT Commands

The `mqtt` command group manages the remote control bridge.

```bash
mqtt [start|stop|restart]
```

| Subcommand | Handler | Description |
|---|---|---|
| `start` | `mqtt_start` | Connect to the MQTT broker. |
| `stop` | `mqtt_stop` | Disconnect from the MQTT broker. |
| `restart` | `mqtt_restart` | Restart the MQTT connection. |

MQTT can be configured to start automatically if `mqtt_autostart` is enabled in the client config [hummingbot/client/hummingbot_application.py:92-93]().

Sources: [hummingbot/client/ui/parser.py:185-208](), [hummingbot/client/hummingbot_application.py:77-93]()

---

## Silly Commands

Hummingbot includes several easter-egg commands for fun, which trigger ASCII animations or messages in the terminal output pane.

| Command | Handler | Description |
|---|---|---|
| `hummingbot` | `silly_hummingbot` | Shows an ASCII hummingbot with a flower [hummingbot/client/command/silly_commands.py:61-79](). |
| `jack` / `nullably` | `silly_jack` | Message from the lead developer [hummingbot/client/command/silly_commands.py:38-59](). |
| `roger` | `silly_roger` | ASCII animation for Roger [hummingbot/client/command/silly_commands.py:81-106](). |
| `fly` | `silly_victor` | ASCII "money-fly" animation [hummingbot/client/command/silly_commands.py:108-120](). |
| `rein` | `silly_rein` | ASCII animation for Rein [hummingbot/client/command/silly_commands.py:122-137](). |
| `dennis` | `silly_dennis` | ASCII animation for Dennis [hummingbot/client/command/silly_commands.py:143-158](). |

Implementing class: `SillyCommands` in [hummingbot/client/command/silly_commands.py:12-36]()

---

# Page: Data Feeds and Market Data

# Data Feeds and Market Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/client/command/command_utils.py](hummingbot/client/command/command_utils.py)
- [hummingbot/client/command/gateway_approve_command.py](hummingbot/client/command/gateway_approve_command.py)
- [hummingbot/client/command/gateway_lp_command.py](hummingbot/client/command/gateway_lp_command.py)
- [hummingbot/client/command/gateway_pool_command.py](hummingbot/client/command/gateway_pool_command.py)
- [hummingbot/client/command/gateway_swap_command.py](hummingbot/client/command/gateway_swap_command.py)
- [hummingbot/client/command/lp_command_utils.py](hummingbot/client/command/lp_command_utils.py)
- [hummingbot/client/config/client_config_map.py](hummingbot/client/config/client_config_map.py)
- [hummingbot/client/config/conf_migration.py](hummingbot/client/config/conf_migration.py)
- [hummingbot/client/ui/__init__.py](hummingbot/client/ui/__init__.py)
- [hummingbot/connector/gateway/gateway.py](hummingbot/connector/gateway/gateway.py)
- [hummingbot/connector/gateway/gateway_base.py](hummingbot/connector/gateway/gateway_base.py)
- [hummingbot/core/rate_oracle/__init__.py](hummingbot/core/rate_oracle/__init__.py)
- [hummingbot/core/rate_oracle/rate_oracle.py](hummingbot/core/rate_oracle/rate_oracle.py)
- [hummingbot/core/rate_oracle/utils.py](hummingbot/core/rate_oracle/utils.py)
- [hummingbot/core/utils/__init__.py](hummingbot/core/utils/__init__.py)
- [hummingbot/data_feed/amm_gateway_data_feed.py](hummingbot/data_feed/amm_gateway_data_feed.py)
- [hummingbot/data_feed/candles_feed/ascend_ex_spot_candles/ascend_ex_spot_candles.py](hummingbot/data_feed/candles_feed/ascend_ex_spot_candles/ascend_ex_spot_candles.py)
- [hummingbot/data_feed/candles_feed/binance_perpetual_candles/binance_perpetual_candles.py](hummingbot/data_feed/candles_feed/binance_perpetual_candles/binance_perpetual_candles.py)
- [hummingbot/data_feed/candles_feed/binance_spot_candles/binance_spot_candles.py](hummingbot/data_feed/candles_feed/binance_spot_candles/binance_spot_candles.py)
- [hummingbot/data_feed/candles_feed/candles_base.py](hummingbot/data_feed/candles_feed/candles_base.py)
- [hummingbot/data_feed/candles_feed/gate_io_perpetual_candles/gate_io_perpetual_candles.py](hummingbot/data_feed/candles_feed/gate_io_perpetual_candles/gate_io_perpetual_candles.py)
- [hummingbot/data_feed/candles_feed/gate_io_spot_candles/gate_io_spot_candles.py](hummingbot/data_feed/candles_feed/gate_io_spot_candles/gate_io_spot_candles.py)
- [hummingbot/data_feed/candles_feed/kraken_spot_candles/kraken_spot_candles.py](hummingbot/data_feed/candles_feed/kraken_spot_candles/kraken_spot_candles.py)
- [hummingbot/data_feed/candles_feed/kucoin_spot_candles/kucoin_spot_candles.py](hummingbot/data_feed/candles_feed/kucoin_spot_candles/kucoin_spot_candles.py)
- [hummingbot/data_feed/candles_feed/okx_perpetual_candles/okx_perpetual_candles.py](hummingbot/data_feed/candles_feed/okx_perpetual_candles/okx_perpetual_candles.py)
- [hummingbot/data_feed/candles_feed/okx_spot_candles/okx_spot_candles.py](hummingbot/data_feed/candles_feed/okx_spot_candles/okx_spot_candles.py)
- [hummingbot/data_feed/market_data_provider.py](hummingbot/data_feed/market_data_provider.py)
- [test/hummingbot/client/command/test_gateway_lp_command.py](test/hummingbot/client/command/test_gateway_lp_command.py)
- [test/hummingbot/client/command/test_gateway_pool_command.py](test/hummingbot/client/command/test_gateway_pool_command.py)
- [test/hummingbot/client/ui/test_login_prompt.py](test/hummingbot/client/ui/test_login_prompt.py)
- [test/hummingbot/connector/gateway/test_command_utils_lp.py](test/hummingbot/connector/gateway/test_command_utils_lp.py)
- [test/hummingbot/core/rate_oracle/test_rate_oracle.py](test/hummingbot/core/rate_oracle/test_rate_oracle.py)
- [test/hummingbot/core/test_network_base.py](test/hummingbot/core/test_network_base.py)
- [test/hummingbot/core/utils/test_map_df_to_str.py](test/hummingbot/core/utils/test_map_df_to_str.py)
- [test/hummingbot/data_feed/test_amm_gateway_data_feed.py](test/hummingbot/data_feed/test_amm_gateway_data_feed.py)
- [test/hummingbot/data_feed/test_market_data_provider.py](test/hummingbot/data_feed/test_market_data_provider.py)
- [test/hummingbot/data_feed/test_wallet_tracker_data_feed.py](test/hummingbot/data_feed/test_wallet_tracker_data_feed.py)
- [test/hummingbot/strategy/__init__.py](test/hummingbot/strategy/__init__.py)

</details>



This section provides an overview of the data feed subsystem in Hummingbot. This system is responsible for providing real-time and historical price data, cross-asset valuation rates, and OHLCV (Open, High, Low, Close, Volume) candle data to strategies and controllers.

The subsystem is divided into three primary components:
1.  **Candles Feeds**: High-performance OHLCV data streams.
2.  **Rate Oracle**: A singleton service for asset conversion and valuation.
3.  **Market Data Provider**: A high-level abstraction for V2 strategies to consume multiplexed data.

## System Overview

The following diagram illustrates how data flows from external sources (Exchanges and Gateway) through the internal data feed entities to the strategy layer.

### Data Flow Architecture
```mermaid
graph TD
    subgraph "ExternalSources"
        CEX["Centralized Exchanges (Binance, OKX, etc.)"]
        GW["Gateway (DEXs/AMM)"]
    end

    subgraph "DataFeedSubsystem"
        CF["CandlesBase (BinanceSpotCandles, etc.)"]
        RO["RateOracle (Singleton)"]
        MDP["MarketDataProvider"]
    end

    subgraph "StrategyLayer"
        V1["StrategyBase (V1)"]
        V2["StrategyV2Base / Controllers"]
    end

    CEX -- "WS/REST" --> CF
    CEX -- "REST" --> RO
    GW -- "HTTP/RPC" --> MDP
    
    CF -- "OHLCV Data" --> MDP
    RO -- "Price Rates" --> V1
    RO -- "Price Rates" --> MDP
    MDP -- "Multiplexed Data" --> V2
```
**Sources:** [hummingbot/data_feed/market_data_provider.py:28-49](), [hummingbot/core/rate_oracle/rate_oracle.py:60-89](), [hummingbot/data_feed/candles_feed/candles_base.py:21-45]()

---

## Candles Feed

The Candles Feed provides a standardized way to consume OHLCV data. Every exchange-specific candle feed inherits from `CandlesBase` [hummingbot/data_feed/candles_feed/candles_base.py:21](), which maintains a `deque` of candle records to ensure efficient memory usage and fast access to recent history [hummingbot/data_feed/candles_feed/candles_base.py:54]().

*   **Standardized Intervals**: Supports various timeframes from "1s" to "1M" mapped to seconds via `interval_to_seconds` [hummingbot/data_feed/candles_feed/candles_base.py:28-45]().
*   **Dual-Mode Operation**: Uses REST polling via `fetch_candles` for historical data initialization and WebSockets via `listen_for_subscriptions` for real-time updates [hummingbot/data_feed/candles_feed/candles_base.py:73-74]().
*   **Implementation Coverage**: Includes specialized classes for major exchanges such as `BinanceSpotCandles` [hummingbot/data_feed/candles_feed/binance_spot_candles/binance_spot_candles.py:10](), `KrakenSpotCandles` [hummingbot/data_feed/candles_feed/kraken_spot_candles/kraken_spot_candles.py:11](), and others.

For details, see [Candles Feed (#7.1)].

**Sources:** [hummingbot/data_feed/candles_feed/candles_base.py:49-65](), [hummingbot/data_feed/candles_feed/binance_spot_candles/binance_spot_candles.py:10-20](), [hummingbot/data_feed/candles_feed/kraken_spot_candles/kraken_spot_candles.py:11-23]()

---

## Rate Oracle and Price Sources

The `RateOracle` is a singleton service [hummingbot/core/rate_oracle/rate_oracle.py:70-73]() that provides exchange rates between any two tokens. It is primarily used for:
*   **Global Valuation**: Converting all balances to a common quote currency (defaulting to USD) for performance reporting [hummingbot/core/rate_oracle/rate_oracle.py:87]().
*   **Cross-Asset Pricing**: Helping strategies calculate profitability when trading across different base/quote pairs.

The `RateOracle` aggregates data from multiple `RateSourceBase` implementations, including `BinanceRateSource`, `KucoinRateSource`, `CoinGeckoRateSource`, and `CoinCapRateSource` [hummingbot/core/rate_oracle/rate_oracle.py:38-57](). It also allows falling back to live order books from registered connectors via `_get_rate_from_connectors` if a rate is not found in the primary source [hummingbot/core/rate_oracle/rate_oracle.py:103-122]().

For details, see [Rate Oracle and Price Sources (#7.2)].

**Sources:** [hummingbot/core/rate_oracle/rate_oracle.py:60-89](), [hummingbot/client/config/client_config_map.py:27-28]()

---

## Market Data Provider

The `MarketDataProvider` is a utility class designed for the V2 Strategy Framework. It acts as a facade that simplifies how `StrategyV2Base` and its `ControllerBase` components interact with market data.

*   **Multiplexing**: It manages multiple `CandlesFeed` instances and `ConnectorBase` instances simultaneously [hummingbot/data_feed/market_data_provider.py:40-41]().
*   **Non-Trading Connectors**: It can spin up "non-trading" connector instances using `LazyDict` [hummingbot/data_feed/market_data_provider.py:45]()—connectors initialized without requiring full API keys—to fetch public market data (order books, trades).
*   **Gateway Integration**: It facilitates price discovery for DEXs by communicating with the `GatewayHttpClient` for price and swap provider info [hummingbot/data_feed/market_data_provider.py:121-138]().

For details, see [Market Data Provider (#7.3)].

**Sources:** [hummingbot/data_feed/market_data_provider.py:28-49](), [hummingbot/data_feed/market_data_provider.py:106-145]()

---

## Code Entity Map

The following diagram maps the logical data concepts to their specific implementations in the codebase.

### Entity Relationship Diagram
```mermaid
classDiagram
    class RateOracle {
        +get_instance()
        +get_pair_rate(pair)
        +source: RateSourceBase
        +_connectors: Dict
    }
    class CandlesBase {
        +_candles: deque
        +fetch_candles()
        +listen_for_subscriptions()
        +interval_to_seconds: bidict
    }
    class MarketDataProvider {
        +candles_feeds: Dict
        +connectors: Dict
        +_non_trading_connectors: LazyDict
        +initialize_candles_feed(config)
        +get_price_by_type(connector, pair, type)
    }
    class GatewayHttpClient {
        +get_price(network, base, quote)
        +get_default_swap_provider(network)
    }

    RateOracle --|> NetworkBase
    CandlesBase --|> NetworkBase
    MarketDataProvider ..> CandlesBase : manages
    MarketDataProvider ..> RateOracle : queries
    MarketDataProvider ..> GatewayHttpClient : queries
```
**Sources:** [hummingbot/core/rate_oracle/rate_oracle.py:60](), [hummingbot/data_feed/candles_feed/candles_base.py:21](), [hummingbot/data_feed/market_data_provider.py:28](), [hummingbot/core/gateway/gateway_http_client.py:63]()

---

# Page: Candles Feed

# Candles Feed

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/data_feed/candles_feed/__init__.py](hummingbot/data_feed/candles_feed/__init__.py)
- [hummingbot/data_feed/candles_feed/ascend_ex_spot_candles/__init__.py](hummingbot/data_feed/candles_feed/ascend_ex_spot_candles/__init__.py)
- [hummingbot/data_feed/candles_feed/ascend_ex_spot_candles/ascend_ex_spot_candles.py](hummingbot/data_feed/candles_feed/ascend_ex_spot_candles/ascend_ex_spot_candles.py)
- [hummingbot/data_feed/candles_feed/ascend_ex_spot_candles/constants.py](hummingbot/data_feed/candles_feed/ascend_ex_spot_candles/constants.py)
- [hummingbot/data_feed/candles_feed/binance_perpetual_candles/__init__.py](hummingbot/data_feed/candles_feed/binance_perpetual_candles/__init__.py)
- [hummingbot/data_feed/candles_feed/binance_perpetual_candles/binance_perpetual_candles.py](hummingbot/data_feed/candles_feed/binance_perpetual_candles/binance_perpetual_candles.py)
- [hummingbot/data_feed/candles_feed/binance_perpetual_candles/constants.py](hummingbot/data_feed/candles_feed/binance_perpetual_candles/constants.py)
- [hummingbot/data_feed/candles_feed/binance_spot_candles/__init__.py](hummingbot/data_feed/candles_feed/binance_spot_candles/__init__.py)
- [hummingbot/data_feed/candles_feed/binance_spot_candles/binance_spot_candles.py](hummingbot/data_feed/candles_feed/binance_spot_candles/binance_spot_candles.py)
- [hummingbot/data_feed/candles_feed/binance_spot_candles/constants.py](hummingbot/data_feed/candles_feed/binance_spot_candles/constants.py)
- [hummingbot/data_feed/candles_feed/bybit_perpetual_candles/__init__.py](hummingbot/data_feed/candles_feed/bybit_perpetual_candles/__init__.py)
- [hummingbot/data_feed/candles_feed/bybit_perpetual_candles/bybit_perpetual_candles.py](hummingbot/data_feed/candles_feed/bybit_perpetual_candles/bybit_perpetual_candles.py)
- [hummingbot/data_feed/candles_feed/bybit_perpetual_candles/constants.py](hummingbot/data_feed/candles_feed/bybit_perpetual_candles/constants.py)
- [hummingbot/data_feed/candles_feed/bybit_spot_candles/bybit_spot_candles.py](hummingbot/data_feed/candles_feed/bybit_spot_candles/bybit_spot_candles.py)
- [hummingbot/data_feed/candles_feed/candles_base.py](hummingbot/data_feed/candles_feed/candles_base.py)
- [hummingbot/data_feed/candles_feed/candles_factory.py](hummingbot/data_feed/candles_feed/candles_factory.py)
- [hummingbot/data_feed/candles_feed/gate_io_perpetual_candles/__init__.py](hummingbot/data_feed/candles_feed/gate_io_perpetual_candles/__init__.py)
- [hummingbot/data_feed/candles_feed/gate_io_perpetual_candles/constants.py](hummingbot/data_feed/candles_feed/gate_io_perpetual_candles/constants.py)
- [hummingbot/data_feed/candles_feed/gate_io_perpetual_candles/gate_io_perpetual_candles.py](hummingbot/data_feed/candles_feed/gate_io_perpetual_candles/gate_io_perpetual_candles.py)
- [hummingbot/data_feed/candles_feed/gate_io_spot_candles/__init__.py](hummingbot/data_feed/candles_feed/gate_io_spot_candles/__init__.py)
- [hummingbot/data_feed/candles_feed/gate_io_spot_candles/constants.py](hummingbot/data_feed/candles_feed/gate_io_spot_candles/constants.py)
- [hummingbot/data_feed/candles_feed/gate_io_spot_candles/gate_io_spot_candles.py](hummingbot/data_feed/candles_feed/gate_io_spot_candles/gate_io_spot_candles.py)
- [hummingbot/data_feed/candles_feed/hyperliquid_perpetual_candles/__init__.py](hummingbot/data_feed/candles_feed/hyperliquid_perpetual_candles/__init__.py)
- [hummingbot/data_feed/candles_feed/hyperliquid_perpetual_candles/constants.py](hummingbot/data_feed/candles_feed/hyperliquid_perpetual_candles/constants.py)
- [hummingbot/data_feed/candles_feed/hyperliquid_perpetual_candles/hyperliquid_perpetual_candles.py](hummingbot/data_feed/candles_feed/hyperliquid_perpetual_candles/hyperliquid_perpetual_candles.py)
- [hummingbot/data_feed/candles_feed/hyperliquid_spot_candles/__init__.py](hummingbot/data_feed/candles_feed/hyperliquid_spot_candles/__init__.py)
- [hummingbot/data_feed/candles_feed/hyperliquid_spot_candles/constants.py](hummingbot/data_feed/candles_feed/hyperliquid_spot_candles/constants.py)
- [hummingbot/data_feed/candles_feed/hyperliquid_spot_candles/hyperliquid_spot_candles.py](hummingbot/data_feed/candles_feed/hyperliquid_spot_candles/hyperliquid_spot_candles.py)
- [hummingbot/data_feed/candles_feed/kraken_spot_candles/constants.py](hummingbot/data_feed/candles_feed/kraken_spot_candles/constants.py)
- [hummingbot/data_feed/candles_feed/kraken_spot_candles/kraken_spot_candles.py](hummingbot/data_feed/candles_feed/kraken_spot_candles/kraken_spot_candles.py)
- [hummingbot/data_feed/candles_feed/kucoin_perpetual_candles/__init__.py](hummingbot/data_feed/candles_feed/kucoin_perpetual_candles/__init__.py)
- [hummingbot/data_feed/candles_feed/kucoin_perpetual_candles/constants.py](hummingbot/data_feed/candles_feed/kucoin_perpetual_candles/constants.py)
- [hummingbot/data_feed/candles_feed/kucoin_perpetual_candles/kucoin_perpetual_candles.py](hummingbot/data_feed/candles_feed/kucoin_perpetual_candles/kucoin_perpetual_candles.py)
- [hummingbot/data_feed/candles_feed/kucoin_spot_candles/constants.py](hummingbot/data_feed/candles_feed/kucoin_spot_candles/constants.py)
- [hummingbot/data_feed/candles_feed/kucoin_spot_candles/kucoin_spot_candles.py](hummingbot/data_feed/candles_feed/kucoin_spot_candles/kucoin_spot_candles.py)
- [hummingbot/data_feed/candles_feed/mexc_perpetual_candles/mexc_perpetual_candles.py](hummingbot/data_feed/candles_feed/mexc_perpetual_candles/mexc_perpetual_candles.py)
- [hummingbot/data_feed/candles_feed/mexc_spot_candles/__init__.py](hummingbot/data_feed/candles_feed/mexc_spot_candles/__init__.py)
- [hummingbot/data_feed/candles_feed/mexc_spot_candles/constants.py](hummingbot/data_feed/candles_feed/mexc_spot_candles/constants.py)
- [hummingbot/data_feed/candles_feed/mexc_spot_candles/mexc_spot_candles.py](hummingbot/data_feed/candles_feed/mexc_spot_candles/mexc_spot_candles.py)
- [hummingbot/data_feed/candles_feed/okx_perpetual_candles/__init__.py](hummingbot/data_feed/candles_feed/okx_perpetual_candles/__init__.py)
- [hummingbot/data_feed/candles_feed/okx_perpetual_candles/constants.py](hummingbot/data_feed/candles_feed/okx_perpetual_candles/constants.py)
- [hummingbot/data_feed/candles_feed/okx_perpetual_candles/okx_perpetual_candles.py](hummingbot/data_feed/candles_feed/okx_perpetual_candles/okx_perpetual_candles.py)
- [hummingbot/data_feed/candles_feed/okx_spot_candles/okx_spot_candles.py](hummingbot/data_feed/candles_feed/okx_spot_candles/okx_spot_candles.py)
- [scripts/candles_example.py](scripts/candles_example.py)
- [scripts/external_events_example.py](scripts/external_events_example.py)
- [scripts/screener_volatility.py](scripts/screener_volatility.py)
- [test/hummingbot/data_feed/candles_feed/ascend_ex_spot_candles/__init__.py](test/hummingbot/data_feed/candles_feed/ascend_ex_spot_candles/__init__.py)
- [test/hummingbot/data_feed/candles_feed/ascend_ex_spot_candles/test_ascend_ex_spot_candles.py](test/hummingbot/data_feed/candles_feed/ascend_ex_spot_candles/test_ascend_ex_spot_candles.py)
- [test/hummingbot/data_feed/candles_feed/binance_perpetual_candles/test_binance_perpetual_candles.py](test/hummingbot/data_feed/candles_feed/binance_perpetual_candles/test_binance_perpetual_candles.py)
- [test/hummingbot/data_feed/candles_feed/binance_spot_candles/test_binance_spot_candles.py](test/hummingbot/data_feed/candles_feed/binance_spot_candles/test_binance_spot_candles.py)
- [test/hummingbot/data_feed/candles_feed/bybit_perpetual_candles/__init__.py](test/hummingbot/data_feed/candles_feed/bybit_perpetual_candles/__init__.py)
- [test/hummingbot/data_feed/candles_feed/bybit_perpetual_candles/test_bybit_perpetual_candles.py](test/hummingbot/data_feed/candles_feed/bybit_perpetual_candles/test_bybit_perpetual_candles.py)
- [test/hummingbot/data_feed/candles_feed/bybit_spot_candles/test_bybit_spot_candles.py](test/hummingbot/data_feed/candles_feed/bybit_spot_candles/test_bybit_spot_candles.py)
- [test/hummingbot/data_feed/candles_feed/gate_io_perpetual_candles/__init__.py](test/hummingbot/data_feed/candles_feed/gate_io_perpetual_candles/__init__.py)
- [test/hummingbot/data_feed/candles_feed/gate_io_perpetual_candles/test_gate_io_perpetual_candles.py](test/hummingbot/data_feed/candles_feed/gate_io_perpetual_candles/test_gate_io_perpetual_candles.py)
- [test/hummingbot/data_feed/candles_feed/gate_io_spot_candles/test_gate_io_spot_candles.py](test/hummingbot/data_feed/candles_feed/gate_io_spot_candles/test_gate_io_spot_candles.py)
- [test/hummingbot/data_feed/candles_feed/hyperliquid_perpetual_candles/test_hyperliquid_perpetual_candles.py](test/hummingbot/data_feed/candles_feed/hyperliquid_perpetual_candles/test_hyperliquid_perpetual_candles.py)
- [test/hummingbot/data_feed/candles_feed/hyperliquid_spot_candles/test_hyperliquid_spot_candles.py](test/hummingbot/data_feed/candles_feed/hyperliquid_spot_candles/test_hyperliquid_spot_candles.py)
- [test/hummingbot/data_feed/candles_feed/kraken_spot_candles/test_kraken_spot_candles.py](test/hummingbot/data_feed/candles_feed/kraken_spot_candles/test_kraken_spot_candles.py)
- [test/hummingbot/data_feed/candles_feed/kucoin_perpetual_candles/__init__.py](test/hummingbot/data_feed/candles_feed/kucoin_perpetual_candles/__init__.py)
- [test/hummingbot/data_feed/candles_feed/kucoin_perpetual_candles/test_kucoin_perpetual_candles.py](test/hummingbot/data_feed/candles_feed/kucoin_perpetual_candles/test_kucoin_perpetual_candles.py)
- [test/hummingbot/data_feed/candles_feed/kucoin_spot_candles/test_kucoin_spot_candles.py](test/hummingbot/data_feed/candles_feed/kucoin_spot_candles/test_kucoin_spot_candles.py)
- [test/hummingbot/data_feed/candles_feed/mexc_perpetual_candles/test_mexc_perpetual_candles.py](test/hummingbot/data_feed/candles_feed/mexc_perpetual_candles/test_mexc_perpetual_candles.py)
- [test/hummingbot/data_feed/candles_feed/mexc_spot_candles/__init__.py](test/hummingbot/data_feed/candles_feed/mexc_spot_candles/__init__.py)
- [test/hummingbot/data_feed/candles_feed/okx_perpetual_candles/__init__.py](test/hummingbot/data_feed/candles_feed/okx_perpetual_candles/__init__.py)
- [test/hummingbot/data_feed/candles_feed/okx_perpetual_candles/test_okx_perpetual_candles.py](test/hummingbot/data_feed/candles_feed/okx_perpetual_candles/test_okx_perpetual_candles.py)
- [test/hummingbot/data_feed/candles_feed/okx_spot_candles/test_okx_spot_candles.py](test/hummingbot/data_feed/candles_feed/okx_spot_candles/test_okx_spot_candles.py)
- [test/hummingbot/data_feed/candles_feed/test_candles_base.py](test/hummingbot/data_feed/candles_feed/test_candles_base.py)
- [test/hummingbot/data_feed/candles_feed/test_candles_factory.py](test/hummingbot/data_feed/candles_feed/test_candles_factory.py)

</details>



The Candles Feed subsystem provides a standardized interface for fetching, storing, and streaming OHLCV (Open, High, Low, Close, Volume) data from various cryptocurrency exchanges. It utilizes a hybrid approach, combining REST API polling for historical data and WebSocket streams for real-time updates.

## Core Architecture

The system is built around the `CandlesBase` class which manages a fixed-size buffer of candle data. Subclasses implement exchange-specific logic for message parsing and connection management.

### CandlesBase Class

`CandlesBase` inherits from `NetworkBase` and serves as the foundation for all candle data feeds [hummingbot/data_feed/candles_feed/candles_base.py:21](). It maintains a `deque` named `_candles` to store candle records, ensuring that only the most recent `max_records` are kept in memory [hummingbot/data_feed/candles_feed/candles_base.py:54]().

**Key Attributes:**
*   **`interval_to_seconds`**: A `bidict` mapping human-readable intervals (e.g., "1m", "1h") to integer seconds [hummingbot/data_feed/candles_feed/candles_base.py:28-45]().
*   **`columns`**: Standardized OHLCV format including `timestamp`, `open`, `high`, `low`, `close`, `volume`, `quote_asset_volume`, `n_trades`, `taker_buy_base_volume`, and `taker_buy_quote_volume` [hummingbot/data_feed/candles_feed/candles_base.py:46-47]().
*   **`_candles`**: A `deque` with `maxlen=max_records` containing the candle data [hummingbot/data_feed/candles_feed/candles_base.py:54]().

**Key Methods:**
*   **`start_network()`**: Initializes exchange data and starts the WebSocket subscription task [hummingbot/data_feed/candles_feed/candles_base.py:68-74]().
*   **`fetch_candles()`**: An abstract method implemented by subclasses to retrieve candles via REST [hummingbot/data_feed/candles_feed/candles_base.py:214]().
*   **`get_historical_candles()`**: Iteratively fetches historical data between two timestamps, handling pagination and ensuring data continuity [hummingbot/data_feed/candles_feed/candles_base.py:168-188]().
*   **`candles_df`**: Returns the current buffer as a Pandas DataFrame for easy strategy consumption [hummingbot/data_feed/candles_feed/candles_base.py:146-150]().

### Data Flow Diagram

The following diagram illustrates how data flows from an exchange into the internal buffer.

Title: Candle Data Acquisition Flow
```mermaid
graph TD
    subgraph "Exchange API"
        REST["REST API (Historical)"]
        WS["WebSocket (Real-time)"]
    end

    subgraph "CandlesBase Implementation"
        Init["initialize_exchange_data()"]
        Fetch["fetch_candles()"]
        Listen["listen_for_subscriptions()"]
        ParseWS["_parse_websocket_message()"]
        Buffer["_candles (deque)"]
    end

    Init --> REST
    Fetch --> REST
    REST -- "JSON Response" --> Fetch
    Fetch -- "List[List]" --> Buffer

    Listen --> WS
    WS -- "WS Frame" --> Listen
    Listen -- "Raw Data" --> ParseWS
    ParseWS -- "Dict" --> Buffer

    Buffer --> Strategy["Strategy / Controller"]
```
Sources: [hummingbot/data_feed/candles_feed/candles_base.py:68-188](), [hummingbot/data_feed/candles_feed/binance_spot_candles/binance_spot_candles.py:80-109]()

## CandlesFactory

The `CandlesFactory` class provides a centralized mechanism to instantiate the correct candle feed based on a `CandlesConfig` [hummingbot/data_feed/candles_feed/candles_factory.py:49](). It maintains a mapping of connector names to their respective class implementations [hummingbot/data_feed/candles_feed/candles_factory.py:55-84]().

### Supported Connectors Mapping

| Connector Name | Implementation Class |
| :--- | :--- |
| `binance` | `BinanceSpotCandles` |
| `binance_perpetual` | `BinancePerpetualCandles` |
| `kraken` | `KrakenSpotCandles` |
| `okx` | `OKXSpotCandles` |
| `okx_perpetual` | `OKXPerpetualCandles` |
| `kucoin` | `KucoinSpotCandles` |
| `gate_io` | `GateioSpotCandles` |
| `hyperliquid` | `HyperliquidSpotCandles` |
| `bybit` | `BybitSpotCandles` |
| `mexc` | `MexcSpotCandles` |

Sources: [hummingbot/data_feed/candles_feed/candles_factory.py:55-84]()

## Implementation Details

### WebSocket and REST Integration
Every exchange implementation must define specific parameters for its API. For example, `BinanceSpotCandles` implements:
*   **`_get_rest_candles_params`**: Formats the symbol and interval for the Binance `kline` endpoint [hummingbot/data_feed/candles_feed/binance_spot_candles/binance_spot_candles.py:67-78]().
*   **`ws_subscription_payload`**: Generates the JSON payload to subscribe to the `@kline_<interval>` stream [hummingbot/data_feed/candles_feed/binance_spot_candles/binance_spot_candles.py:87-94]().
*   **`_parse_websocket_message`**: Extracts the kline data from the incoming WebSocket frame [hummingbot/data_feed/candles_feed/binance_spot_candles/binance_spot_candles.py:96-109]().

### Exchange Specifics
*   **Kraken**: Limits historical requests to a maximum of 720 records [hummingbot/data_feed/candles_feed/kraken_spot_candles/kraken_spot_candles.py:21-22]() and requires specific symbol conversion (e.g., BTC to XBT) [hummingbot/data_feed/candles_feed/kraken_spot_candles/kraken_spot_candles.py:68-71]().
*   **Gate.io Perpetual**: Requires fetching a `quanto_multiplier` during initialization to correctly calculate trade volumes [hummingbot/data_feed/candles_feed/gate_io_perpetual_candles/gate_io_perpetual_candles.py:59-60, 71-79]().
*   **KuCoin**: Uses a dynamic WebSocket URL obtained via a POST request to the `public_ws_url` endpoint during initialization [hummingbot/data_feed/candles_feed/kucoin_spot_candles/kucoin_spot_candles.py:144-154]().
*   **OKX Perpetual**: Appends `-SWAP` to the trading pair and handles specific REST parameter naming like `instId` and `bar` [hummingbot/data_feed/candles_feed/okx_perpetual_candles/okx_perpetual_candles.py:64-84]().

### Code Entity Relationship

The following diagram maps the logical components of the Candle Feed to their specific Python classes and attributes.

Title: Candles Feed Entity Map
```mermaid
classDiagram
    class CandlesBase {
        <<Abstract>>
        +deque _candles
        +bidict interval_to_seconds
        +start_network()
        +get_historical_candles()
        +candles_df()
    }

    class BinanceSpotCandles {
        +ws_subscription_payload()
        +_parse_websocket_message()
    }

    class KrakenSpotCandles {
        +get_exchange_trading_pair()
        +MAX_CANDLES_AGO
    }

    class CandlesFactory {
        +dict _candles_map
        +get_candle(config)
    }

    class CandlesConfig {
        +str connector
        +str trading_pair
        +str interval
        +int max_records
    }

    CandlesBase <|-- BinanceSpotCandles
    CandlesBase <|-- KrakenSpotCandles
    CandlesFactory ..> CandlesBase : creates
    CandlesFactory ..> CandlesConfig : uses
```
Sources: [hummingbot/data_feed/candles_feed/candles_base.py:21](), [hummingbot/data_feed/candles_feed/candles_factory.py:49](), [hummingbot/data_feed/candles_feed/binance_spot_candles/binance_spot_candles.py:10](), [hummingbot/data_feed/candles_feed/kraken_spot_candles/kraken_spot_candles.py:11](), [hummingbot/data_feed/candles_feed/data_types.py:16]()

## Data Validation

`CandlesBase` includes internal checks to ensure the integrity of the candle stream:
1.  **Sorting**: The `check_candles_sorted_and_equidistant` method verifies that timestamps are strictly increasing in ascending order [hummingbot/data_feed/candles_feed/candles_base.py:231-235]().
2.  **Continuity**: It checks that the difference between consecutive timestamps matches the expected `interval_in_seconds`. If a gap or overlap is detected, it logs a warning and resets the buffer to ensure data consistency [hummingbot/data_feed/candles_feed/candles_base.py:240-252]().
3.  **Deduplication**: When fetching historical data, `drop_duplicates` is called on the resulting DataFrame to prevent overlapping segments from corrupting the feed [hummingbot/data_feed/candles_feed/candles_base.py:186]().

Sources: [hummingbot/data_feed/candles_feed/candles_base.py:183-252]()

---

# Page: Rate Oracle and Price Sources

# Rate Oracle and Price Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/client/config/client_config_map.py](hummingbot/client/config/client_config_map.py)
- [hummingbot/client/config/conf_migration.py](hummingbot/client/config/conf_migration.py)
- [hummingbot/client/ui/__init__.py](hummingbot/client/ui/__init__.py)
- [hummingbot/connector/exchange/coinbase_advanced_trade/coinbase_advanced_trade_utils.py](hummingbot/connector/exchange/coinbase_advanced_trade/coinbase_advanced_trade_utils.py)
- [hummingbot/core/rate_oracle/rate_oracle.py](hummingbot/core/rate_oracle/rate_oracle.py)
- [hummingbot/core/rate_oracle/sources/ascend_ex_rate_source.py](hummingbot/core/rate_oracle/sources/ascend_ex_rate_source.py)
- [hummingbot/core/rate_oracle/sources/binance_rate_source.py](hummingbot/core/rate_oracle/sources/binance_rate_source.py)
- [hummingbot/core/rate_oracle/sources/coin_gecko_rate_source.py](hummingbot/core/rate_oracle/sources/coin_gecko_rate_source.py)
- [hummingbot/core/rate_oracle/sources/coinbase_advanced_trade_rate_source.py](hummingbot/core/rate_oracle/sources/coinbase_advanced_trade_rate_source.py)
- [hummingbot/core/rate_oracle/sources/cube_rate_source.py](hummingbot/core/rate_oracle/sources/cube_rate_source.py)
- [hummingbot/core/rate_oracle/sources/derive_rate_source.py](hummingbot/core/rate_oracle/sources/derive_rate_source.py)
- [hummingbot/core/rate_oracle/sources/dexalot_rate_source.py](hummingbot/core/rate_oracle/sources/dexalot_rate_source.py)
- [hummingbot/core/rate_oracle/sources/gate_io_rate_source.py](hummingbot/core/rate_oracle/sources/gate_io_rate_source.py)
- [hummingbot/core/rate_oracle/sources/hyperliquid_perpetual_rate_source.py](hummingbot/core/rate_oracle/sources/hyperliquid_perpetual_rate_source.py)
- [hummingbot/core/rate_oracle/sources/hyperliquid_rate_source.py](hummingbot/core/rate_oracle/sources/hyperliquid_rate_source.py)
- [hummingbot/core/rate_oracle/sources/kucoin_rate_source.py](hummingbot/core/rate_oracle/sources/kucoin_rate_source.py)
- [hummingbot/core/utils/__init__.py](hummingbot/core/utils/__init__.py)
- [hummingbot/data_feed/coin_gecko_data_feed/coin_gecko_constants.py](hummingbot/data_feed/coin_gecko_data_feed/coin_gecko_constants.py)
- [hummingbot/data_feed/coin_gecko_data_feed/coin_gecko_data_feed.py](hummingbot/data_feed/coin_gecko_data_feed/coin_gecko_data_feed.py)
- [test/hummingbot/client/ui/test_login_prompt.py](test/hummingbot/client/ui/test_login_prompt.py)
- [test/hummingbot/core/rate_oracle/sources/test_ascend_ex_rate_source.py](test/hummingbot/core/rate_oracle/sources/test_ascend_ex_rate_source.py)
- [test/hummingbot/core/rate_oracle/sources/test_binance_rate_source.py](test/hummingbot/core/rate_oracle/sources/test_binance_rate_source.py)
- [test/hummingbot/core/rate_oracle/sources/test_coin_cap_rate_source.py](test/hummingbot/core/rate_oracle/sources/test_coin_cap_rate_source.py)
- [test/hummingbot/core/rate_oracle/sources/test_coin_gecko_rate_source.py](test/hummingbot/core/rate_oracle/sources/test_coin_gecko_rate_source.py)
- [test/hummingbot/core/rate_oracle/sources/test_coinbase_advanced_trade_rate_source.py](test/hummingbot/core/rate_oracle/sources/test_coinbase_advanced_trade_rate_source.py)
- [test/hummingbot/core/rate_oracle/sources/test_dexalot_rate_source.py](test/hummingbot/core/rate_oracle/sources/test_dexalot_rate_source.py)
- [test/hummingbot/core/rate_oracle/sources/test_gate_io_rate_source.py](test/hummingbot/core/rate_oracle/sources/test_gate_io_rate_source.py)
- [test/hummingbot/core/rate_oracle/sources/test_hyperliquid_perpetual_rate_source.py](test/hummingbot/core/rate_oracle/sources/test_hyperliquid_perpetual_rate_source.py)
- [test/hummingbot/core/rate_oracle/sources/test_hyperliquid_rate_source.py](test/hummingbot/core/rate_oracle/sources/test_hyperliquid_rate_source.py)
- [test/hummingbot/core/rate_oracle/sources/test_kucoin_rate_source.py](test/hummingbot/core/rate_oracle/sources/test_kucoin_rate_source.py)
- [test/hummingbot/core/rate_oracle/test_rate_oracle.py](test/hummingbot/core/rate_oracle/test_rate_oracle.py)
- [test/hummingbot/core/test_network_base.py](test/hummingbot/core/test_network_base.py)
- [test/hummingbot/core/utils/test_map_df_to_str.py](test/hummingbot/core/utils/test_map_df_to_str.py)
- [test/hummingbot/core/utils/test_trading_pair_fetcher.py](test/hummingbot/core/utils/test_trading_pair_fetcher.py)
- [test/hummingbot/data_feed/test_coin_gecko_data_feed.py](test/hummingbot/data_feed/test_coin_gecko_data_feed.py)
- [test/hummingbot/strategy/__init__.py](test/hummingbot/strategy/__init__.py)

</details>



The **Rate Oracle** is a centralized utility in Hummingbot designed to provide real-time conversion rates between any two token symbols. It aggregates price data from various external sources (CEXs and data aggregators) and provides fallback mechanisms using live exchange connectors. This subsystem is critical for cross-asset valuation, balance reporting in a unified currency (e.g., USD), and arbitrage calculations.

## Overview and Implementation

The `RateOracle` class implemented in [hummingbot/core/rate_oracle/rate_oracle.py:60-65]() is a singleton that manages a collection of `RateSourceBase` implementations. It maintains an internal cache of prices and provides both synchronous and asynchronous methods to retrieve rates for trading pairs.

### Core Components

| Component | Role |
|:---|:---|
| **RateOracle** | The singleton manager that orchestrates price fetching and rate calculation [hummingbot/core/rate_oracle/rate_oracle.py:60-73](). |
| **RateSourceBase** | Abstract base class defining the interface for price providers [hummingbot/core/rate_oracle/sources/rate_source_base.py](). |
| **find_rate** | A utility function that performs pathfinding to calculate rates between tokens using direct, reverse, or proxy (common denominator) matches [hummingbot/core/rate_oracle/utils.py:8-38](). |

### Rate Oracle Data Flow
This diagram illustrates how the `RateOracle` aggregates data from global sources and local connectors to serve price requests.

```mermaid
graph TD
    subgraph "External Sources"
        A["BinanceRateSource"]
        B["CoinGeckoRateSource"]
        C["KucoinRateSource"]
        D["...Other Sources"]
    end

    subgraph "Code Entities"
        E["RateOracle Singleton"]
        F["_prices: Dict[str, Decimal]"]
        G["_connectors: Dict[str, ConnectorBase]"]
    end

    A & B & C & D -->|fetch_prices| E
    E -->|update| F
    
    H["Strategy/Client"] -->|get_pair_rate| E
    E -->|1. Check Cache| F
    E -->|2. Fallback| G
    G -->|get_price_by_type| I["Connector OrderBook"]
```
Sources: [hummingbot/core/rate_oracle/rate_oracle.py:38-57](), [hummingbot/core/rate_oracle/rate_oracle.py:103-122](), [hummingbot/core/rate_oracle/rate_oracle.py:84-88]()

## Price Sources and Aggregation

Hummingbot supports a wide array of price sources defined in the `RATE_ORACLE_SOURCES` registry [hummingbot/core/rate_oracle/rate_oracle.py:38-57]().

### Supported Sources
*   **Exchanges:** Binance, KuCoin, Gate.io, AscendEx, Coinbase Advanced Trade, Mexc, Cube, Dexalot, Hyperliquid [hummingbot/core/rate_oracle/rate_oracle.py:38-57]().
*   **Aggregators:** CoinGecko, CoinCap [hummingbot/core/rate_oracle/rate_oracle.py:41-42]().
*   **Perpetual Sources:** Aevo, Hyperliquid Perpetual, Architect, Derive, Evedex, Pacifica, Decibel [hummingbot/core/rate_oracle/rate_oracle.py:39-56]().

### Source Selection and Configuration
The active source is determined by the `rate_oracle_source` setting in the `ClientConfigMap`. When the configuration changes, the `RateOracle` instance updates its source dynamically via its setter [hummingbot/core/rate_oracle/rate_oracle.py:149-151]().

### CoinGecko Integration
The `CoinGeckoRateSource` uses the `CoinGeckoDataFeed` to fetch prices for the top 2500 assets by market cap, typically covering assets down to ~$500K USD market cap [hummingbot/core/rate_oracle/sources/coin_gecko_rate_source.py:97-122](). It implements a `try_event` decorator to handle API tier-specific rate limits and enforces a `COOLOFF_AFTER_BAN` period if `IOError` occurs during requests [hummingbot/core/rate_oracle/sources/coin_gecko_rate_source.py:69-94]().

Sources: [hummingbot/core/rate_oracle/rate_oracle.py:38-57](), [hummingbot/core/rate_oracle/sources/coin_gecko_rate_source.py:15-30](), [hummingbot/client/config/client_config_map.py:27]()

## Rate Calculation Logic

The `find_rate` utility is responsible for resolving the exchange rate between `base` and `quote` tokens using the following priority:

1.  **Direct Match:** If the pair exists in the price dictionary [hummingbot/core/rate_oracle/utils.py:19-20]().
2.  **Identical Tokens:** If `base == quote`, the rate is `1.0` [hummingbot/core/rate_oracle/utils.py:24-25]().
3.  **Reverse Match:** If the reverse pair exists, the rate is `1 / price` [hummingbot/core/rate_oracle/utils.py:26-28]().
4.  **Common Denominator (Proxy):** If no direct match exists, it searches for a common token (e.g., USDT) that links both, calculating `(base/common) * (common/quote)` [hummingbot/core/rate_oracle/utils.py:29-37]().

### Fallback to Connectors
If the configured `RateSource` cannot provide a price, the `RateOracle` uses live connectors registered via `register_connector` [hummingbot/core/rate_oracle/rate_oracle.py:90-95](). It iterates through `_connectors` and attempts to fetch the `PriceType.MidPrice` from the connector's internal order books [hummingbot/core/rate_oracle/rate_oracle.py:103-122]().

### System Entity Relationship
This diagram maps the natural language concept of "Price Sources" to the specific classes and methods in the codebase.

```mermaid
classDiagram
    class RateOracle {
        +_shared_instance: RateOracle
        +_prices: Dict
        +_source: RateSourceBase
        +get_pair_rate(pair: str) Decimal
        +register_connector(connector: ConnectorBase)
    }
    class RateSourceBase {
        <<abstract>>
        +get_prices(quote_token: str) Dict
    }
    class BinanceRateSource {
        +get_prices()
    }
    class CoinGeckoRateSource {
        -_coin_gecko_data_feed: CoinGeckoDataFeed
        +get_prices()
    }
    class ConnectorBase {
        +get_price_by_type(pair, price_type)
    }

    RateOracle o-- RateSourceBase : uses
    RateSourceBase <|-- BinanceRateSource
    RateSourceBase <|-- CoinGeckoRateSource
    RateOracle ..> ConnectorBase : fallback
```
Sources: [hummingbot/core/rate_oracle/rate_oracle.py:60-89](), [hummingbot/core/rate_oracle/sources/rate_source_base.py](), [hummingbot/connector/connector_base.py:16]()

## Usage in Strategies and Client

Strategies and the Hummingbot client use the `RateOracle` for critical cross-asset calculations:

1.  **Balance Valuation:** Converting all held assets into the `global_token` (e.g., USD) for unified portfolio reporting [hummingbot/core/rate_oracle/rate_oracle.py:87-88]().
2.  **Cross-Asset Arbitrage:** Normalizing prices across different quote assets (e.g., comparing BTC-USDT to BTC-DAI).
3.  **Cross-Exchange Market Making:** Resolving price differences between maker and taker exchanges when they do not share the same quote currency.

### Key Functions
*   `get_pair_rate(pair)`: Synchronously returns the rate from the internal `_prices` cache or fallback connectors [hummingbot/core/rate_oracle/rate_oracle.py:197-210]().
*   `rate_async(pair)`: Asynchronously ensures the oracle is ready (via `_ready_event`) before returning a rate [hummingbot/core/rate_oracle/rate_oracle.py:212-218]().
*   `register_connector(connector)`: Adds a live exchange instance to the fallback pool [hummingbot/core/rate_oracle/rate_oracle.py:90-95]().

Sources: [hummingbot/core/rate_oracle/rate_oracle.py:197-218](), [hummingbot/core/rate_oracle/rate_oracle.py:84-95](), [hummingbot/core/rate_oracle/rate_oracle.py:103-122]()

---

# Page: Market Data Provider

# Market Data Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/client/command/command_utils.py](hummingbot/client/command/command_utils.py)
- [hummingbot/client/command/gateway_approve_command.py](hummingbot/client/command/gateway_approve_command.py)
- [hummingbot/client/command/gateway_lp_command.py](hummingbot/client/command/gateway_lp_command.py)
- [hummingbot/client/command/gateway_pool_command.py](hummingbot/client/command/gateway_pool_command.py)
- [hummingbot/client/command/gateway_swap_command.py](hummingbot/client/command/gateway_swap_command.py)
- [hummingbot/client/command/lp_command_utils.py](hummingbot/client/command/lp_command_utils.py)
- [hummingbot/connector/gateway/gateway.py](hummingbot/connector/gateway/gateway.py)
- [hummingbot/connector/gateway/gateway_base.py](hummingbot/connector/gateway/gateway_base.py)
- [hummingbot/core/network_base.py](hummingbot/core/network_base.py)
- [hummingbot/core/rate_oracle/__init__.py](hummingbot/core/rate_oracle/__init__.py)
- [hummingbot/core/rate_oracle/utils.py](hummingbot/core/rate_oracle/utils.py)
- [hummingbot/data_feed/amm_gateway_data_feed.py](hummingbot/data_feed/amm_gateway_data_feed.py)
- [hummingbot/data_feed/candles_feed/data_types.py](hummingbot/data_feed/candles_feed/data_types.py)
- [hummingbot/data_feed/custom_api_data_feed.py](hummingbot/data_feed/custom_api_data_feed.py)
- [hummingbot/data_feed/data_feed_base.py](hummingbot/data_feed/data_feed_base.py)
- [hummingbot/data_feed/liquidations_feed/__init__.py](hummingbot/data_feed/liquidations_feed/__init__.py)
- [hummingbot/data_feed/liquidations_feed/binance/__init__.py](hummingbot/data_feed/liquidations_feed/binance/__init__.py)
- [hummingbot/data_feed/liquidations_feed/binance/binance_liquidations.py](hummingbot/data_feed/liquidations_feed/binance/binance_liquidations.py)
- [hummingbot/data_feed/liquidations_feed/binance/constants.py](hummingbot/data_feed/liquidations_feed/binance/constants.py)
- [hummingbot/data_feed/liquidations_feed/liquidations_base.py](hummingbot/data_feed/liquidations_feed/liquidations_base.py)
- [hummingbot/data_feed/liquidations_feed/liquidations_factory.py](hummingbot/data_feed/liquidations_feed/liquidations_factory.py)
- [hummingbot/data_feed/market_data_provider.py](hummingbot/data_feed/market_data_provider.py)
- [test/hummingbot/client/command/test_gateway_lp_command.py](test/hummingbot/client/command/test_gateway_lp_command.py)
- [test/hummingbot/client/command/test_gateway_pool_command.py](test/hummingbot/client/command/test_gateway_pool_command.py)
- [test/hummingbot/connector/gateway/test_command_utils_lp.py](test/hummingbot/connector/gateway/test_command_utils_lp.py)
- [test/hummingbot/data_feed/liquidations_feed/__init__.py](test/hummingbot/data_feed/liquidations_feed/__init__.py)
- [test/hummingbot/data_feed/liquidations_feed/binance/__init__.py](test/hummingbot/data_feed/liquidations_feed/binance/__init__.py)
- [test/hummingbot/data_feed/liquidations_feed/binance/test_binance_liquidations.py](test/hummingbot/data_feed/liquidations_feed/binance/test_binance_liquidations.py)
- [test/hummingbot/data_feed/liquidations_feed/test_liquidations_factory.py](test/hummingbot/data_feed/liquidations_feed/test_liquidations_factory.py)
- [test/hummingbot/data_feed/test_amm_gateway_data_feed.py](test/hummingbot/data_feed/test_amm_gateway_data_feed.py)
- [test/hummingbot/data_feed/test_market_data_provider.py](test/hummingbot/data_feed/test_market_data_provider.py)
- [test/hummingbot/data_feed/test_wallet_tracker_data_feed.py](test/hummingbot/data_feed/test_wallet_tracker_data_feed.py)

</details>



The `MarketDataProvider` is a central component within the Strategy V2 framework designed to multiplex and standardize market data access for controllers and executors. It abstracts the complexity of fetching data from diverse sources—including Centralized Exchange (CEX) connectors, Decentralized Exchange (DEX) connectors via Gateway, and specialized data feeds like Candles or the Rate Oracle.

## Core Functions and Implementation

The `MarketDataProvider` acts as a bridge between the high-level trading logic in `StrategyV2Base` and the underlying data sources. It is initialized with a dictionary of active connectors and manages the lifecycle of supplementary data feeds.

### Rate Source Initialization
One of the primary roles of the provider is to maintain real-time price rates for various asset pairs across different networks. It uses `initialize_rate_sources` to register pairs that require monitoring `[hummingbot/data_feed/market_data_provider.py:73-81]()`. This triggers a background task, `update_rates_task`, which fetches prices every 60 seconds (default) `[hummingbot/data_feed/market_data_provider.py:39, 81]()`.

### Multiplexing Data Sources
The provider handles two distinct types of connectors:
1.  **Trading Connectors**: These are the connectors actively managed by the strategy for order execution `[hummingbot/data_feed/market_data_provider.py:41]()`.
2.  **Non-Trading Connectors**: Instances created specifically for public data access (e.g., fetching order books from an exchange where the user has no active account). These are lazily instantiated via `_create_non_trading_connector` and managed by the provider `[hummingbot/data_feed/market_data_provider.py:45, 307-322]()`.

### Gateway Integration
For DeFi/DEX data, the provider interacts with `GatewayHttpClient` to fetch prices from various chains (e.g., Solana, Ethereum). It identifies gateway-bound requests by checking if the connector name matches known blockchain names defined in the `Chain` enum `[hummingbot/data_feed/market_data_provider.py:113-118]()`. It parallelizes these requests using `asyncio.gather` to minimize latency when monitoring multiple liquidity pools `[hummingbot/data_feed/market_data_provider.py:150]()`.

**Sources:**
- `hummingbot/data_feed/market_data_provider.py`
- `hummingbot/core/gateway/gateway_http_client.py`
- `hummingbot/connector/gateway/common_types.py`

---

## Data Flow: Market Data Request Architecture

The following diagram illustrates how a V2 Controller requests data through the `MarketDataProvider` and how the provider routes those requests to CEX connectors or the Gateway.

**V2 Market Data Flow**
```mermaid
graph TD
    subgraph "Strategy V2 Layer"
        CONT["ControllerBase"]
        STRAT["StrategyV2Base"]
    end

    subgraph "Data Abstraction Layer"
        MDP["MarketDataProvider"]
        RO["RateOracle"]
    end

    subgraph "Connector Layer"
        CEX["CEX Connector (e.g. BinanceExchange)"]
        GWC["GatewayHttpClient"]
        NON_TRADE["Non-Trading Connector Instances"]
    end

    CONT -->|get_price_by_type| MDP
    STRAT -->|initialize_candles_feed| MDP
    MDP -->|set_price| RO
    MDP -->|get_price_by_type| CEX
    MDP -->|get_price| GWC
    MDP -->|get_order_book| NON_TRADE
    GWC -->|HTTP Request| GW_API["Gateway API (Express Server)"]
```
**Sources:**
- `hummingbot/data_feed/market_data_provider.py:106-160]()`
- `hummingbot/core/gateway/gateway_http_client.py:23]()`
- `hummingbot/data_feed/market_data_provider.py:255-257]()`

---

## Key Methods and Class Entities

The `MarketDataProvider` provides a unified interface for the following operations:

| Method | Description | Implementation Details |
|:---|:---|:---|
| `initialize_candles_feed` | Registers a new OHLCV feed | Uses `CandlesFactory.get_candle` to create feed instances `[hummingbot/data_feed/market_data_provider.py:213-220]()` |
| `get_price_by_type` | Returns mid, last, best bid/ask | Proxies the call to the underlying `ConnectorBase` or `Gateway` `[hummingbot/data_feed/market_data_provider.py:255-257]()` |
| `get_non_trading_connector` | Provides a read-only connector | Instantiates connectors with `trading_required=False` using `get_connector_class` `[hummingbot/data_feed/market_data_provider.py:236-248, 307-322]()` |
| `get_order_book` | Fetches real-time L2 data | Direct access via `connector.get_order_book(trading_pair)` `[hummingbot/data_feed/market_data_provider.py:250-253]()` |
| `update_rates_task` | Background loop for rates | Aggregates prices into the `RateOracle` singleton using `set_price` `[hummingbot/data_feed/market_data_provider.py:96-160]()` |

**Sources:**
- `hummingbot/data_feed/market_data_provider.py`
- `hummingbot/connector/connector_base.py`
- `hummingbot/client/config/config_helpers.py`

---

## Code Entity Relationship Diagram

This diagram maps the `MarketDataProvider` class to the other major components it interacts with during a typical Strategy V2 execution cycle.

**MarketDataProvider Entity Relationships**
```mermaid
classDiagram
    class MarketDataProvider {
        +Dict connectors
        +Dict candles_feeds
        +initialize_rate_sources(connector_pairs)
        +get_price_by_type(connector, pair, price_type)
        +initialize_candles_feed(config)
        +get_non_trading_connector(connector_name)
    }

    class StrategyV2Base {
        +MarketDataProvider market_data_provider
    }

    class ControllerBase {
        +MarketDataProvider market_data_provider
    }

    class RateOracle {
        +set_price(connector, pair, price)
        +get_instance()$
    }

    class CandlesFactory {
        +get_candle(config)$
    }

    class GatewayHttpClient {
        +get_price(network, base, quote, amount, side)
        +get_instance()$
    }

    StrategyV2Base *-- MarketDataProvider : "owns"
    ControllerBase o-- MarketDataProvider : "queries"
    MarketDataProvider --> RateOracle : "updates"
    MarketDataProvider ..> CandlesFactory : "uses to create feeds"
    MarketDataProvider --> GatewayHttpClient : "fetches DEX prices"
```
**Sources:**
- `hummingbot/data_feed/market_data_provider.py:28-48]()`
- `hummingbot/core/rate_oracle/rate_oracle.py:20]()`
- `hummingbot/data_feed/candles_feed/candles_factory.py:22]()`

---

## Candle Feed Initialization and Management

The `MarketDataProvider` manages OHLCV data via `CandlesConfig` objects. When `initialize_candles_feed` is called, the provider:
1.  Generates a unique key based on the connector, trading pair, and interval `[hummingbot/data_feed/market_data_provider.py:217]()`.
2.  Checks if the feed already exists in the `candles_feeds` dictionary to avoid duplicate WebSocket connections.
3.  Uses the `CandlesFactory` to instantiate the correct exchange-specific candle class `[hummingbot/data_feed/market_data_provider.py:218]()`.
4.  Starts the feed's network connection by calling `candle_feed.start()` and stores it `[hummingbot/data_feed/market_data_provider.py:220]()`.

When the strategy stops, the `stop()` method ensures all managed candle feeds and background rate tasks are cancelled, and non-trading connectors are stopped via `connector.stop_network()` `[hummingbot/data_feed/market_data_provider.py:50-62]()`.

**Sources:**
- `hummingbot/data_feed/market_data_provider.py`
- `hummingbot/data_feed/candles_feed/candles_factory.py`
- `hummingbot/core/network_base.py`

---

# Page: V2 Backtesting

# V2 Backtesting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/strategy_v2/backtesting/backtesting_data_provider.py](hummingbot/strategy_v2/backtesting/backtesting_data_provider.py)
- [hummingbot/strategy_v2/backtesting/backtesting_engine_base.py](hummingbot/strategy_v2/backtesting/backtesting_engine_base.py)
- [hummingbot/strategy_v2/backtesting/backtesting_result.py](hummingbot/strategy_v2/backtesting/backtesting_result.py)
- [hummingbot/strategy_v2/backtesting/executor_simulator_base.py](hummingbot/strategy_v2/backtesting/executor_simulator_base.py)
- [hummingbot/strategy_v2/backtesting/executors_simulator/__init__.py](hummingbot/strategy_v2/backtesting/executors_simulator/__init__.py)
- [hummingbot/strategy_v2/backtesting/executors_simulator/dca_executor_simulator.py](hummingbot/strategy_v2/backtesting/executors_simulator/dca_executor_simulator.py)
- [hummingbot/strategy_v2/backtesting/executors_simulator/grid_executor_simulator.py](hummingbot/strategy_v2/backtesting/executors_simulator/grid_executor_simulator.py)
- [hummingbot/strategy_v2/backtesting/executors_simulator/position_executor_simulator.py](hummingbot/strategy_v2/backtesting/executors_simulator/position_executor_simulator.py)
- [scripts/backtest_bollinger_v2.py](scripts/backtest_bollinger_v2.py)
- [scripts/backtest_grid_strike.py](scripts/backtest_grid_strike.py)
- [scripts/backtest_pmm_mister.py](scripts/backtest_pmm_mister.py)

</details>



The Strategy V2 backtesting framework allows developers to simulate the performance of controllers and executors against historical OHLCV candle data. Unlike V1 backtesting, which relies on a simulated exchange connector (`PaperTradeExchange`), V2 backtesting uses a specialized engine that replays historical data through the same logic used in live trading, bypassing the need for a live exchange connection or real-time event loops.

### Purpose and Scope
The framework is designed to validate the decision-making logic of a `ControllerBase` and the execution accuracy of various `Executor` types. It provides a high-fidelity simulation of triple-barrier logic (Stop Loss, Take Profit, and Time Limit) and complex execution patterns like DCA and Grids.

## System Architecture

The backtesting system bridges the gap between high-level strategy configurations and low-level historical data. It uses a `BacktestingEngineBase` to orchestrate the simulation, a `BacktestingDataProvider` to fetch and serve historical candles, and specialized simulators for each executor type.

### Code Entity Mapping
The following diagram shows how natural language concepts in backtesting map to specific classes and components in the codebase.

**Backtesting Component Map**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Backtest Orchestrator"]
        B["Historical Data Source"]
        C["Trade Execution Logic"]
        D["PnL & Analysis"]
    end

    subgraph "CodeEntitySpace"
        A1["BacktestingEngineBase"]
        B1["BacktestingDataProvider"]
        B2["CandlesFactory"]
        C1["PositionExecutorSimulator"]
        C2["DCAExecutorSimulator"]
        C3["GridExecutorSimulator"]
        D1["BacktestingResult"]
        D2["BacktestPositionHold"]
    end

    A --- A1
    B --- B1
    B --- B2
    C --- C1
    C --- C2
    C --- C3
    D --- D1
    D --- D2
```
**Sources:** [hummingbot/strategy_v2/backtesting/backtesting_engine_base.py:153-156](), [hummingbot/strategy_v2/backtesting/backtesting_data_provider.py:21-30](), [hummingbot/strategy_v2/backtesting/backtesting_result.py:13-23]()

## Core Components

### Backtesting Engine
The `BacktestingEngineBase` is the primary entry point for running simulations. It is responsible for loading controller configurations from YAML or dictionaries, initializing the data provider, and executing the main simulation loop. 

During the simulation, the engine:
1. Replays candle data via the `BacktestingDataProvider` [hummingbot/strategy_v2/backtesting/backtesting_data_provider.py:21-21]().
2. Intercepts `CreateExecutorAction` and `StopExecutorAction` emitted by the controller [hummingbot/strategy_v2/backtesting/backtesting_engine_base.py:32-32]().
3. Uses simulator classes to determine the outcome of each executor based on price movements within the candle data.
4. Tracks cumulative performance using `BacktestPositionHold` to handle netting of buy and sell volumes [hummingbot/strategy_v2/backtesting/backtesting_engine_base.py:37-42]().

For details, see [Backtesting Engine](#8.1).

### Backtesting Data Provider
The `BacktestingDataProvider` extends the standard `MarketDataProvider` to work with historical data [hummingbot/strategy_v2/backtesting/backtesting_data_provider.py:21-21](). It uses the `CandlesFactory` to fetch historical OHLCV data for the specified backtesting range [hummingbot/strategy_v2/backtesting/backtesting_data_provider.py:101-109](). It also simulates exchange metadata like trading rules (min order size, price increments) to ensure realistic order quantization [hummingbot/strategy_v2/backtesting/backtesting_data_provider.py:137-160]().

**Sources:** [hummingbot/strategy_v2/backtesting/backtesting_data_provider.py:79-113]()

### Executor Simulators
Executor simulators are specialized classes that replicate the behavior of V2 executors (like `PositionExecutor` or `DCAExecutor`) without requiring a live order tracker. They take a `pd.DataFrame` of OHLCV data and a configuration object, then return an `ExecutorSimulation` containing the resulting PnL, fill timestamps, and the reason for closing (e.g., `CloseType.STOP_LOSS`) [hummingbot/strategy_v2/backtesting/executor_simulator_base.py:16-19]().

For details, see [Executor Simulators](#8.2).

## Simulation Flow

The following diagram illustrates the sequence of events during a backtest run, showing the relationship between the engine and the controller actions.

**Backtesting Execution Flow**
```mermaid
sequenceDiagram
    participant S as "BacktestScript"
    participant E as "BacktestingEngineBase"
    participant D as "BacktestingDataProvider"
    participant C as "ControllerBase"
    participant Sim as "ExecutorSimulatorBase"

    S->>E: "run_backtesting(config, start, end)"
    E->>D: "update_backtesting_time(start, end)"
    E->>D: "initialize_candles_feed(config)"
    E->>C: "update_processed_data(candles)"
    
    loop "Every Candle"
        E->>C: "determine_actions()"
        C-->>E: "List[ExecutorAction]"
        alt "CreateExecutorAction"
            E->>Sim: "simulate(executor_config, df)"
            Sim-->>E: "ExecutorSimulation"
        end
    end
    
    E->>E: "accumulate_results(BacktestPositionHold)"
    E-->>S: "BacktestingResult"
```
**Sources:** [hummingbot/strategy_v2/backtesting/backtesting_engine_base.py:153-156](), [scripts/backtest_pmm_mister.py:74-78](), [hummingbot/strategy_v2/backtesting/executor_simulator_base.py:94-100]()

## Analysis and Visualization

Once a simulation is complete, the results are wrapped in a `BacktestingResult` object [hummingbot/strategy_v2/backtesting/backtesting_result.py:13-13](). This class provides several helpers for technical analysis:

| Helper Method | Description |
| :--- | :--- |
| `get_results_summary()` | Returns a string with Net PnL, Sharpe Ratio, Max Drawdown, and Accuracy [hummingbot/strategy_v2/backtesting/backtesting_result.py:29-67](). |
| `executors_df` | A property that converts all simulated executor outcomes into a pandas DataFrame [hummingbot/strategy_v2/backtesting/backtesting_result.py:73-77](). |
| `get_backtesting_figure()` | Generates a multi-row Plotly chart showing price, executor markers, cumulative PnL, and position size [hummingbot/strategy_v2/backtesting/backtesting_result.py:83-103](). |

## Usage Examples
Hummingbot provides several scripts to demonstrate how to run V2 backtests for different controller types:
* **Market Making:** `scripts/backtest_pmm_mister.py` [scripts/backtest_pmm_mister.py:1-8]()
* **Grid Trading:** `scripts/backtest_grid_strike.py` [scripts/backtest_grid_strike.py:1-8]()
* **Directional Trading:** `scripts/backtest_bollinger_v2.py` [scripts/backtest_bollinger_v2.py:1-8]()

**Sources:** [hummingbot/strategy_v2/backtesting/backtesting_result.py:13-111](), [scripts/backtest_pmm_mister.py:126-136]()

---

# Page: Backtesting Engine

# Backtesting Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/strategy_v2/backtesting/backtesting_data_provider.py](hummingbot/strategy_v2/backtesting/backtesting_data_provider.py)
- [hummingbot/strategy_v2/backtesting/backtesting_engine_base.py](hummingbot/strategy_v2/backtesting/backtesting_engine_base.py)
- [hummingbot/strategy_v2/backtesting/backtesting_result.py](hummingbot/strategy_v2/backtesting/backtesting_result.py)
- [hummingbot/strategy_v2/backtesting/executor_simulator_base.py](hummingbot/strategy_v2/backtesting/executor_simulator_base.py)
- [hummingbot/strategy_v2/backtesting/executors_simulator/__init__.py](hummingbot/strategy_v2/backtesting/executors_simulator/__init__.py)
- [hummingbot/strategy_v2/backtesting/executors_simulator/dca_executor_simulator.py](hummingbot/strategy_v2/backtesting/executors_simulator/dca_executor_simulator.py)
- [hummingbot/strategy_v2/backtesting/executors_simulator/grid_executor_simulator.py](hummingbot/strategy_v2/backtesting/executors_simulator/grid_executor_simulator.py)
- [hummingbot/strategy_v2/backtesting/executors_simulator/position_executor_simulator.py](hummingbot/strategy_v2/backtesting/executors_simulator/position_executor_simulator.py)
- [scripts/backtest_bollinger_v2.py](scripts/backtest_bollinger_v2.py)
- [scripts/backtest_grid_strike.py](scripts/backtest_grid_strike.py)
- [scripts/backtest_pmm_mister.py](scripts/backtest_pmm_mister.py)

</details>



The Backtesting Engine provides a simulation environment for Strategy V2 controllers and executors. It allows users to validate trading logic against historical OHLCV data without requiring a live exchange connection or real funds. The engine operates by replaying candle data through a `BacktestingDataProvider` and simulating executor behavior using specialized simulator classes that implement triple-barrier logic and fill price estimation.

## Core Components

The backtesting framework is centered around the `BacktestingEngineBase` class, which orchestrates the data flow between the controller and the simulators.

### BacktestingEngineBase
This is the primary entry point for running backtests. It manages the lifecycle of the simulation, including loading configurations, fetching historical data, and aggregating results.

*   **Controller Loading**: It can load controller configurations from YAML files or dictionaries using `get_controller_config_instance_from_yml` and `get_controller_config_instance_from_dict` [[hummingbot/strategy_v2/backtesting/backtesting_engine_base.py:136-141]]().
*   **Data Replay**: It uses `BacktestingDataProvider` to provide a simulated market environment.
*   **Action Dispatching**: The engine processes `CreateExecutorAction` and `StopExecutorAction` generated by the controller [[hummingbot/strategy_v2/backtesting/backtesting_engine_base.py:32]]().
*   **Simulator Mapping**: It maintains instances of various simulators (`PositionExecutorSimulator`, `DCAExecutorSimulator`, `GridExecutorSimulator`, and `OrderExecutorSimulator`) to handle different executor types [[hummingbot/strategy_v2/backtesting/backtesting_engine_base.py:121-124]]().

### BacktestingDataProvider
A specialized version of `MarketDataProvider` designed for historical data. It manages the `_time` state of the backtest and provides candles to the controller and simulators [[hummingbot/strategy_v2/backtesting/backtesting_data_provider.py:21-33]]().

*   **Candle Fetching**: Downloads historical data via `CandlesFactory` based on the specified start and end times [[hummingbot/strategy_v2/backtesting/backtesting_data_provider.py:101-109]]().
*   **Time Management**: Updates the current simulation time via `update_backtesting_time` [[hummingbot/strategy_v2/backtesting/backtesting_data_provider.py:79-82]]().
*   **Price Mocking**: Returns prices from historical candles to simulate `get_price_by_type` calls [[hummingbot/strategy_v2/backtesting/backtesting_data_provider.py:127-135]]().

### BacktestPositionHold
This class tracks the net position accumulated during a backtest, mirroring the `PositionHold` logic used in the live `ExecutorOrchestrator`. It nets out buys and sells of the same asset to calculate realized and unrealized PnL [[hummingbot/strategy_v2/backtesting/backtesting_engine_base.py:37-42]]().

*   **Incremental Processing**: The `_process_order` method realizes PnL when reducing a position and updates the average entry price when adding to it [[hummingbot/strategy_v2/backtesting/backtesting_engine_base.py:64-92]]().
*   **PnL Calculation**: Unrealized PnL is calculated based on the `mid_price` and `avg_entry_price` [[hummingbot/strategy_v2/backtesting/backtesting_engine_base.py:133-138]]().

## System Data Flow

The following diagram illustrates how the `BacktestingEngineBase` orchestrates the flow of data from historical sources through the controller and into the simulators.

**Backtesting Data Orchestration**
```mermaid
graph TD
    subgraph "Data_Source"
        CANDLES["Historical OHLCV Data"]
    end

    subgraph "Engine_Core"
        BE["BacktestingEngineBase"]
        BDP["BacktestingDataProvider"]
        BPH["BacktestPositionHold"]
    end

    subgraph "Strategy_Logic"
        CTRL["ControllerBase"]
        ACTIONS["Executor Actions Queue"]
    end

    subgraph "Simulators"
        PES["PositionExecutorSimulator"]
        DES["DCAExecutorSimulator"]
        GES["GridExecutorSimulator"]
        OES["OrderExecutorSimulator"]
    end

    CANDLES -->|Historical Feed| BDP
    BDP -->|Market Data| BE
    BE -->|Update Tick| CTRL
    CTRL -->|Create/Stop Action| ACTIONS
    ACTIONS -->|Dispatch| BE
    BE -->|Config + Data| PES
    BE -->|Config + Data| DES
    BE -->|Config + Data| GES
    BE -->|Config + Data| OES
    PES & DES & GES & OES -->|ExecutorSimulation| BE
    BE -->|Filled Position| BPH
    BPH -->|PnL Calculation| BE
```
Sources: `hummingbot/strategy_v2/backtesting/backtesting_engine_base.py:114-125`(), `hummingbot/strategy_v2/backtesting/backtesting_data_provider.py:21-33`()

## Executor Simulation Logic

Each executor type has a corresponding simulator that inherits from `ExecutorSimulatorBase`. These simulators take a slice of historical data (a `pd.DataFrame`) and the executor's configuration to determine fill timestamps and exit conditions.

### PositionExecutorSimulator
Simulates standard triple-barrier positions (Take Profit, Stop Loss, Time Limit, Trailing Stop).
*   **Entry Logic**: Checks if price crosses the `entry_price` for limit orders or uses the first available timestamp for market orders [[hummingbot/strategy_v2/backtesting/executors_simulator/position_executor_simulator.py:11-15]]().
*   **PnL Calculation**: Calculates cumulative returns using the percentage change of the 'close' column, adjusted by `trade_cost` [[hummingbot/strategy_v2/backtesting/executors_simulator/position_executor_simulator.py:43-45]]().
*   **Barrier Detection**: Identifies the earliest timestamp where `net_pnl_pct` hits the TP/SL barriers or the `time_limit` is reached [[hummingbot/strategy_v2/backtesting/executors_simulator/position_executor_simulator.py:58-66]]().

### DCAExecutorSimulator
Handles multiple entry levels. It iterates through the configured prices and amounts, checking if the market reaches subsequent levels before a global exit condition is met [[hummingbot/strategy_v2/backtesting/executors_simulator/dca_executor_simulator.py:41-50]]().
*   **Break-Even Calculation**: Dynamically calculates the break-even price as levels are added [[hummingbot/strategy_v2/backtesting/executors_simulator/dca_executor_simulator.py:15-18]]().

### GridExecutorSimulator
Simulates a grid of orders. It generates `GridLevel` objects and tracks multiple active limit orders simultaneously, recycling levels when take-profit targets are hit [[hummingbot/strategy_v2/backtesting/executors_simulator/grid_executor_simulator.py:120-136]]().
*   **Grid Generation**: Mirrors the live `GridExecutor` logic to generate levels based on start/end price and budget [[hummingbot/strategy_v2/backtesting/executors_simulator/grid_executor_simulator.py:35-118]]().

## Result Accumulation and Analysis

The engine returns a `BacktestingResult` object which encapsulates the simulation output for analysis and visualization.

**Entity Association: Result Processing**
```mermaid
classDiagram
    class BacktestingEngineBase {
        +run_backtesting()
        -handle_actions()
    }
    class BacktestingResult {
        +processed_data: pd.DataFrame
        +executors: List[ExecutorInfo]
        +position_holds: List[BacktestPositionHold]
        +get_results_summary()
        +get_backtesting_figure()
    }
    class ExecutorSimulation {
        +config: ExecutorConfig
        +executor_simulation: pd.DataFrame
        +close_type: CloseType
        +get_executor_info_at_timestamp()
    }
    class BacktestPositionHold {
        +buy_amount_base: Decimal
        +sell_amount_base: Decimal
        +get_position_summary()
    }

    BacktestingEngineBase ..> BacktestingResult : creates
    BacktestingResult "1" *-- "many" ExecutorSimulation : contains
    BacktestingResult "1" *-- "many" BacktestPositionHold : contains
```
Sources: `hummingbot/strategy_v2/backtesting/backtesting_result.py:13-23`(), `hummingbot/strategy_v2/backtesting/executor_simulator_base.py:16-20`(), `hummingbot/strategy_v2/backtesting/backtesting_engine_base.py:37-42`()

### Key Metrics and Visualization
The `BacktestingResult` class provides several helpers:
1.  **Summary Statistics**: Calculates Net PnL, Max Drawdown, Sharpe Ratio, and Profit Factor [[hummingbot/strategy_v2/backtesting/backtesting_result.py:29-41]]().
2.  **Close Type Analysis**: Breaks down how executors were closed (e.g., TP, SL, Time Limit, Trailing Stop, Position Hold) [[hummingbot/strategy_v2/backtesting/backtesting_result.py:48-53]]().
3.  **Plotting**: Uses Plotly to generate a multi-row chart showing price action (candlesticks), executor entry/exit markers, cumulative PnL, and position size over time [[hummingbot/strategy_v2/backtesting/backtesting_result.py:83-132]]().

## Usage in Scripts
Backtesting is typically executed via standalone scripts located in the `scripts/` directory. These scripts:
1.  Build a `ControllerConfig` [[scripts/backtest_pmm_mister.py:31-60]]().
2.  Instantiate `BacktestingEngineBase` [[scripts/backtest_pmm_mister.py:70]]().
3.  Call `run_backtesting` with a specific date range and resolution [[scripts/backtest_pmm_mister.py:74-78]]().
4.  Pass the raw results to `BacktestingResult` for reporting [[scripts/backtest_pmm_mister.py:110]]().

Example scripts include:
*   `scripts/backtest_pmm_mister.py`: Market making with position hold logic [[scripts/backtest_pmm_mister.py:1-8]]().
*   `scripts/backtest_grid_strike.py`: Grid trading simulation [[scripts/backtest_grid_strike.py:1-8]]().
*   `scripts/backtest_bollinger_v2.py`: Directional trading based on Bollinger Bands [[scripts/backtest_bollinger_v2.py:1-8]]().

Sources: `hummingbot/strategy_v2/backtesting/backtesting_engine_base.py`(), `hummingbot/strategy_v2/backtesting/backtesting_data_provider.py`(), `hummingbot/strategy_v2/backtesting/executors_simulator/position_executor_simulator.py`(), `hummingbot/strategy_v2/backtesting/backtesting_result.py`()

---

# Page: Executor Simulators

# Executor Simulators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hummingbot/strategy_v2/backtesting/backtesting_data_provider.py](hummingbot/strategy_v2/backtesting/backtesting_data_provider.py)
- [hummingbot/strategy_v2/backtesting/backtesting_engine_base.py](hummingbot/strategy_v2/backtesting/backtesting_engine_base.py)
- [hummingbot/strategy_v2/backtesting/backtesting_result.py](hummingbot/strategy_v2/backtesting/backtesting_result.py)
- [hummingbot/strategy_v2/backtesting/executor_simulator_base.py](hummingbot/strategy_v2/backtesting/executor_simulator_base.py)
- [hummingbot/strategy_v2/backtesting/executors_simulator/__init__.py](hummingbot/strategy_v2/backtesting/executors_simulator/__init__.py)
- [hummingbot/strategy_v2/backtesting/executors_simulator/dca_executor_simulator.py](hummingbot/strategy_v2/backtesting/executors_simulator/dca_executor_simulator.py)
- [hummingbot/strategy_v2/backtesting/executors_simulator/grid_executor_simulator.py](hummingbot/strategy_v2/backtesting/executors_simulator/grid_executor_simulator.py)
- [hummingbot/strategy_v2/backtesting/executors_simulator/position_executor_simulator.py](hummingbot/strategy_v2/backtesting/executors_simulator/position_executor_simulator.py)
- [scripts/backtest_bollinger_v2.py](scripts/backtest_bollinger_v2.py)
- [scripts/backtest_grid_strike.py](scripts/backtest_grid_strike.py)
- [scripts/backtest_pmm_mister.py](scripts/backtest_pmm_mister.py)
- [test/hummingbot/strategy_v2/executors/arbitrage_executor/test_arbitrage_executor.py](test/hummingbot/strategy_v2/executors/arbitrage_executor/test_arbitrage_executor.py)
- [test/hummingbot/strategy_v2/executors/dca_executor/test_dca_executor.py](test/hummingbot/strategy_v2/executors/dca_executor/test_dca_executor.py)
- [test/hummingbot/strategy_v2/executors/grid_executor/test_grid_executor.py](test/hummingbot/strategy_v2/executors/grid_executor/test_grid_executor.py)
- [test/hummingbot/strategy_v2/executors/position_executor/test_data_types.py](test/hummingbot/strategy_v2/executors/position_executor/test_data_types.py)
- [test/hummingbot/strategy_v2/executors/position_executor/test_position_executor.py](test/hummingbot/strategy_v2/executors/position_executor/test_position_executor.py)
- [test/hummingbot/strategy_v2/executors/test_executor_base.py](test/hummingbot/strategy_v2/executors/test_executor_base.py)
- [test/hummingbot/strategy_v2/executors/twap_executor/test_twap_executor.py](test/hummingbot/strategy_v2/executors/twap_executor/test_twap_executor.py)
- [test/hummingbot/strategy_v2/executors/xemm_executor/test_xemm_executor.py](test/hummingbot/strategy_v2/executors/xemm_executor/test_xemm_executor.py)

</details>



Executor Simulators are specialized classes designed to simulate the behavior of Strategy V2 executors against historical OHLCV (candle) data. They allow for high-fidelity backtesting by replaying execution logic—including limit order fills, triple-barrier conditions (Take Profit, Stop Loss, Time Limit), and trailing stops—without requiring a live exchange connection.

The simulators operate by processing a `pd.DataFrame` of market data and producing an `ExecutorSimulation` result, which includes a step-by-step breakdown of PnL, fees, and filled amounts [hummingbot/strategy_v2/backtesting/executor_simulator_base.py:16-20]().

## System Architecture

The simulators are orchestrated by the `BacktestingEngineBase`, which selects the appropriate simulator based on the executor configuration type [hummingbot/strategy_v2/backtesting/backtesting_engine_base.py:117-124]().

### Code Entity Map

The following diagram maps the natural language concepts of backtesting to their specific code implementations.

Title: Executor Simulation Entity Mapping
```mermaid
graph TD
    subgraph "Logic_Layer"
        A["BacktestingEngineBase"] -- "dispatches" --> B["ExecutorSimulatorBase"]
        B -- "specializes_into" --> C["PositionExecutorSimulator"]
        B -- "specializes_into" --> D["DCAExecutorSimulator"]
        B -- "specializes_into" --> E["GridExecutorSimulator"]
        B -- "specializes_into" --> F["OrderExecutorSimulator"]
    end

    subgraph "Data_Entities"
        G["OHLCV_DataFrame"] -- "input_to" --> B
        H["ExecutorConfigBase"] -- "defines_logic" --> B
        B -- "produces" --> I["ExecutorSimulation"]
        I -- "contains" --> J["ExecutorInfo"]
    end
```
Sources: [hummingbot/strategy_v2/backtesting/backtesting_engine_base.py:114-125](), [hummingbot/strategy_v2/backtesting/executor_simulator_base.py:94-101](), [hummingbot/strategy_v2/backtesting/executor_simulator_base.py:17](), [hummingbot/strategy_v2/backtesting/executor_simulator_base.py:41-56]()

## Core Simulator Classes

### 1. PositionExecutorSimulator
Simulates a single position managed by triple-barrier logic. It determines the entry timestamp based on whether the order type is `LIMIT` or `MARKET` [hummingbot/strategy_v2/backtesting/executors_simulator/position_executor_simulator.py:11-15]().

**Key Logic:**
*   **Entry:** For limit orders, entry occurs when price crosses the `entry_price`. For market orders, entry occurs at the first available candle [hummingbot/strategy_v2/backtesting/executors_simulator/position_executor_simulator.py:11-15]().
*   **PnL Calculation:** Uses `pct_change()` on the close price and applies `side_multiplier` and `trade_cost` (fees) [hummingbot/strategy_v2/backtesting/executors_simulator/position_executor_simulator.py:44-46]().
*   **Barrier Detection:** Scans the dataframe for the earliest occurrence of `take_profit`, `stop_loss`, `trailing_stop`, or `time_limit` [hummingbot/strategy_v2/backtesting/executors_simulator/position_executor_simulator.py:58-66]().

Sources: [hummingbot/strategy_v2/backtesting/executors_simulator/position_executor_simulator.py:9-88]()

### 2. DCAExecutorSimulator
Simulates Dollar Cost Averaging (DCA) strategies where multiple entry orders (stages) are placed. It calculates a dynamic break-even price as new levels are filled [hummingbot/strategy_v2/backtesting/executors_simulator/dca_executor_simulator.py:15-18]().

**Simulation Flow:**
1.  Iterates through configured price levels [hummingbot/strategy_v2/backtesting/executors_simulator/dca_executor_simulator.py:41]().
2.  Determines the fill time for each level based on price action [hummingbot/strategy_v2/backtesting/executors_simulator/dca_executor_simulator.py:47-48]().
3.  Applies the global Stop Loss only after the final order is filled, or handles Take Profit based on the current aggregate break-even price [hummingbot/strategy_v2/backtesting/executors_simulator/dca_executor_simulator.py:79-87]().
4.  **Note:** Currently, `DCAMode.TAKER` is not supported in the simulator [hummingbot/strategy_v2/backtesting/executors_simulator/dca_executor_simulator.py:21-22]().

Sources: [hummingbot/strategy_v2/backtesting/executors_simulator/dca_executor_simulator.py:12-120]()

### 3. GridExecutorSimulator
Simulates grid trading logic, including level management and potentially recycling levels.

**Key Features:**
*   **Grid Initialization:** Sets up the grid based on `GridExecutorConfig` parameters such as `start_price`, `end_price`, and `total_amount_quote`.
*   **Logic Replication:** It mirrors the production `GridExecutor` behavior by tracking filled levels and applying `TripleBarrierConfig` to the aggregate position or individual levels depending on the specific grid implementation.
*   **Quantization:** Uses `BacktestingDataProvider` to simulate exchange-specific constraints like `min_base_amount_increment` and `min_price_increment` [hummingbot/strategy_v2/backtesting/backtesting_data_provider.py:137-159]().

Sources: [hummingbot/strategy_v2/backtesting/executors_simulator/grid_executor_simulator.py:1-10](), [hummingbot/strategy_v2/backtesting/backtesting_data_provider.py:137-159]()

### 4. OrderExecutorSimulator
Handles the simulation of basic individual orders (Limit or Market) that do not necessarily have complex triple-barrier logic attached.

**Key Logic:**
*   Determines if a limit order would have been filled by checking if the price reached the `limit_price`.
*   Calculates realized PnL and fees based on the fill price and amount.

Sources: [hummingbot/strategy_v2/backtesting/backtesting_engine_base.py:19](), [hummingbot/strategy_v2/backtesting/executor_simulator_base.py:9]()

## Data Flow and Result Generation

The simulators output an `ExecutorSimulation` object. This object provides a utility method `get_executor_info_at_timestamp` which allows the `BacktestingEngineBase` to query the state of an executor at any point during the historical replay [hummingbot/strategy_v2/backtesting/executor_simulator_base.py:29-56]().

Title: Simulation Data Flow
```mermaid
sequenceDiagram
    participant BE as BacktestingEngineBase
    participant DP as BacktestingDataProvider
    participant SIM as ExecutorSimulator
    participant RES as ExecutorSimulation

    BE->>DP: get_candles_df()
    DP-->>BE: OHLCV DataFrame
    BE->>SIM: simulate(df, config, trade_cost)
    SIM->>SIM: Calculate Fills & Barriers
    SIM-->>BE: ExecutorSimulation
    loop Every Tick
        BE->>RES: get_executor_info_at_timestamp(t)
        RES-->>BE: ExecutorInfo (PnL, Status, Fees)
    end
```
Sources: [hummingbot/strategy_v2/backtesting/backtesting_engine_base.py:120-125](), [hummingbot/strategy_v2/backtesting/executor_simulator_base.py:29-56](), [hummingbot/strategy_v2/backtesting/backtesting_data_provider.py:115-125]()

## Simulation Results Structure

The `ExecutorSimulation` class encapsulates the results of the simulation [hummingbot/strategy_v2/backtesting/executor_simulator_base.py:16-20]():

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `config` | `Union[Configs]` | The original executor configuration used for the simulation [hummingbot/strategy_v2/backtesting/executor_simulator_base.py:17](). |
| `executor_simulation` | `pd.DataFrame` | The input DataFrame augmented with columns: `net_pnl_pct`, `net_pnl_quote`, `cum_fees_quote`, and `filled_amount_quote` [hummingbot/strategy_v2/backtesting/executor_simulator_base.py:18](). |
| `close_type` | `CloseType` | The reason the simulation ended (e.g., `TAKE_PROFIT`, `STOP_LOSS`, `TIME_LIMIT`) [hummingbot/strategy_v2/backtesting/executor_simulator_base.py:19](). |

The method `get_executor_info_at_timestamp` converts a row from the augmented DataFrame into an `ExecutorInfo` object, which is the standard data structure for executor state in Strategy V2 [hummingbot/strategy_v2/backtesting/executor_simulator_base.py:29-56]().

Sources: [hummingbot/strategy_v2/backtesting/executor_simulator_base.py:16-56](), [hummingbot/strategy_v2/backtesting/executors_simulator/position_executor_simulator.py:31-35]()

---

# Page: Setup and Deployment

# Setup and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.dockerignore](.dockerignore)
- [.github/actions/install_env_and_hb/action.yml](.github/actions/install_env_and_hb/action.yml)
- [.github/workflows/workflow.yml](.github/workflows/workflow.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [clean](clean)
- [conf/.gitignore](conf/.gitignore)
- [conf/__init__.py](conf/__init__.py)
- [conf/connectors/__init__.py](conf/connectors/__init__.py)
- [conf/strategies/__init__.py](conf/strategies/__init__.py)
- [docker-compose.yml](docker-compose.yml)
- [hummingbot/VERSION](hummingbot/VERSION)
- [hummingbot/client/config/config_crypt.py](hummingbot/client/config/config_crypt.py)
- [hummingbot/client/config/config_validators.py](hummingbot/client/config/config_validators.py)
- [hummingbot/client/config/fee_overrides_config_map.py](hummingbot/client/config/fee_overrides_config_map.py)
- [hummingbot/client/platform.py](hummingbot/client/platform.py)
- [hummingbot/core/utils/estimate_fee.py](hummingbot/core/utils/estimate_fee.py)
- [hummingbot/templates/conf_fee_overrides_TEMPLATE.yml](hummingbot/templates/conf_fee_overrides_TEMPLATE.yml)
- [install](install)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [setup/environment.yml](setup/environment.yml)
- [setup/environment_dydx.yml](setup/environment_dydx.yml)
- [setup/pip_packages.txt](setup/pip_packages.txt)
- [start](start)
- [uninstall](uninstall)

</details>



This document provides a high-level guide to installing, configuring, and deploying Hummingbot. It covers the build toolchain used to compile Cython extensions, dependency management via Conda, and both source-based and Docker-based deployment workflows.

For deep technical details on the build system, see [Build System and Packaging](#9.1). For environment configuration and dependency management, see [Environment Configuration](#9.2). For Docker-specific deployment details, see [Docker Deployment](#9.3).

## Deployment Options

Hummingbot supports three primary installation types, detected by the system to determine how to load configuration and binary assets:

| Installation Type | Detection Method | Use Case |
|------------------|------------------|----------|
| **source** | Presence of `bin/` directory | Development, custom strategies, and connector development |
| **docker** | `INSTALLATION_TYPE=docker` environment variable | Production deployment and isolated environments |
| **binary** | Neither source nor docker indicators present | Pre-compiled distributions |

**Sources:** [hummingbot/client/platform.py:10-17](), [README.md:23-91](), [Dockerfile:60-60]()

## Build and Deployment Architecture

The following diagram bridges the high-level installation paths to the specific code entities responsible for the build process.

```mermaid
graph TB
    subgraph "Source Installation Path"
        INSTALL_SH["install script<br/>./install"]
        CONDA_ENV["Conda Environment<br/>setup/environment.yml"]
        COMPILE_CMD["make install<br/>Makefile:38-63"]
        SOURCE_READY["Entry Point<br/>bin/hummingbot_quickstart.py"]
    end
    
    subgraph "Docker Installation Path"
        DOCKER_COMPOSE["docker-compose.yml"]
        DOCKERFILE["Dockerfile<br/>Lines 1-82"]
        BUILDER_STAGE["builder Stage<br/>Lines 2-40"]
        RELEASE_STAGE["release Stage<br/>Lines 42-82"]
        DOCKER_RUN["make deploy<br/>Makefile:77-80"]
    end
    
    subgraph "Core Build Entities"
        SETUP_PY["setup.py<br/>Main Build Logic"]
        BUILD_EXT["BuildExt Class<br/>setup.py:17-21"]
        CYTHON_SOURCES["Cython Files<br/>hummingbot/**/*.pyx"]
        PIP_PACKAGES["pip_packages.txt<br/>setup/pip_packages.txt"]
    end
    
    INSTALL_SH --> CONDA_ENV
    CONDA_ENV --> COMPILE_CMD
    COMPILE_CMD --> SETUP_PY
    SETUP_PY --> BUILD_EXT
    BUILD_EXT --> CYTHON_SOURCES
    CYTHON_SOURCES --> SOURCE_READY
    
    DOCKER_COMPOSE --> DOCKERFILE
    DOCKERFILE --> BUILDER_STAGE
    BUILDER_STAGE --> SETUP_PY
    BUILDER_STAGE --> PIP_PACKAGES
    BUILDER_STAGE --> RELEASE_STAGE
    RELEASE_STAGE --> DOCKER_RUN
```

**Deployment Architecture**
This diagram illustrates the two primary installation paths. Source installations rely on local scripts and the `Makefile`, while Docker builds use a multi-stage `Dockerfile`. Both converge on `setup.py` for Cython compilation.

**Sources:** [setup.py:1-174](), [install:1-78](), [Dockerfile:1-82](), [Makefile:38-80]()

## Installation Workflows

### Source Installation Workflow

The source installation process is managed by the `install` script and the `Makefile`. It handles Conda environment creation, platform-specific dependency checks, and Cython compilation.

```mermaid
sequenceDiagram
    participant User
    participant Makefile
    participant InstallScript as install script
    participant Conda
    participant SetupPy as setup.py
    
    User->>Makefile: make install
    Makefile->>InstallScript: ./install
    InstallScript->>Conda: conda env create/update<br/>setup/environment.yml
    Conda-->>InstallScript: Env ready
    InstallScript->>Conda: conda develop .
    InstallScript->>InstallScript: pip install -r setup/pip_packages.txt
    
    alt Linux Platform
        InstallScript->>InstallScript: apt-get install build-essential
    end
    
    Makefile->>SetupPy: python setup.py build_ext --inplace
    SetupPy->>SetupPy: Cythonize hummingbot/**/*.pyx
    SetupPy-->>User: Installation complete
```

**Source Installation Sequence**
The sequence shows how `make install` triggers the `install` script to set up the Conda environment and then uses `setup.py` to compile performance-critical Cython modules using the `build_ext` command [setup.py:136-137]().

**Sources:** [install:1-78](), [Makefile:38-63](), [setup.py:117-148]()

### Docker Deployment Workflow

Hummingbot provides a multi-stage `Dockerfile` to separate the build environment from the runtime environment, ensuring a smaller final image.

| Stage | Purpose | Key Operations |
|-------|---------|----------------|
| **builder** | Compilation | Installs system deps (`gcc`, `g++`), creates Conda env, and runs `setup.py build_ext` [Dockerfile:2-40]() |
| **release** | Runtime | Copies artifacts from builder, sets up mount points for `/conf`, `/logs`, `/data`, and `/scripts` [Dockerfile:42-82]() |

The `Makefile` includes a `setup` target to configure the `.compose.env` file, allowing users to choose whether to include the Gateway DEX middleware [Makefile:67-75]().

**Sources:** [Dockerfile:1-82](), [Makefile:67-80](), [README.md:33-78]()

## Key Build and Config Components

### setup.py and Build System
The `setup.py` file is the heart of the build system. It defines the `BuildExt` class to customize compilation flags (e.g., removing `-Wstrict-prototypes` for C++ compatibility) [setup.py:17-21](), manages package discovery [setup.py:27-35](), and configures Cython compilation parameters such as C++ language level and parallel threading based on `os.cpu_count()` [setup.py:25-25](), [setup.py:109-116]().

For details, see [Build System and Packaging](#9.1).

### Environment and Dependencies
Hummingbot uses Conda for dependency management. The primary environment is defined in `setup/environment.yml` [setup/environment.yml:1-71](). A specialized variant for dYdX is available in `setup/environment_dydx.yml`. Packages like `aiomqtt` and `injective-py` are installed via `pip` within the Conda environment [setup/environment.yml:66-72]().

For details, see [Environment Configuration](#9.2).

### Fee Overrides Template
The configuration system includes a template for overriding default exchange fees. The `hummingbot/templates/conf_fee_overrides_TEMPLATE.yml` file provides examples for setting maker/taker fees (e.g., `binance_maker_percent_fee`) and fixed fees for supported exchanges [hummingbot/templates/conf_fee_overrides_TEMPLATE.yml:19-22]().

**Sources:** [setup.py:1-174](), [setup/environment.yml:1-71](), [hummingbot/templates/conf_fee_overrides_TEMPLATE.yml:1-141]()

## Startup and Entry Points

The primary entry point for the application is `bin/hummingbot_quickstart.py`.

*   **Source:** Run via `make run` [Makefile:64-65]().
*   **Docker:** Executed as the default `CMD` in the Dockerfile, with error logging redirected to `./logs/errors.log` [Dockerfile:81-81]().

The application version is tracked in `hummingbot/VERSION` [hummingbot/VERSION:1-1]().

**Sources:** [Makefile:64-65](), [Dockerfile:81-81](), [hummingbot/VERSION:1-1]()

---

# Page: Build System and Packaging

# Build System and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.dockerignore](.dockerignore)
- [.github/actions/install_env_and_hb/action.yml](.github/actions/install_env_and_hb/action.yml)
- [.github/workflows/workflow.yml](.github/workflows/workflow.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [clean](clean)
- [conf/.gitignore](conf/.gitignore)
- [conf/__init__.py](conf/__init__.py)
- [conf/connectors/__init__.py](conf/connectors/__init__.py)
- [conf/strategies/__init__.py](conf/strategies/__init__.py)
- [docker-compose.yml](docker-compose.yml)
- [hummingbot/VERSION](hummingbot/VERSION)
- [hummingbot/client/config/config_crypt.py](hummingbot/client/config/config_crypt.py)
- [hummingbot/client/config/config_validators.py](hummingbot/client/config/config_validators.py)
- [hummingbot/client/config/fee_overrides_config_map.py](hummingbot/client/config/fee_overrides_config_map.py)
- [hummingbot/client/platform.py](hummingbot/client/platform.py)
- [hummingbot/core/utils/estimate_fee.py](hummingbot/core/utils/estimate_fee.py)
- [hummingbot/templates/conf_fee_overrides_TEMPLATE.yml](hummingbot/templates/conf_fee_overrides_TEMPLATE.yml)
- [install](install)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [setup/environment.yml](setup/environment.yml)
- [setup/environment_dydx.yml](setup/environment_dydx.yml)
- [setup/pip_packages.txt](setup/pip_packages.txt)
- [start](start)
- [uninstall](uninstall)

</details>



This page documents how Hummingbot is built, packaged, and installed from source. It covers `setup.py` (Python packaging and Cython compilation), the `Makefile` (top-level build orchestration), and the fee-override template that ships as package data. For environment setup (Conda, pip packages), see [Environment Configuration](#9.2). For Docker deployment details, see [Docker Deployment](#9.3). For the CI/CD pipeline, see [CI/CD and Testing](#10.2).

---

## Version Management

The canonical version string is stored in two places that must stay in sync:

| Location | Role |
|---|---|
| `hummingbot/VERSION` | Runtime version file; read by the application at startup |
| `setup.py` `version` variable | Version embedded into the installed Python distribution |

The current version is `2.15.0` as recorded in [hummingbot/VERSION:1-1](). The numeric build tag used in `setup.py` (`20260616`) serves as the distribution version and is separate from the human-readable semver in `VERSION` [setup.py:26-26]().

In `DEV_MODE`, the suffix `.dev1` is appended to the distribution version and additional source files (`*.pxd`, `*.pyx`, `*.h`) are included in the package data so that Cython source files are accessible during development [setup.py:129-135]().

Sources: [hummingbot/VERSION:1-1](), [setup.py:26-26](), [setup.py:129-135]()

---

## `setup.py` — Python Packaging and Cython Compilation

`setup.py` is the entry point for building and installing the `hummingbot` package. It uses `setuptools` for package discovery and `Cython` for compiling performance-critical `.pyx` files to native extensions.

### Build Flow

**Build pipeline in `setup.py`**

```mermaid
flowchart TD
    A["setup.py:main()"] --> B["find_packages()"]
    B --> C["Exclude injective gateway paths"]
    C --> D["Define package_data"]
    D --> D1["hummingbot/core/cpp/*"]
    D --> D2["hummingbot/VERSION"]
    D --> D3["hummingbot/templates/*TEMPLATE.yml"]
    A --> E["Detect platform (is_posix)"]
    E --> F{"OS type?"}
    F -->|"Darwin"| G["extra_compile_args: -stdlib=libc++, -std=c++11"]
    F -->|"Linux"| H["extra_compile_args: -std=c++11"]
    F -->|"Windows"| I["No extra flags"]
    A --> J{"WITHOUT_CYTHON_OPTIMIZATIONS set?"}
    J -->|"yes"| K["Append -O0 flag; disable switch/unpack directives"]
    J -->|"no"| L["Standard optimization"]
    A --> M["cythonize(hummingbot/**/*.pyx)"]
    M --> N["Apply compile/link flags to each Extension"]
    N --> O["setup() call"]
```

Sources: [setup.py:24-171]()

### Package Discovery

`find_packages()` discovers all sub-packages under `hummingbot`. Two paths are explicitly excluded using `fnmatch` pattern matching:

| Excluded Path | Reason |
|---|---|
| `hummingbot.connector.gateway.clob_spot.data_sources.injective` | Injective connector requires special dependencies |
| `hummingbot.connector.gateway.clob_perp.data_sources.injective_perpetual` | Same reason for perpetual variant |

Sources: [setup.py:27-35]()

### `BuildExt` Class

The `BuildExt` class subclasses `setuptools.command.build_ext.build_ext` and overrides `build_extensions()` to strip the `-Wstrict-prototypes` GCC flag before compilation. This flag is valid for C/ObjC but not C++, and its presence causes warnings when Cython generates C++ output.

```mermaid
classDiagram
    class build_ext {
        +build_extensions()
    }
    class BuildExt {
        +build_extensions()
    }
    build_ext <|-- BuildExt : "overrides"
    note for BuildExt "Removes -Wstrict-prototypes\nfrom compiler_so on non-Windows"
```

Sources: [setup.py:17-21]()

### Cython Compilation

All `.pyx` files matching `hummingbot/**/*.pyx` are compiled to C++ extensions. The key parameters are:

| Parameter | Value | Effect |
|---|---|---|
| `language` | `"c++"` | Generates C++ instead of C output |
| `language_level` | `3` | Python 3 semantics in Cython |
| `nthreads` | `os.cpu_count()` | Parallel compilation on POSIX systems |
| `annotation_typing` | `False` | Disables Cython annotation-based typing |

When `sys.argv[1]` is `build_ext` on a POSIX system, `--parallel={cpu_count}` is appended to the argument list to further parallelize the build [setup.py:136-138]().

The `WITHOUT_CYTHON_OPTIMIZATIONS` environment variable disables several compiler optimizations, which is useful for building debuggable binaries:

| Directive disabled | Effect |
|---|---|
| `optimize.use_switch` | Disables switch-based dispatch |
| `optimize.unpack_method_calls` | Disables method call unrolling |
| `-O0` compile flag | Disables all C-level optimization |

Sources: [setup.py:106-144]()

### `install_requires` Dependencies

The declared runtime dependencies in [setup.py:43-89]() cover:

| Category | Key Packages |
|---|---|
| Async I/O | `aiohttp>=3.8.5`, `asyncssh>=2.13.2`, `aioprocessing>=2.0.1`, `async-timeout>=4.0.2,<5`, `aiomqtt>=2.0.0` |
| Data / Math | `numpy>=2.2.6`, `pandas>=2.3.2`, `pandas-ta>=0.4.71b`, `scipy>=1.11.1`, `numba>=0.61.2`, `TA-Lib>=0.6.4` |
| Crypto / Web3 | `eth-account>=0.13.0`, `web3`, `xrpl-py>=4.4.0`, `bip-utils`, `safe-pysha3`, `scalecodec`, `aptos-sdk>=0.8.0`, `solders>=0.19.0`, `injective-py>=1.13` |
| Serialization | `protobuf>=4.23.3`, `ujson>=5.7.0`, `msgpack-python`, `ruamel.yaml>=0.2.5`, `PyYaml>=0.2.5` |
| UI | `prompt_toolkit>=3.0.39`, `tabulate==0.9.0`, `tqdm>=4.67.1`, `pyperclip>=1.8.2` |
| Auth | `cryptography>=41.0.2`, `pyjwt>=2.3.0` |
| Database | `sqlalchemy>=1.4.49` |
| Validation | `pydantic>=2` |
| Misc | `requests>=2.31.0`, `psutil>=5.9.5`, `cachetools>=5.3.1`, `bidict>=0.22.1`, `six>=1.16.0`, `objgraph` |

### Package Data

Three categories of non-Python files are bundled with the `hummingbot` package:

| Pattern | Contents |
|---|---|
| `hummingbot/core/cpp/*` | C++ header and implementation files for Cython extensions |
| `hummingbot/VERSION` | Semver version string read at runtime |
| `hummingbot/templates/*TEMPLATE.yml` | YAML templates including `conf_fee_overrides_TEMPLATE.yml` |

In `DEV_MODE`, `*.pxd`, `*.pyx`, and `*.h` files are also included globally, and C++ source files are explicitly added [setup.py:129-135]().

Sources: [setup.py:36-42]()

---

## Makefile — Build Orchestration

The `Makefile` provides top-level targets for installation, development, testing, and deployment. It requires Conda to be present on `PATH` for local targets.

**Makefile target dependency map**

```mermaid
flowchart LR
    install["install\n(conda env + build_ext)"] --> condaenv["conda env create/update\n(ENV_FILE)"]
    install --> condadevelop["conda develop ."]
    install --> pipinstall["pip install -r setup/pip_packages.txt"]
    install --> precommit["pre-commit install"]
    install --> buildext["python setup.py build_ext --inplace"]
    run["run"] --> condarun["conda run hummingbot_quickstart.py"]
    test["test"] --> coverage["coverage run -m pytest"]
    run_coverage["run_coverage"] --> test
    run_coverage --> coveragereport["coverage report + html"]
    report_coverage["report_coverage"] --> coveragereport2["coverage report + html"]
    devdiffcover["development-diff-cover"] --> xmlcov["coverage xml"]
    devdiffcover --> diffcover["diff-cover --compare-branch=origin/development"]
    build["build"] --> dockerbuild["docker build -t hummingbot/hummingbot"]
    setup["setup"] --> composenv[".compose.env (COMPOSE_PROFILES)"]
    deploy["deploy"] --> composenv
    deploy --> dockercompose["docker compose up -d"]
    down["down"] --> dockerdown["docker compose --profile gateway down"]
    uninstall["uninstall"] --> condarm["conda env remove -n hummingbot"]
```

Sources: [Makefile:1-83]()

### Target Reference

| Target | Command | Description |
|---|---|---|
| `install` | `make install` | Create/update `hummingbot` Conda env, run `pip install`, install pre-commit hooks, compile Cython extensions in-place |
| `uninstall` | `make uninstall` | Remove the `hummingbot` Conda environment |
| `run` | `make run [ARGS=...]` | Run `bin/hummingbot_quickstart.py` inside the Conda env |
| `build` | `make build [TAG=...]` | Clean working tree and build a Docker image tagged `hummingbot/hummingbot{TAG}` |
| `test` | `make test` | Run pytest under `coverage`, excluding known slow/problematic test directories |
| `run_coverage` | `make run_coverage` | Run `test` then generate coverage report and HTML output |
| `report_coverage` | `make report_coverage` | Re-render coverage report without re-running tests |
| `development-diff-cover` | `make development-diff-cover` | Generate XML coverage and run `diff-cover` against `origin/development` |
| `setup` | `make setup` | Prompt user for Gateway inclusion and write `.compose.env` |
| `deploy` | `make deploy` | Source `.compose.env` and run `docker compose up -d` |
| `down` | `make down` | Stop all compose services including the gateway profile |

Sources: [Makefile:1-83]()

### `DYDX` Environment Variable

The `install` target and the standalone `install` script select the Conda environment file based on the `DYDX` variable or `--dydx` flag:

| `DYDX` value / Flag | `ENV_FILE` used |
|---|---|
| `0` (default) | `setup/environment.yml` |
| `1` / `--dydx` | `setup/environment_dydx.yml` |

This allows dYdX-specific dependencies to be installed selectively [Makefile:4-8](), [install:20-46]().

### `install` Target Detail

The `install` target performs these steps in order [Makefile:38-62]():

1. Verifies Conda is on `PATH`
2. Creates `logs/` directory
3. Creates or updates the `hummingbot` Conda environment from `ENV_FILE`
4. On macOS (`Darwin`), installs `appnope` to prevent App Nap suspension
5. Runs `conda develop .` to add the project root to Conda's Python path
6. Installs pip packages from `setup/pip_packages.txt` (output logged to `logs/pip_install.log`)
7. Installs pre-commit hooks via `pre-commit install`
8. On Debian/Ubuntu systems, ensures `build-essential` is installed
9. Compiles Cython extensions in-place via `python setup.py build_ext --inplace`

### `setup` / `deploy` Workflow

```mermaid
sequenceDiagram
    participant "User"
    participant "make setup"
    participant ".compose.env"
    participant "make deploy"
    participant "docker compose"
    "User"->>"make setup": runs target
    "make setup"->>"User": "Include Gateway? [y/N]"
    "User"->>"make setup": y or N
    "make setup"->>"compose.env": writes COMPOSE_PROFILES=gateway or ""
    "User"->>"make deploy": runs target
    "make deploy"->>"compose.env": sources file
    "make deploy"->>"docker compose": docker compose up -d
    "docker compose"->>"docker compose": starts hummingbot service
    "docker compose"->>"docker compose": starts gateway service (if profile set)
```

Sources: [Makefile:67-79](), [docker-compose.yml:1-46]()

---

## Fee Overrides Template

`hummingbot/templates/conf_fee_overrides_TEMPLATE.yml` is shipped as package data (matched by the `templates/*TEMPLATE.yml` glob in `package_data`). It is the source template for the user's `conf/conf_fee_override.yml` file.

The template defines override keys for supported exchanges following a consistent naming convention:

```
[exchange_id]_maker_percent_fee
[exchange_id]_taker_percent_fee
[exchange_id]_percent_fee_token
[exchange_id]_buy_percent_fee_deducted_from_returns
[exchange_id]_maker_fixed_fees
[exchange_id]_taker_fixed_fees
```

The template file [hummingbot/templates/conf_fee_overrides_TEMPLATE.yml:1-141]() covers various exchanges including `binance`, `aevo_perpetual`, `okx`, and `kraken`.

| Key suffix | Description | Example |
|---|---|---|
| `_maker_percent_fee` | Maker fee percentage | `0.75` for 0.75% |
| `_taker_percent_fee` | Taker fee percentage | `0.75` for 0.75% |
| `_percent_fee_token` | Token used for fees | `BNB` |
| `_buy_percent_fee_deducted_from_returns` | Fee deduction logic | `True` |
| `_maker_fixed_fees` | Fixed fee pairs | `[["ETH", 1]]` |

Sources: [hummingbot/templates/conf_fee_overrides_TEMPLATE.yml:1-141](), [setup.py:40-40]()

---

## Coverage Configuration

`.coveragerc` configures `coverage.py` for the test suite. Key settings:

| Setting | Value |
|---|---|
| `source_pkgs` | `hummingbot` |
| `branch` | `true` (branch coverage enabled) |
| `fail_under` | `70` |
| `dynamic_context` | `test_function` |

A broad set of paths is excluded from measurement, including gateway connectors, CLI commands, paper trade exchange, and strategy start scripts [.coveragerc:1-36]().

The `development-diff-cover` Makefile target uses `diff-cover` to enforce coverage on lines changed relative to `origin/development` [Makefile:27-29]().

---

## Key Code Entity Map

**Mapping of build concepts to code entities**

```mermaid
flowchart TB
    subgraph "setup.py"
        BuildExt["BuildExt\n(build_ext subclass)"]
        main["main()\nsetup.py entry point"]
        cythonize_call["cythonize(hummingbot/**/*.pyx)"]
        setup_call["setup()\nname=hummingbot"]
    end
    subgraph "Makefile targets"
        install_target["install"]
        run_target["run"]
        build_target["build"]
        deploy_target["deploy"]
        test_target["test"]
    end
    subgraph "Package Data"
        VERSION["hummingbot/VERSION"]
        fee_template["conf_fee_overrides_TEMPLATE.yml"]
        cpp_headers["hummingbot/core/cpp/*"]
    end
    subgraph "Environment Variables"
        DEV_MODE_env["DEV_MODE"]
        WITHOUT_OPT["WITHOUT_CYTHON_OPTIMIZATIONS"]
        DYDX_var["DYDX=1"]
    end
    main --> BuildExt
    main --> cythonize_call
    main --> setup_call
    install_target --> main
    build_target --> dockerbuild2["docker build"]
    deploy_target --> dockercompose2["docker compose up -d"]
    run_target --> quickstart["bin/hummingbot_quickstart.py"]
    DEV_MODE_env -.->|"appends .dev1 to version\nincludes source files"| main
    WITHOUT_OPT -.->|"adds -O0, disables\nCython optimizations"| cythonize_call
    DYDX_var -.->|"switches ENV_FILE"| install_target
    setup_call --> VERSION
    setup_call --> fee_template
    setup_call --> cpp_headers
```

Sources: [setup.py:1-171](), [Makefile:1-83](), [hummingbot/VERSION:1-1](), [hummingbot/templates/conf_fee_overrides_TEMPLATE.yml:1-7]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [clean](clean)
- [hummingbot/VERSION](hummingbot/VERSION)
- [hummingbot/client/platform.py](hummingbot/client/platform.py)
- [install](install)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [setup/environment.yml](setup/environment.yml)
- [setup/environment_dydx.yml](setup/environment_dydx.yml)
- [setup/pip_packages.txt](setup/pip_packages.txt)
- [start](start)
- [uninstall](uninstall)

</details>



This document describes how Hummingbot manages its runtime environment using Conda, including dependency specification, installation/uninstallation procedures, platform detection, and environment variables. The environment configuration system ensures consistent execution across development, testing, and production deployments.

For information about building and packaging the application itself, see [Build System and Packaging](9.1). For Docker-specific deployment configuration, see [Docker Deployment](9.3).

---

## Environment Structure Overview

Hummingbot uses Conda as its primary environment manager, with additional pip packages for dependencies not available through Conda channels. The environment setup supports multiple installation paths (source, binary, Docker) and includes special variants for specific exchange integrations like dYdX.

### Natural Language to Code Entity Mapping

The following diagram bridges the conceptual setup steps to the specific files and logic used in the repository.

Title: Environment Setup Data Flow
```mermaid
graph TB
    subgraph "Environment Definition [Natural Language Space]"
        EnvYML["environment.yml<br/>(setup/environment.yml)"]
        EnvDYDX["environment_dydx.yml<br/>(setup/environment_dydx.yml)"]
        PipPkgs["pip_packages.txt<br/>(setup/pip_packages.txt)"]
        SetupPy["setup.py<br/>(Core Dependencies)"]
    end
    
    subgraph "Installation Logic [Code Entity Space]"
        InstallBash["install script<br/>(./install)"]
        CondaExe["CONDA_EXE<br/>(Search Pattern)"]
        PreCommit["pre-commit install"]
    end
    
    subgraph "Resulting Environment"
        CondaEnv["'hummingbot' env"]
        CondaDeps["Conda Dependencies<br/>aiohttp, pandas, etc"]
        PipDeps["Pip Dependencies<br/>eip712-structs"]
        CythonExt["Compiled Extensions<br/>(.so / .pyd)"]
    end
    
    subgraph "Platform Detection"
        PlatformPy["hummingbot/client/platform.py"]
        ClientSystem["client_system<br/>(Linux/Darwin/Windows)"]
    end
    
    EnvYML --> InstallBash
    EnvDYDX -- "--dydx flag" --> InstallBash
    PipPkgs --> InstallBash
    SetupPy --> CythonExt
    
    InstallBash --> CondaExe
    InstallBash --> PreCommit
    
    InstallBash --> CondaEnv
    CondaEnv --> CondaDeps
    CondaEnv --> PipDeps
    
    CondaEnv --> PlatformPy
    PlatformPy --> ClientSystem
```

**Sources:** [setup/environment.yml:1-65](), [install:1-78](), [setup/pip_packages.txt:1-2](), [setup.py:151-171]()

---

## Environment Files

### Primary Environment Specification

The main environment is defined in `setup/environment.yml` with the name `hummingbot`. It specifies dependencies across three categories:

| Category | Purpose | Examples |
|----------|---------|----------|
| Build/Test Tools | Development and CI/CD | `autopep8`, `cython`, `coverage`, `pytest`, `pre-commit` |
| Core Dependencies | Runtime libraries | `aiohttp`, `pandas`, `numpy`, `pydantic`, `sqlalchemy` |
| Exchange-Specific | Blockchain SDKs | `eth-account`, `xrpl-py`, `web3`, `injective-py` |

**Key Dependency Specifications:**

The environment requires Python 3.10.12 or higher [setup/environment.yml:15](). Significant dependencies include `pandas>=2.3.2` [setup/environment.yml:38](), `numpy>=2.2.6` [setup/environment.yml:36](), and `pydantic>=2` [setup/environment.yml:44](). Note that `aiohttp` is restricted to `<3.14` to maintain compatibility with `aioresponses` [setup/environment.yml:21]().

**Sources:** [setup/environment.yml:1-65]()

### Variant: dYdX Environment

A specialized environment file `setup/environment_dydx.yml` is provided for users requiring dYdX protocol support. It includes specific packages like `dydxprotocol-v4-proto-py` [setup/environment_dydx.yml:33]() and `gql-with-aiohttp` [setup/environment_dydx.yml:35]().

**Sources:** [setup/environment_dydx.yml:1-66]()

### Additional Pip Packages

The file `setup/pip_packages.txt` contains packages that must be installed via pip without dependencies to avoid environment conflicts, specifically `eip712-structs` [setup/pip_packages.txt:1]().

**Sources:** [setup/pip_packages.txt:1-2](), [install:66]()

---

## Installation Process

### Conda Executable Location

The installation script locates the Conda executable using a search pattern across common installation paths if `CONDA_EXE` is not already set [install:6-11]():

Title: Conda Binary Resolution
```mermaid
graph LR
    Search["Search for conda binary"]
    
    OptConda["/opt/conda/bin/conda"]
    HomeAnaconda["~/anaconda3/bin/conda"]
    LocalAnaconda["/usr/local/anaconda3/bin/conda"]
    HomeMini["~/miniconda3/bin/conda"]
    RootMini["/root/miniconda/bin/conda"]
    WinAnaconda["~/Anaconda3/Scripts/conda"]
    
    Search --> OptConda
    Search --> HomeAnaconda
    Search --> LocalAnaconda
    Search --> HomeMini
    Search --> RootMini
    Search --> WinAnaconda
    
    OptConda --> Found["CONDA_EXE"]
    HomeAnaconda --> Found
    LocalAnaconda --> Found
    HomeMini --> Found
    RootMini --> Found
    WinAnaconda --> Found
```

**Sources:** [install:6-17]()

### Installation Workflow

The `./install` script performs the following sequence:

1. **Argument Parsing**: Checks for the `--dydx` flag to switch between `environment.yml` and `environment_dydx.yml` [install:27-46]().
2. **Environment Creation/Update**: Uses `conda env update` if the environment exists, otherwise `conda env create` [install:48-52]().
3. **Activation**: Sources the Conda activation script for the `hummingbot` environment [install:54]().
4. **Platform-Specific Dependencies**: On macOS (`Darwin`), installs `appnope` [install:57-59]().
5. **Module Registration**: Runs `conda develop .` to add the repository root to the Python path [install:62]().
6. **Pip Installation**: Installs packages from `setup/pip_packages.txt` using `python -m pip install --no-deps` [install:66]().
7. **Pre-commit Hooks**: Installs hooks defined in `.pre-commit-config.yaml` [install:68]().
8. **Build Essentials**: On Linux, ensures `build-essential` is installed via `apt-get` [install:71-77]().

**Sources:** [install:1-78](), [.pre-commit-config.yaml:1-37]()

---

## Uninstallation and Cleanup

### Environment Removal
The `uninstall` script removes the `hummingbot` Conda environment using `conda env remove -n hummingbot` [uninstall:18-22]().

### Build Artifact Cleanup
The `clean` script removes intermediate files generated during Cython compilation:
- Deletes `build/` and `dist/` directories [clean:7]().
- Removes `.cpp` files generated from `.pyx` sources [clean:8]().
- Removes compiled `.so` and `.pyd` shared libraries [clean:9]().

**Sources:** [uninstall:1-23](), [clean:1-12]()

---

## Docker Environment Configuration

The `Dockerfile` implements a multi-stage build to minimize image size while providing a pre-compiled environment.

1. **Builder Stage**:
    - Installs `sudo`, `libusb-1.0`, `gcc`, `g++`, and `python3-dev` [Dockerfile:5-7]().
    - Creates the Conda environment from `setup/environment.yml` [Dockerfile:13]().
    - Installs pip packages from `setup/pip_packages.txt` [Dockerfile:31-33]().
    - Compiles Cython extensions using `python3 setup.py build_ext --inplace -j 8` [Dockerfile:36]().
2. **Release Stage**:
    - Sets `INSTALLATION_TYPE=docker` [Dockerfile:60]().
    - Creates mount points for `conf`, `logs`, `data`, `certs`, `scripts`, and `controllers` [Dockerfile:68]().
    - Copies the pre-configured Conda environment and compiled artifacts from the builder [Dockerfile:73-74]().
    - Sets the default command to run `bin/hummingbot_quickstart.py` [Dockerfile:81]().

**Sources:** [Dockerfile:1-82]()

---

## Compilation Configuration (`setup.py`)

The `setup.py` file manages the compilation of Cython extensions with platform-specific logic.

- **Parallel Compilation**: Uses `os.cpu_count()` to set the number of threads for Cython and the compiler [setup.py:25, 116, 137]().
- **Compiler Flags**: 
    - Disables `-Wstrict-prototypes` for C++ extensions in the `BuildExt` class [setup.py:17-21]().
    - Enforces `-std=c++11` on POSIX systems [setup.py:103-104]().
    - On macOS, adds `-stdlib=libc++` [setup.py:99-100]().
- **Optimizations**: If `WITHOUT_CYTHON_OPTIMIZATIONS` is set in the environment, it adds `-O0` and disables Cython switch/unpack optimizations [setup.py:106-108, 123-127]().
- **Dev Mode**: If `DEV_MODE` is set, it includes `.pxd`, `.pyx`, and `.h` files in the package data [setup.py:129-135]().

**Sources:** [setup.py:1-175]()

---

## Runtime Execution (`start` script)

The `start` bash script serves as a wrapper for launching Hummingbot from a local environment.

- **Environment Check**: Validates that the `hummingbot` Conda environment is active [start:44-47]().
- **Directory Validation**: Ensures it is run from the root directory by checking for `bin/hummingbot_quickstart.py` [start:38-41]().
- **Argument Forwarding**: Supports passing password (`-p`), strategy file (`-f`), global config (`-c`), and V2 config (`--v2`) to the quickstart script [start:11-35, 49-81]().

**Sources:** [start:1-85]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.dockerignore](.dockerignore)
- [.github/actions/install_env_and_hb/action.yml](.github/actions/install_env_and_hb/action.yml)
- [.github/workflows/workflow.yml](.github/workflows/workflow.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [clean](clean)
- [conf/.gitignore](conf/.gitignore)
- [conf/__init__.py](conf/__init__.py)
- [conf/connectors/__init__.py](conf/connectors/__init__.py)
- [conf/strategies/__init__.py](conf/strategies/__init__.py)
- [docker-compose.yml](docker-compose.yml)
- [hummingbot/VERSION](hummingbot/VERSION)
- [hummingbot/client/config/config_crypt.py](hummingbot/client/config/config_crypt.py)
- [hummingbot/client/config/config_validators.py](hummingbot/client/config/config_validators.py)
- [hummingbot/client/config/fee_overrides_config_map.py](hummingbot/client/config/fee_overrides_config_map.py)
- [hummingbot/client/platform.py](hummingbot/client/platform.py)
- [hummingbot/core/utils/estimate_fee.py](hummingbot/core/utils/estimate_fee.py)
- [hummingbot/templates/conf_fee_overrides_TEMPLATE.yml](hummingbot/templates/conf_fee_overrides_TEMPLATE.yml)
- [install](install)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [setup/environment.yml](setup/environment.yml)
- [setup/environment_dydx.yml](setup/environment_dydx.yml)
- [setup/pip_packages.txt](setup/pip_packages.txt)
- [start](start)
- [uninstall](uninstall)

</details>



This document describes the Docker containerization and deployment system for Hummingbot. Docker provides a consistent, isolated runtime environment that packages Hummingbot with all its dependencies, including compiled Cython extensions and the Conda environment.

## Docker Architecture Overview

Hummingbot utilizes a multi-stage Docker build to optimize image size and separate build-time dependencies (compilers, headers) from runtime dependencies. The deployment supports standalone operation or a combined stack with the Gateway DEX middleware via Docker Compose.

```mermaid
graph TB
    subgraph "Docker_Build_System"
        Dockerfile["Dockerfile<br/>(Multi-stage)"]
        BuilderStage["builder Stage<br/>Conda + Cython Compilation"]
        ReleaseStage["release Stage<br/>Runtime Artifacts"]
    end
    
    subgraph "Build_Inputs"
        EnvYML["setup/environment.yml<br/>Conda Dependencies"]
        PipTxt["setup/pip_packages.txt<br/>Pip Dependencies"]
        SetupPy["setup.py<br/>Cython build_ext"]
        SourceCode["hummingbot/**/*.pyx<br/>hummingbot/**/*.py"]
    end
    
    subgraph "Deployment_Entities"
        HBService["hummingbot Service<br/>(bin/hummingbot_quickstart.py)"]
        GWService["gateway Service<br/>(DEX Middleware)"]
        VolMounts["Volume Mounts<br/>/conf, /logs, /data, /certs"]
    end
    
    EnvYML --> BuilderStage
    PipTxt --> BuilderStage
    SetupPy --> BuilderStage
    SourceCode --> BuilderStage
    
    Dockerfile --> BuilderStage
    BuilderStage -->|Artifact Transfer| ReleaseStage
    
    ReleaseStage --> HBService
    HBService -.->|mTLS/HTTP| GWService
    VolMounts --- HBService
    VolMounts --- GWService
```

**Sources**: [Dockerfile:1-82](), [docker-compose.yml:1-45](), [setup.py:1-171]()

## Multi-Stage Build Process

The `Dockerfile` is structured into two primary stages: `builder` and `release`. This ensures that the final image does not contain build-essential tools like `gcc` or `g++`, reducing the attack surface and image footprint.

### 1. Builder Stage
The builder stage prepares the Python environment and compiles the performance-critical Cython extensions.

*   **Base**: `continuumio/miniconda3:latest` [Dockerfile:2]()
*   **System Deps**: Installs `sudo`, `libusb-1.0`, `gcc`, `g++`, and `python3-dev` to support C++ compilation and hardware wallet communication. [Dockerfile:5-7]()
*   **Environment**: Creates a Conda environment named `hummingbot` using `setup/environment.yml`. [Dockerfile:12-15]()
*   **Compilation**: Executes `python3 setup.py build_ext --inplace -j 8`. This invokes the `BuildExt` class in `setup.py` to compile `.pyx` files into `.so` shared objects using 8 parallel threads. [Dockerfile:36](), [setup.py:17-21]()
*   **Cleanup**: Removes `.cpp` intermediate files and the `build/` directory to save space before the next stage. [Dockerfile:37-38]()

### 2. Release Stage
The release stage copies only the necessary runtime artifacts from the builder.

*   **Base**: Fresh `continuumio/miniconda3:latest`. [Dockerfile:42]()
*   **Directory Structure**: Creates standard volume mount points for persistence: `/conf`, `/conf/connectors`, `/conf/strategies`, `/conf/controllers`, `/conf/scripts`, `/logs`, `/data`, `/certs`, `/scripts`, and `/controllers`. [Dockerfile:68]()
*   **Artifact Transfer**: Copies the entire `/opt/conda/` and `/home/` directories from the `builder` stage, which includes the compiled `.so` extensions and the initialized Conda environment. [Dockerfile:73-74]()
*   **Entry Point**: Sets the default command to activate the environment and run `bin/hummingbot_quickstart.py`. [Dockerfile:81]()

**Sources**: [Dockerfile:1-82](), [setup.py:25-139]()

## Docker Compose Configuration

The `docker-compose.yml` file orchestrates the interaction between the Hummingbot client and the optional Gateway service.

### Hummingbot Service
The main client runs with `network_mode: host` to minimize latency and avoid complex port mapping for WebSocket connections to exchanges.

| Parameter | Configuration | Purpose |
|-----------|---------------|---------|
| `image` | `hummingbot/hummingbot:latest` | Uses the pre-built official image. [docker-compose.yml:4]() |
| `network_mode` | `host` | Direct access to host network stack for API performance. [docker-compose.yml:31]() |
| `stdin_open` / `tty` | `true` | Allows interactive terminal usage via `docker attach`. [docker-compose.yml:29-30]() |
| `logging` | `json-file` (max-size: 10m) | Prevents log files from consuming excessive disk space. [docker-compose.yml:19-24]() |

### Gateway Service
Gateway is used for AMM/DEX connectivity. It is included in the deployment if the user selects it during `make setup`.

*   **Port**: Maps `15888` for the Gateway API. [docker-compose.yml:37-38]()
*   **Environment**: Uses `DEV=true` for unencrypted HTTP or `DEV=false` for mTLS-secured HTTPS. [docker-compose.yml:44]()
*   **Certs**: Shares the `./certs` volume with the Hummingbot service to facilitate mTLS handshake. [docker-compose.yml:41]()

**Sources**: [docker-compose.yml:1-45](), [README.md:71-95]()

## Volume Mount Conventions

Persistence is handled through bind mounts from the host machine to the container's `/home/hummingbot/` directory.

```mermaid
classDiagram
    class HostFilesystem {
        "./conf"
        "./conf/connectors"
        "./logs"
        "./data"
        "./scripts"
        "./certs"
    }
    class ContainerFilesystem {
        "/home/hummingbot/conf"
        "/home/hummingbot/conf/connectors"
        "/home/hummingbot/logs"
        "/home/hummingbot/data"
        "/home/hummingbot/scripts"
        "/home/hummingbot/certs"
    }
    HostFilesystem "1" -- "1" ContainerFilesystem : Bind_Mount
```

### Key Mount Points
*   **`conf/connectors`**: Stores encrypted API keys. [docker-compose.yml:9]()
*   **`logs`**: Persistent application logs. Errors are also redirected here via `2>> ./logs/errors.log`. [Dockerfile:81](), [docker-compose.yml:14]()
*   **`data`**: Stores SQLite databases and trading history. [docker-compose.yml:15]()
*   **`scripts` / `controllers`**: Allows users to add custom logic (Strategy V2 controllers or Python scripts) without rebuilding the image. [docker-compose.yml:17-18]()

**Sources**: [docker-compose.yml:8-18](), [Dockerfile:68]()

## Makefile Deployment Targets

The `Makefile` provides high-level commands to manage the Docker deployment lifecycle.

| Target | Logic | Source |
|--------|-------|--------|
| `make setup` | Prompts to include Gateway; writes `COMPOSE_PROFILES` to `.compose.env`. | [Makefile:67-75]() |
| `make build` | Cleans the environment and runs `docker build` with the specified `TAG`. | [Makefile:31-33]() |
| `make deploy` | Sources `.compose.env` and runs `docker compose up -d`. | [Makefile:77-79]() |
| `make down` | Stops services, specifically handling the `gateway` profile. | [Makefile:81-83]() |

**Sources**: [Makefile:31-83]()

## ARM Variants and Platform Support
While the Dockerfile uses `continuumio/miniconda3:latest` as a base, the build process in `setup.py` detects the operating system and architecture to apply specific compiler flags.

*   **POSIX Detection**: `is_posix = (os.name == "posix")`. [setup.py:11]()
*   **macOS (Darwin)**: Adds `-stdlib=libc++` and `-std=c++11` flags. [setup.py:96-100]()
*   **Linux**: Adds `-std=c++11`. [setup.py:102-104]()
*   **Parallelism**: Uses `os.cpu_count()` to determine the number of threads for Cython compilation (defaulting to 8). [setup.py:25]()

**Sources**: [setup.py:11-104](), [Dockerfile:36]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.dockerignore](.dockerignore)
- [.github/actions/install_env_and_hb/action.yml](.github/actions/install_env_and_hb/action.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/workflow.yml](.github/workflows/workflow.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CURSOR_VSCODE_SETUP.md](CURSOR_VSCODE_SETUP.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [conf/.gitignore](conf/.gitignore)
- [conf/__init__.py](conf/__init__.py)
- [conf/connectors/__init__.py](conf/connectors/__init__.py)
- [conf/strategies/__init__.py](conf/strategies/__init__.py)
- [docker-compose.yml](docker-compose.yml)
- [hummingbot/client/config/config_crypt.py](hummingbot/client/config/config_crypt.py)
- [hummingbot/client/config/config_validators.py](hummingbot/client/config/config_validators.py)
- [hummingbot/client/config/fee_overrides_config_map.py](hummingbot/client/config/fee_overrides_config_map.py)
- [hummingbot/core/utils/estimate_fee.py](hummingbot/core/utils/estimate_fee.py)
- [hummingbot/templates/conf_fee_overrides_TEMPLATE.yml](hummingbot/templates/conf_fee_overrides_TEMPLATE.yml)

</details>



This document provides a technical guide for developers contributing to Hummingbot. It covers the development environment setup, build system, code quality tools, and the CI/CD pipeline.

For specific details about local development workflows and testing procedures, see [Development Workflow](#10.1). For CI/CD configuration and release processes, see [CI/CD and Testing](#10.2).

## Overview

Hummingbot uses a conda-based development environment with Cython compilation for performance-critical code. The development workflow includes automated code quality checks via pre-commit hooks, comprehensive test coverage requirements, and a CI/CD pipeline that validates all changes before merging.

The codebase supports multiple installation types, including Docker-based deployment and source-based installation using a provided `Makefile` [Makefile:38-63]().

## Development Environment

### Environment Configuration

Hummingbot's development environment is defined through conda and pip package specifications. The primary environment configuration is specified in `setup/environment.yml`, which is used to create the `hummingbot` conda environment [Makefile:45-49]().

| Package Category | Purpose | Key Files/Tools |
|-----------------|---------|--------------|
| Build Tools | Compilation and packaging | `setup.py`, `Makefile` |
| Code Quality | Linting and formatting | `pre-commit` [Makefile:55]() |
| Testing | Test execution and coverage | `pytest`, `coverage`, `diff-cover` [Makefile:10-29]() |
| Core Dependencies | Application runtime | `setup/pip_packages.txt` [Makefile:54]() |

A specialized environment for dYdX integration exists at `setup/environment_dydx.yml` [Makefile:7]().

**Sources:** [Makefile:5-9](), [Makefile:45-55]()

### Installation Process

The `make install` target [Makefile:38-63]() automates the environment setup:

```mermaid
graph TB
    Start["'make install' command"]
    CheckConda["Check for Conda in PATH<br/>[Makefile:39]()"]
    CreateLogs["mkdir -p logs<br/>[Makefile:43]()"]
    CheckEnv["Check if 'hummingbot' env exists<br/>[Makefile:45]()"]
    CreateEnv["conda env create -f environment.yml<br/>[Makefile:48]()"]
    UpdateEnv["conda env update -f environment.yml<br/>[Makefile:46]()"]
    MacOSCheck{"Platform == Darwin?<br/>[Makefile:50]()"}
    InstallAppnope["conda install appnope<br/>[Makefile:51]()"]
    CondaDevelop["conda develop .<br/>[Makefile:53]()"]
    PipInstall["pip install -r setup/pip_packages.txt<br/>[Makefile:54]()"]
    PreCommit["pre-commit install<br/>[Makefile:55]()"]
    LinuxCheck{"Platform == Linux?<br/>[Makefile:56]()"}
    BuildEssential["Install build-essential<br/>[Makefile:59]()"]
    BuildExt["python setup.py build_ext --inplace<br/>[Makefile:62]()"]
    
    Start --> CheckConda
    CheckConda --> CreateLogs
    CreateLogs --> CheckEnv
    CheckEnv -->|"Exists"| UpdateEnv
    CheckEnv -->|"No"| CreateEnv
    UpdateEnv --> MacOSCheck
    CreateEnv --> MacOSCheck
    MacOSCheck -->|"Yes"| InstallAppnope
    MacOSCheck -->|"No"| CondaDevelop
    InstallAppnope --> CondaDevelop
    CondaDevelop --> PipInstall
    PipInstall --> PreCommit
    PreCommit --> LinuxCheck
    LinuxCheck -->|"Yes"| BuildEssential
    LinuxCheck -->|"No"| BuildExt
    BuildEssential --> BuildExt
```

The process performs the following key steps:
1. **Environment Management**: Creates or updates the `hummingbot` conda environment [Makefile:45-49]().
2. **Development Mode**: Adds the project directory to module search paths via `conda develop .` [Makefile:53]().
3. **Dependency Sync**: Installs pip packages and pre-commit hooks [Makefile:54-55]().
4. **Compilation**: Compiles Cython extensions using `build_ext --inplace` [Makefile:62]().

**Sources:** [Makefile:38-63]()

## Build and Compilation System

### Cython Compilation

Hummingbot uses Cython to compile performance-critical Python modules to C extensions. The compilation is triggered during installation [Makefile:62]() and is ignored by version control via `.gitignore` rules for `.so`, `.pyd`, `.c`, and `.cpp` files [ .gitignore:31-41]().

**Sources:** [Makefile:62](), [.gitignore:31-41]()

### Docker Deployment

The Docker-based workflow uses `docker-compose.yml` to orchestrate the Hummingbot client and optional Gateway service [docker-compose.yml:1-46]().

```mermaid
graph TB
    subgraph "Docker Services [docker-compose.yml]()"
        HB["hummingbot service<br/>[docker-compose.yml:2]()"]
        GW["gateway service (optional)<br/>[docker-compose.yml:32]()"]
    end
    
    subgraph "Volume Mounts"
        Conf["./conf -> /home/hummingbot/conf<br/>[docker-compose.yml:9]()"]
        Logs["./logs -> /home/hummingbot/logs<br/>[docker-compose.yml:14]()"]
        Certs["./certs -> /home/gateway/certs<br/>[docker-compose.yml:42]()"]
    end
    
    HB --- Conf
    HB --- Logs
    GW --- Certs
```

The `make setup` command configures the environment for Gateway inclusion [Makefile:67-75](), while `make deploy` launches the containers [Makefile:77-79]().

**Sources:** [docker-compose.yml:1-46](), [Makefile:67-83]()

## Continuous Integration Pipeline

The GitHub Actions workflow enforces code quality and test stability [.github/workflows/workflow.yml:1-140]().

```mermaid
graph TB
    subgraph "run_client Job [workflow.yml:11-33]()"
        CheckDiff["technote-space/get-diff-action<br/>[workflow.yml:23]()"]
    end
    
    subgraph "build_hummingbot Job [workflow.yml:34-115]()"
        CondaCache["Cache conda dependencies<br/>[workflow.yml:57-67]()"]
        InstallHB["Install env and HB<br/>[workflow.yml:70-74]()"]
        PreCommit["Run pre-commit on diff<br/>[workflow.yml:77-87]()"]
        RunTests["make test<br/>[workflow.yml:89-95]()"]
        DiffCover["diff-cover --fail-under=80<br/>[workflow.yml:105-114]()"]
    end
    
    CheckDiff --> CondaCache
    CondaCache --> InstallHB
    InstallHB --> PreCommit
    PreCommit --> RunTests
    RunTests --> DiffCover
```

### Quality Standards
- **Pre-commit**: Hooks are executed against modified files in pull requests [workflow.yml:84]().
- **Testing**: The `make test` command executes the stable test suite while ignoring specific experimental or heavy connectors [Makefile:10-18]().
- **Coverage**: A minimum of 80% differential coverage is required for PRs [workflow.yml:114](), [CONTRIBUTING.md:91]().

**Sources:** [.github/workflows/workflow.yml](), [Makefile:10-18](), [CONTRIBUTING.md:89-96]()

## Configuration and Fees

Developers working on connectors must interact with the fee override system. The `hummingbot/templates/conf_fee_overrides_TEMPLATE.yml` provides a blueprint for exchange-specific fee settings, including maker/taker percentages and fixed fees [hummingbot/templates/conf_fee_overrides_TEMPLATE.yml:1-22](). These templates are used by the `TradeFeeSchemaLoader` to configure exchange behavior at runtime [hummingbot/core/utils/estimate_fee.py:26]().

**Sources:** [hummingbot/templates/conf_fee_overrides_TEMPLATE.yml](), [hummingbot/core/utils/estimate_fee.py:10-46]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CURSOR_VSCODE_SETUP.md](CURSOR_VSCODE_SETUP.md)
- [Dockerfile](Dockerfile)
- [clean](clean)
- [hummingbot/VERSION](hummingbot/VERSION)
- [hummingbot/client/platform.py](hummingbot/client/platform.py)
- [install](install)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [setup/environment.yml](setup/environment.yml)
- [setup/environment_dydx.yml](setup/environment_dydx.yml)
- [setup/pip_packages.txt](setup/pip_packages.txt)
- [start](start)
- [uninstall](uninstall)

</details>



## Purpose and Scope

This page documents the developer workflow for contributors working on the Hummingbot codebase from source. It covers the complete lifecycle from repository cloning and environment setup to local execution, testing, and coverage reporting. This guide is intended for technical contributors who need to understand the underlying scripts and tools that manage the Hummingbot development environment.

---

## Workflow Overview

The Hummingbot development lifecycle is managed through a series of bash scripts and a `setup.py` build system that orchestrate Conda environment management, Cython compilation, and testing frameworks.

### Developer Onboarding Flow

```mermaid
graph TD
    subgraph "Phase 1: Environment Setup"
        A["git clone"] --> B["./install"]
        B --> C["conda activate hummingbot"]
    end

    subgraph "Phase 2: Compilation & Execution"
        C --> D["python setup.py build_ext --inplace"]
        D --> E["./start"]
    end

    subgraph "Phase 3: Quality Assurance"
        E --> F["pre-commit hooks"]
        F --> G["make test"]
        G --> H["make report_coverage"]
    end

    subgraph "Phase 4: Contribution"
        H --> I["Create PR to 'development' branch"]
    end
```

**Sources:** [CONTRIBUTING.md:3-17](), [install:1-78](), [start:1-85]()

---

## Environment Installation

The `./install` script is the primary entry point for setting up a local development environment. It automates Conda environment creation, dependency installation, and developer tool configuration.

### install Script Logic

The script performs the following key operations:
1. **Conda Detection**: Locates the `conda` executable across common installation paths including `/opt/conda/bin/conda`, `~/anaconda3/bin/conda`, and `~/miniconda3/bin/conda` [install:6-11]().
2. **Environment Selection**: Defaults to `setup/environment.yml` but switches to `setup/environment_dydx.yml` if the `--dydx` flag is provided [install:20-46]().
3. **Conda Ops**: Creates the `hummingbot` environment or updates it if it already exists using `conda env create` or `conda env update` [install:48-52]().
4. **Conda Develop**: Executes `conda develop .`, which adds the current project directory to the Python `sys.path` without requiring a full package installation [install:62]().
5. **Pip Dependencies**: Installs additional packages from `setup/pip_packages.txt` (specifically `eip712-structs`) using `--no-deps` to avoid overwriting Conda-managed libraries [install:66](), [setup/pip_packages.txt:1]().
6. **Pre-commit**: Initializes `pre-commit` hooks to enforce code style and security checks [install:68]().
7. **Platform Specifics**: Installs `appnope` on macOS [install:57-59]() and ensures `build-essential` is present on Linux for Cython compilation [install:71-77]().

**Sources:** [install:1-78](), [setup/pip_packages.txt:1-2](), [setup/environment.yml:1-73]()

---

## Compilation and Build System

Hummingbot uses Cython to compile performance-critical components into C++ extensions. The `setup.py` file manages the compilation of `.pyx` files into shared objects.

### build_ext Configuration

| Feature | Implementation |
|:---|:---|
| **Compiler Flags** | Sets `-std=c++11` for Posix and adds `-stdlib=libc++` for Darwin [setup.py:95-104](). |
| **Optimization Control** | If `WITHOUT_CYTHON_OPTIMIZATIONS` is set, it adds `-O0` and disables Cython's `use_switch` and `unpack_method_calls` [setup.py:106-108, 123-127](). |
| **BuildExt Class** | A custom `BuildExt` class overrides `build_extensions` to remove the `-Wstrict-prototypes` flag, which is valid for C but not C++ [setup.py:17-21](). |
| **Parallel Build** | Automatically detects CPU count and passes it to Cython's `nthreads` and the build's `--parallel` flag [setup.py:25, 115-116, 136-137](). |
| **DEV_MODE** | When enabled via environment variable, includes `.pxd`, `.pyx`, and `.h` files in the package data [setup.py:129-134](). |

### Build Command
To compile the project locally after environment setup:
```bash
python setup.py build_ext --inplace
```
The Dockerfile uses a parallel build with 8 jobs: `python3 setup.py build_ext --inplace -j 8` [Dockerfile:36]().

**Sources:** [setup.py:1-171](), [Dockerfile:36-38]()

---

## Local Execution Workflow

Once compiled, the bot can be started using the `./start` bash script, which acts as a wrapper for the application's entry points.

### start Script Functionality

The `./start` script performs several safety checks before launching the bot:
- **Environment Validation**: Ensures the `hummingbot` Conda environment is currently active by checking `$CONDA_DEFAULT_ENV` [start:44-47]().
- **Path Validation**: Verifies the existence of `bin/hummingbot_quickstart.py` [start:38-41]().
- **Argument Parsing**: Handles parameters for password (`-p`), strategy file (`-f`), global config (`-c`), and V2 configurations (`--v2`) [start:10-35]().
- **File Extension Checks**: Validates that strategy/script files are `.yml` or `.py` [start:56-63]() and config files are `.yml` [start:65-81]().

### Launch Path Mapping

```mermaid
graph LR
    subgraph "Shell Space"
        S["./start -f strategy.py"]
    end

    subgraph "Python Entry Space"
        QS["bin/hummingbot_quickstart.py"]
        APP["hummingbot.client.hummingbot_application"]
    end

    S --> QS
    QS --> APP
```

**Sources:** [start:1-85](), [setup.py:167-169]()

---

## Testing and Quality Assurance

Hummingbot enforces quality standards through mandatory pre-commit hooks and unit test coverage thresholds.

### Pre-commit Hooks
Configured in `.pre-commit-config.yaml`, these hooks run on every commit:
- **Linting**: `flake8` for Python/Cython/PXDs [ .pre-commit-config.yaml:9-11]().
- **Formatting**: `autopep8` for code style [ .pre-commit-config.yaml:16-17]() and `isort` for import sorting [ .pre-commit-config.yaml:31-36]().
- **Security**: `detect-private-key` and `detect-wallet-private-key` to prevent accidental credential leaks [ .pre-commit-config.yaml:12, 25-30]().

### Testing and Coverage
The `CONTRIBUTING.md` defines the standard requirements for testing:
- **make test**: Runs the test suite after environment activation [CONTRIBUTING.md:93]().
- **make report_coverage**: Generates a global coverage report.
- **diff-cover**: Developers use `make development-diff-cover` to calculate the diff-coverage locally [CONTRIBUTING.md:95]().
- **Threshold**: A minimum of **80% unit test coverage** is required for all changes in a pull request [CONTRIBUTING.md:91]().

**Sources:** [.pre-commit-config.yaml:1-37](), [CONTRIBUTING.md:89-96](), [setup/environment.yml:9-18]()

---

## Environment Management

To maintain a clean environment or troubleshoot build issues, developers use several utility scripts and configurations.

### Cleanup and Uninstallation
- **./uninstall**: A script provided to remove the `hummingbot` Conda environment.
- **./clean**: A script provided to remove build artifacts.
- **Dockerfile Cleanup**: The Docker build process removes `.cpp` files generated by Cython after compilation to keep the image slim [Dockerfile:38]().

### Package Configuration
Dependencies are managed via `setup/environment.yml` and `setup.py`. Key developer tools included in the environment are `pytest`, `coverage`, `flake8`, and `pre-commit` [setup/environment.yml:7-19]().

**Sources:** [install:1-78](), [setup/environment.yml:1-73](), [setup.py:43-89](), [Dockerfile:36-38]()

---

# Page: CI/CD and Testing

# CI/CD and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.dockerignore](.dockerignore)
- [.github/actions/install_env_and_hb/action.yml](.github/actions/install_env_and_hb/action.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/workflow.yml](.github/workflows/workflow.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CURSOR_VSCODE_SETUP.md](CURSOR_VSCODE_SETUP.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [conf/.gitignore](conf/.gitignore)
- [conf/__init__.py](conf/__init__.py)
- [conf/connectors/__init__.py](conf/connectors/__init__.py)
- [conf/strategies/__init__.py](conf/strategies/__init__.py)
- [docker-compose.yml](docker-compose.yml)
- [hummingbot/client/config/config_crypt.py](hummingbot/client/config/config_crypt.py)
- [hummingbot/client/config/config_validators.py](hummingbot/client/config/config_validators.py)
- [hummingbot/client/config/fee_overrides_config_map.py](hummingbot/client/config/fee_overrides_config_map.py)
- [hummingbot/core/utils/estimate_fee.py](hummingbot/core/utils/estimate_fee.py)
- [hummingbot/templates/conf_fee_overrides_TEMPLATE.yml](hummingbot/templates/conf_fee_overrides_TEMPLATE.yml)

</details>



This page documents the automated CI/CD pipeline for Hummingbot: the GitHub Actions workflow definition, the caching strategy, pre-commit lint enforcement, test execution, coverage reporting, and Discord notification integration.

For information about setting up a local development environment, including running tests manually, see the Development Workflow page ([10.1]()). For the build system and packaging details such as `setup.py` and Cython compilation, see [9.1]().

---

## Overview

The CI pipeline runs on GitHub Actions and is triggered on every push or pull request to `master`, `development`, `refactor/unit_tests**`, and `epic/**` branches [[.github/workflows/workflow.yml:3-8]](). It is split into two sequential jobs:

| Job | Purpose |
|---|---|
| `run_client` | Detects whether any relevant source files changed [[.github/workflows/workflow.yml:11-14]]() |
| `build_hummingbot` | Installs environment, compiles, lints, tests, and reports coverage [[.github/workflows/workflow.yml:34-35]]() |

The `build_hummingbot` job only runs when `run_client` detects changes in `.py`, `.pyx`, `.pyd`, or `.yml` files, and only for non-draft pull requests [[.github/workflows/workflow.yml:37]]().

**Sources:** [[.github/workflows/workflow.yml:1-37]]()

---

## Job Structure

**Workflow job dependency diagram**

```mermaid
flowchart TD
  trigger["Push or PR event"]
  run_client["Job: run_client\n(Check if client files changed)"]
  build_hummingbot["Job: build_hummingbot\n(Build + stable tests)"]
  skip["Skip: no relevant changes"]

  trigger --> run_client
  run_client -->|"is_set == true\n& not draft PR"| build_hummingbot
  run_client -->|"no .py/.pyx/.yml changes"| skip
```

**Sources:** [[.github/workflows/workflow.yml:10-37]]()

---

## The `run_client` Job

This job uses the `technote-space/get-diff-action` action to inspect which files changed in the push or PR [[.github/workflows/workflow.yml:23]](). It checks for changes matching:

```
**/*.+(py|pyx|pyd|yml)
```

If any matching files are found, it sets the output variable `is_set` to `true` [[.github/workflows/workflow.yml:28-32]](). The downstream `build_hummingbot` job reads this output and proceeds only if the flag is set [[.github/workflows/workflow.yml:37]]().

**Sources:** [[.github/workflows/workflow.yml:11-32]]()

---

## The `build_hummingbot` Job

This job runs on `ubuntu-latest` and performs the full build, lint, and test cycle. It uses two independent cache layers to avoid redundant work.

### Cache Strategy

Two `actions/cache` steps run in parallel to detect whether any work needs to be done:

| Cache ID | Cache Key Inputs | Purpose |
|---|---|---|
| `program-changes` | Hash of `hummingbot/*`, `**/*.py`, `**/*.py*`, `**/*.pxd`, `test/*` [[.github/workflows/workflow.yml:54]]() | Detects core code changes |
| `conda-dependencies` | Hash of `setup/environment.yml` [[.github/workflows/workflow.yml:67]]() | Detects environment changes |

If **both** caches are hit (no changes to code or dependencies), subsequent compile/test steps are skipped based on conditions checking `cache-hit != 'true'` [[.github/workflows/workflow.yml:79, 90, 98, 106]]().

The cache key for Conda dependencies can be manually invalidated by incrementing the `CONDA_CACHE_NUMBER` environment variable [[.github/workflows/workflow.yml:62]]().

**Sources:** [[.github/workflows/workflow.yml:45-74]]()

### Environment Installation

The install step delegates to a composite action `install_env_and_hb` [[.github/workflows/workflow.yml:71]](). This action invokes logic equivalent to the `Makefile` `install` target.

The `Makefile` `install` target:
1. Locates the Conda executable [[Makefile:39-42]]().
2. Selects the environment file (defaulting to `setup/environment.yml`) [[Makefile:5, 44]]().
3. Creates or updates the `hummingbot` environment [[Makefile:45-49]]().
4. Runs `conda develop .` to set up the package in development mode [[Makefile:53]]().
5. Installs pip dependencies from `setup/pip_packages.txt` [[Makefile:54]]().
6. Installs pre-commit hooks [[Makefile:55]]().
7. Compiles Cython extensions using `python setup.py build_ext --inplace` [[Makefile:62]]().

**Sources:** [[Makefile:38-63]](), [[.github/workflows/workflow.yml:70-74]]()

---

## Pre-commit Enforcement

After the environment is installed, the workflow runs pre-commit hooks against only the files that changed in the PR or the last commit [[.github/workflows/workflow.yml:77-87]]():

```bash
# For pull requests
pre-commit run --files $(git diff --name-only origin/${{ github.base_ref }})
# For pushes
pre-commit run --files $(git diff --name-only HEAD~1)
```

This avoids running lint checks against unchanged files.

**Sources:** [[.github/workflows/workflow.yml:77-87]]()

---

## Test Execution

Tests are executed via `make test` [[.github/workflows/workflow.yml:95]](). This command triggers `pytest` with specific exclusions for legacy or experimental components.

The `Makefile` `test` target executes:
```bash
coverage run -m pytest \
  --ignore="test/mock" \
  --ignore="test/hummingbot/connector/exchange/ndax/" \
  --ignore="test/hummingbot/connector/derivative/dydx_v4_perpetual/" \
  --ignore="test/connector/utilities/oms_connector/" \
  --ignore="test/hummingbot/strategy/amm_arb/" \
  --ignore="test/hummingbot/strategy/cross_exchange_market_making/"
```
[[Makefile:10-18]]()

**Sources:** [[.github/workflows/workflow.yml:89-95]](), [[Makefile:10-18]]()

---

## Coverage Reporting and Enforcement

The pipeline runs coverage analysis after the test suite using configurations defined in `.coveragerc`.

### Global Coverage Report
The workflow executes `make report_coverage` to aggregate results [[.github/workflows/workflow.yml:103]](). The `Makefile` target runs `coverage report` and `coverage html` [[Makefile:23-25]](). The project enforces a global `fail_under = 70` as a baseline [[.coveragerc:39]]().

### Diff Coverage (80% Threshold)
For pull requests, the pipeline enforces a minimum of **80% coverage on changed lines** [[.github/workflows/workflow.yml:114]](). It generates a `coverage.xml` and uses `diff-cover` to validate the delta against the base branch [[.github/workflows/workflow.yml:105-114]]().

**Sources:** [[.github/workflows/workflow.yml:97-114]](), [[Makefile:23-30]](), [[.coveragerc:38-41]]()

---

## Discord Notifications

Build results are reported to a Discord channel via webhook [[.github/workflows/workflow.yml:117-124]]().

```mermaid
flowchart TD
  job_complete["build_hummingbot completes\n(always runs on PR)"]
  direct_webhook["tsickert/discord-webhook@v7.0.0\n(raw-data: build_report.json)"]
  webhook_failed{"direct webhook\nfailed?"}
  ruby_setup["ruby/setup-ruby@v1"]
  bash_webhook["Send Webhook Notification\n(bash webhook/send.sh)"]
  done["Notification sent"]

  job_complete --> direct_webhook
  direct_webhook --> webhook_failed
  webhook_failed -->|"yes (non-PR only)"| ruby_setup
  ruby_setup --> bash_webhook
  bash_webhook --> done
  webhook_failed -->|"no"| done
```

- **Primary**: `tsickert/discord-webhook@v7.0.0` sends a report using a JSON file [[.github/workflows/workflow.yml:121-124]]().
- **Fallback**: If the primary webhook fails on a push event, it uses a Ruby-based setup and a custom bash script `webhook/send.sh` to transmit the `JOB_STATUS` [[.github/workflows/workflow.yml:127-138]]().

**Sources:** [[.github/workflows/workflow.yml:117-139]]()

---

## Code Entity Association

The following diagram maps CI/CD workflow logic to the specific scripts and tools utilized in the codebase.

```mermaid
graph LR
  subgraph "CI Workflow Entities"
    workflow[".github/workflows/workflow.yml"]
    makefile["Makefile"]
    setup_py["setup.py"]
  end

  subgraph "Code Entities & Tools"
    conda["Conda Environment\n(setup/environment.yml)"]
    pip["Pip Packages\n(setup/pip_packages.txt)"]
    pytest["pytest\n(test/ directory)"]
    diffcover["diff-cover"]
    precommit["pre-commit"]
    cython["Cython build_ext"]
    coveragerc[".coveragerc"]
  end

  workflow -- "triggers install" --> makefile
  makefile -- "configures" --> conda
  makefile -- "installs" --> pip
  makefile -- "initializes" --> precommit
  workflow -- "runs make test" --> makefile
  makefile -- "invokes" --> pytest
  pytest -- "uses config" --> coveragerc
  workflow -- "enforces" --> diffcover
  makefile -- "compiles" --> setup_py
  setup_py -- "executes" --> cython
```

**Sources:** [[.github/workflows/workflow.yml:1-139]](), [[Makefile:1-83]](), [[.coveragerc:1-59]]()

---

# Page: Glossary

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