<!-- source: DeepWiki mcp.deepwiki.com · repo hummingbot/hummingbot · page 1 Overview · fetched 2026-11-12 -->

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

