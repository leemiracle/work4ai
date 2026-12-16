<!-- source: DeepWiki mcp.deepwiki.com · repo Drakkar-Software/OctoBot · page 1 OctoBot Overview · fetched 2026-11-12 -->

# OctoBot Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [BUILD](BUILD)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [full_requirements.txt](full_requirements.txt)
- [octobot/__init__.py](octobot/__init__.py)
- [octobot/cli.py](octobot/cli.py)
- [octobot/commands.py](octobot/commands.py)
- [octobot/configuration_manager.py](octobot/configuration_manager.py)
- [octobot/constants.py](octobot/constants.py)
- [octobot/initializer.py](octobot/initializer.py)
- [octobot/octobot.py](octobot/octobot.py)
- [octobot/octobot_api.py](octobot/octobot_api.py)
- [octobot/octobot_channel_consumer.py](octobot/octobot_channel_consumer.py)
- [octobot/producers/evaluator_producer.py](octobot/producers/evaluator_producer.py)
- [octobot/producers/exchange_producer.py](octobot/producers/exchange_producer.py)
- [octobot/producers/interface_producer.py](octobot/producers/interface_producer.py)
- [octobot/producers/service_feed_producer.py](octobot/producers/service_feed_producer.py)
- [octobot/task_manager.py](octobot/task_manager.py)
- [packages/tentacles_manager/tests/configuration/test_tentacle_configuration.py](packages/tentacles_manager/tests/configuration/test_tentacle_configuration.py)
- [packages/tentacles_manager/tests/conftest.py](packages/tentacles_manager/tests/conftest.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [start.py](start.py)
- [tests/unit_tests/community/test_community_tentacles_package.py](tests/unit_tests/community/test_community_tentacles_package.py)
- [tests/unit_tests/community/test_tentacles_packages.py](tests/unit_tests/community/test_tentacles_packages.py)
- [tests/unit_tests/test_cli.py](tests/unit_tests/test_cli.py)
- [tests/unit_tests/test_configuration_manager.py](tests/unit_tests/test_configuration_manager.py)
- [tests/unit_tests/test_octobot_version.py](tests/unit_tests/test_octobot_version.py)
- [tests/unit_tests/updater/test_updater.py](tests/unit_tests/updater/test_updater.py)

</details>



OctoBot is an open-source cryptocurrency trading robot designed for automated investment strategies. Written in Python, it provides a highly modular and extensible framework that supports various trading modes, including Grid, DCA, AI-driven trading, and TradingView signal automation [README.md:27-34](). As of version 3.0.0-beta1, OctoBot introduces a **node mode** architecture, where the bot acts as a backend for a unified interface and mobile app [README.md:15-21](), [CHANGELOG.md:9-12]().

The system is built to handle the entire trading lifecycle: from real-time market data acquisition and technical/social analysis to order execution and portfolio management [README.md:53-60](). It supports over 15 exchanges through the CCXT library [README.md:78-84]().

### Core Capabilities

OctoBot's architecture is designed around several key capabilities:
*   **Node-Based Orchestration**: The new default mode allows running multiple automations (DCA, grids, baskets) from a single node backend [README.md:42-47](), [CHANGELOG.md:19]().
*   **Multi-Interface Support**: Accessible via the new visual interface, mobile apps (iOS/Android), classic Web UI, and Telegram Bot [README.md:38-46](), [CHANGELOG.md:20-21]().
*   **Advanced Analysis**: Combines technical analysis (RSI, MACD) with social indicators (Reddit, Google Trends) and AI connectors (OpenAI/Ollama) [README.md:30-33]().
*   **DSL & Scripting**: A Domain Specific Language (DSL) for creating scripted automation conditions and custom trading logic [CHANGELOG.md:29](), [CHANGELOG.md:59-62]().
*   **Risk-Free Testing**: Includes an exchange simulator for paper trading and a built-in backtesting engine for historical performance analysis [README.md:70-77]().

**Sources:** [README.md:1-84](), [CHANGELOG.md:9-35](), [octobot/__init__.py:17-20]()

---

### High-Level Architecture

OctoBot utilizes an asynchronous, event-driven architecture based on `asyncio`. The `OctoBot` class serves as the central orchestrator, managing the lifecycle of various "Producers" (Exchange, Evaluator, Interface, and Service Feed) that communicate via an internal pub/sub channel system [octobot/octobot.py:54-149](). The `TaskManager` handles the event loop and thread pool execution [octobot/task_manager.py:35-56]().

#### System Component Mapping
The following diagram maps high-level system concepts to their primary implementing classes and modules within the monorepo structure.

**Diagram: Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "User_Interface_Space"
        UI_Node["Node Interface/Mobile"] --> octobot_octobot_node_class["octobot.octobot_node.OctoBotNode"]
        UI_Web["Classic Web Dashboard"] --> octobot_services_api_service_api["octobot_services.api"]
        UI_Telegram["Telegram Bot"] --> octobot_services_api_service_api
    end

    subgraph "Core_Logic_Space"
        Core_BotLifecycle["Bot Lifecycle"] --> octobot_class_OctoBot["octobot.octobot.OctoBot"]
        Core_TaskManagement["Task Management"] --> octobot_task_manager_TaskManager["octobot.task_manager.TaskManager"]
        Core_Initialization["Initialization"] --> octobot_initializer_Initializer["octobot.initializer.Initializer"]
        Core_Configuration["Configuration"] --> octobot_configuration_manager_ConfigurationManager["octobot.configuration_manager.ConfigurationManager"]
    end

    subgraph "Trading_and_Data_Space"
        Trading_ExchangeAPI["Exchange API (CCXT)"] --> octobot_trading_api_trading_api["octobot_trading.api"]
        Trading_TentaclePlugins["Tentacle Plugins"] --> octobot_tentacles_manager_api_tentacles_manager_api["octobot_tentacles_manager.api"]
        Trading_AutomationEngine["Automation Engine"] --> octobot_automation_Automation["octobot.automation.Automation"]
    end

    octobot_class_OctoBot -- "uses" --> octobot_task_manager_TaskManager
    octobot_class_OctoBot -- "initializes" --> octobot_initializer_Initializer
    octobot_class_OctoBot -- "manages" --> octobot_configuration_manager_ConfigurationManager
    octobot_class_OctoBot -- "triggers" --> octobot_automation_Automation
    octobot_class_OctoBot -- "interacts with" --> octobot_services_api_service_api
    octobot_class_OctoBot -- "uses" --> octobot_trading_api_trading_api
    octobot_class_OctoBot -- "uses" --> octobot_tentacles_manager_api_tentacles_manager_api
```
**Sources:** [octobot/octobot.py:54-106](), [octobot/cli.py:48-52](), [octobot/task_manager.py:35-56](), [octobot/configuration_manager.py:20-40]()

---

### Major Subsystems

OctoBot is divided into several logical layers, many of which are isolated as internal packages.

| Subsystem | Primary Role | Key Code Entities |
| :--- | :--- | :--- |
| **Startup & CLI** | Entry point, argument parsing, and environment setup. | `start.py`, `octobot/cli.py` [octobot/cli.py:18-51]() |
| **Config System** | Validates and manages user settings, profiles, and .env overrides. | `octobot/configuration_manager.py`, `octobot_commons/configuration.py` [octobot/octobot.py:72-74]() |
| **Exchange Layer** | Interfaces with CCXT and manages WebSocket/REST feeds. | `octobot_trading/api.py`, `octobot/producers/exchange_producer.py` [octobot/octobot.py:137-138]() |
| **Evaluators** | Analyzes data (TA, Social, AI) to produce signals. | `octobot/producers/evaluator_producer.py` [octobot/octobot.py:139-140]() |
| **Trading Engine** | Manages orders, portfolios, and trading mode logic. | `octobot_trading/`, `octobot/automation.py` [octobot/octobot.py:166]() |
| **Tentacles** | Plugin system for strategies, evaluators, and exchange overrides. | `octobot_tentacles_manager/`, `octobot/commands.py` [octobot/commands.py:34-40]() |

**Diagram: Data Flow and Inter-Module Communication**
This diagram illustrates how data flows from an exchange through internal producers to trigger a trade decision.

```mermaid
graph LR
    node_exchange["Exchange (CCXT/WS)"]
    node_producer_ex["octobot.producers.ExchangeProducer"]
    node_chan["octobot.octobot_channel_consumer.OctoBotChannelGlobalConsumer"]
    node_producer_eval["octobot.producers.EvaluatorProducer"]
    node_automation["octobot.automation.Automation / Trading Mode"]
    node_trader["octobot_trading.api (Trader)"]

    node_exchange -- "Raw Data" --> node_producer_ex
    node_producer_ex -- "Publish" --> node_chan
    node_chan -- "Market Update" --> node_producer_eval
    node_producer_eval -- "Signals" --> node_chan
    node_chan -- "Decision" --> node_automation
    node_automation -- "Execute Order" --> node_trader
    node_trader -- "API Call" --> node_exchange
```
**Sources:** [octobot/octobot.py:133-149](), [octobot/cli.py:70-85](), [octobot/octobot.py:166](), [octobot/octobot_channel_consumer.py:20-35]()

---

### Detailed Exploration

To dive deeper into specific parts of the OctoBot codebase, refer to the following child pages:

*   **[Getting Started & Installation](#1.1)**: Instructions on environment setup (Python 3.13), Docker usage, and the initial configuration flow [CHANGELOG.md:40-41](), [README.md:36](), [setup.py:50]().
*   **[Configuration System](#1.2)**: Details on `config.json`, profile management, and how `ConfigurationManager` handles overrides and health checks [octobot/cli.py:123-131](), [octobot/octobot.py:72-74]().
*   **[CLI & Startup Entrypoints](#1.3)**: Breakdown of `start.py` and the various operational modes like backtesting, simulation, and node mode [octobot/cli.py:70-85](), [start.py:20-21](), [octobot/commands.py:51-84]().

**Sources:** [octobot/cli.py:18-68](), [octobot/constants.py:27-32](), [CHANGELOG.md:9-56](), [setup.py:18-88]()

---

