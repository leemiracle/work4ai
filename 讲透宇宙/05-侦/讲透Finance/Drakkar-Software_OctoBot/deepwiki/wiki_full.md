# Page: OctoBot Overview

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

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [BUILD](BUILD)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker-compose.https.yml](docker-compose.https.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/README.md](docker/README.md)
- [docker/docker-entrypoint.sh](docker/docker-entrypoint.sh)
- [docker/tunnel.sh](docker/tunnel.sh)
- [full_requirements.txt](full_requirements.txt)
- [octobot/__init__.py](octobot/__init__.py)
- [octobot/cli.py](octobot/cli.py)
- [octobot/commands.py](octobot/commands.py)
- [octobot/configuration_manager.py](octobot/configuration_manager.py)
- [octobot/constants.py](octobot/constants.py)
- [packages/tentacles_manager/tests/configuration/test_tentacle_configuration.py](packages/tentacles_manager/tests/configuration/test_tentacle_configuration.py)
- [packages/tentacles_manager/tests/conftest.py](packages/tentacles_manager/tests/conftest.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tests/unit_tests/community/test_community_tentacles_package.py](tests/unit_tests/community/test_community_tentacles_package.py)
- [tests/unit_tests/community/test_tentacles_packages.py](tests/unit_tests/community/test_tentacles_packages.py)
- [tests/unit_tests/test_cli.py](tests/unit_tests/test_cli.py)
- [tests/unit_tests/test_configuration_manager.py](tests/unit_tests/test_configuration_manager.py)
- [tests/unit_tests/test_octobot_version.py](tests/unit_tests/test_octobot_version.py)
- [tests/unit_tests/updater/test_updater.py](tests/unit_tests/updater/test_updater.py)

</details>



This page provides technical documentation for the installation and initialization of OctoBot. It covers the various distribution methods, environment requirements, and the containerization strategy used to deploy the bot.

## Installation Methods

OctoBot can be installed through several channels depending on the target environment. As of version 3.0.0-beta1, OctoBot requires **Python 3.13 or 3.12** [CHANGELOG.md:40-41]().

### 1. Docker Installation (Recommended)
The Docker implementation provides a containerized environment using a multi-stage build process based on `python:3.13-slim-trixie` [Dockerfile:1-32]().

*   **Standard Deployment**: Uses `docker-compose.yml` to define the `octobot` service and a `watchtower` service for automated updates [docker-compose.yml:3-21]().
*   **Image Variants**: Official images are available as `drakkarsoftware/octobot:stable` [docker-compose.yml:5]().
*   **Volumes**: Persistent data is stored in host directories mapped to the container: `/octobot/logs`, `/octobot/backtesting`, `/octobot/tentacles`, and `/octobot/user` [Dockerfile:68-71]().
*   **Cloudflare Tunnel**: The Docker entrypoint includes `tunnel.sh` which can automatically set up a `cloudflared` tunnel if a `CLOUDFLARE_TOKEN` environment variable is provided [docker/tunnel.sh:14-26]().

#### Docker Deployment Flow
The following diagram illustrates how the Docker environment initializes and maps internal components to the host system.

**OctoBot Docker Initialization Flow**
```mermaid
graph TD
    subgraph "Host_System"
        HostEnv["Host Environment Variables"] -- "Injects" --> DockerCompose[("docker-compose.yml")]
        HostVolumes[("Host Volumes")] -- "Mounts" --> OctoBotContainer["OctoBot Container"]
    end

    subgraph "OctoBot_Container"
        DockerEntrypoint["docker-entrypoint.sh"] -- "Checks for" --> OCTOBOT_CONFIG_VAR["OCTOBOT_CONFIG environment variable"]
        OCTOBOT_CONFIG_VAR -- "If present, writes to" --> UserConfigJson["/octobot/user/config.json"]
        DockerEntrypoint -- "Calls" --> TunnelScript["tunnel.sh"]
        DockerEntrypoint -- "Executes" --> OctoBotBinary["OctoBot Binary"]
    end

    subgraph "Code_Entities"
        OctoBotBinary -- "Alias for" --> OctoBotCLI["octobot.cli:main()"]
        OctoBotCLI -- "Uses" --> OctoBotConstants["octobot.constants"]
    end
```
Sources: [docker-compose.yml:1-21](), [docker/docker-entrypoint.sh:1-18](), [docker/tunnel.sh:1-26](), [Dockerfile:1-78]()

### 2. Python & Pip Installation
OctoBot is distributed as a Python package on PyPI [README.md:2-3](). 

*   **Installation Types**: 
    *   **Minimal**: `pip install octobot` installs core dependencies defined in `requirements.txt` [setup.py:70]().
    *   **Full**: `pip install octobot[full]` installs additional requirements for the web interface and advanced services [setup.py:71-73](), [CHANGELOG.md:74-75]().
*   **Entry Point**: The installation registers a console script `OctoBot` pointing to `octobot.cli:main` [setup.py:75-79]().
*   **Minimal Libs Mode**: Users can start OctoBot with `USE_MINIMAL_LIBS=true` to reduce memory footprint [CHANGELOG.md:79](), [setup.py:26]().

Sources: [setup.py:1-88](), [requirements.txt:1-30](), [CHANGELOG.md:40-89]()

---

## Environment & Configuration Initialization

### Data Persistence & Pathing
OctoBot uses `octobot/constants.py` to define the environment. It loads variables from a `.env` file using `python-dotenv` [octobot/constants.py:34-36]().

| Directory | Purpose | Source Reference |
| :--- | :--- | :--- |
| `/octobot/user` | Contains `config.json` and `wallets.json`. | [octobot/constants.py:132-135]() |
| `/octobot/tentacles` | Stores installed plugins and strategies. | [Dockerfile:70]() |
| `/octobot/logs` | Standard output and error logs. | [Dockerfile:69]() |
| `/octobot/backtesting` | Historical data and backtesting results. | [Dockerfile:68]() |

### Networking & External Access
OctoBot exposes its web interface on port `5001` by default [Dockerfile:73]().
*   **Health Check**: The Docker image includes a health check that queries `http://127.0.0.1:5001` every 15 seconds [Dockerfile:75-76]().
*   **Cloud Integration**: OctoBot connects to `https://www.octobot.cloud` for community features and updates [octobot/constants.py:39]().

Sources: [octobot/constants.py:1-140](), [Dockerfile:68-78](), [docker-compose.yml:11-13]()

---

## Startup Sequence & Disclaimer Flow

When the bot starts, it follows a strict initialization sequence managed by the CLI entry point.

**Startup Code Entity Mapping**
```mermaid
sequenceDiagram
    participant OS as "OS / Docker"
    participant CLI as "octobot.cli:main()"
    participant CONST as "octobot.constants"
    participant CONFIG_MGR as "octobot.configuration_manager"
    participant DISCLAIMER as "octobot.disclaimer"
    participant LOGGER as "octobot.logger"
    participant OCTOBOT_CLASS as "octobot.octobot.OctoBot"
    
    OS->>CLI: Executes "OctoBot" command (e.g., `start.py` or `octobot`)
    CLI->>LOGGER: init_logger()
    CLI->>CONST: Load environment variables from .env [octobot/constants.py:34-36]()
    CLI->>CONFIG_MGR: _create_startup_config() [octobot/cli.py:134]()
    CONFIG_MGR->>CONFIG_MGR: Checks if config.json exists [octobot/cli.py:137]()
    alt Config file missing or empty
        CONFIG_MGR->>CONFIG_MGR: init_config(config_file, default_config_file) [octobot/cli.py:151-154]()
        CONFIG_MGR->>CONFIG_MGR: Copies default config to user config path [octobot/configuration_manager.py:131-133]()
    end
    CONFIG_MGR->>CONFIG_MGR: Reads configuration [octobot/cli.py:155-157]()
    CLI->>DISCLAIMER: _log_terms_if_unaccepted(config, logger) [octobot/cli.py:87]()
    DISCLAIMER->>LOGGER: Logs disclaimer if not accepted [octobot/cli.py:90-97]()
    CLI->>OCTOBOT_CLASS: Instantiates OctoBot (or OctoBotNode) [octobot/cli.py:48-49]()
    CLI->>CLI: Launches Web/Telegram Services (if enabled)
```

### Disclaimer and Acceptance
OctoBot is "distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY" [octobot/constants.py:9-12](). Acceptance of the disclaimer is a prerequisite for trading. The CLI checks this via `_log_terms_if_unaccepted` [octobot/cli.py:87-97](). If the bot is started via Docker with the `OCTOBOT_CONFIG` environment variable, the entrypoint script writes this directly to `user/config.json` before execution [docker/docker-entrypoint.sh:7-9]().

### Configuration Initialization
The `configuration_manager.init_config` function handles the creation of the initial `config.json` by copying from `constants.DEFAULT_CONFIG_FILE` [octobot/configuration_manager.py:117-136](). The CLI utilizes `_create_startup_config` to ensure profiles are correctly selected or created upon first run [octobot/cli.py:134-162]().

Sources: [octobot/constants.py:9-12](), [docker/docker-entrypoint.sh:7-9](), [octobot/cli.py:87-162](), [octobot/configuration_manager.py:117-136]()

---

## Developer Environment Setup

For developers contributing to OctoBot, the codebase uses the **Pants** build system to manage multi-package architecture and dependencies.

### 1. Build System (Pants)
The project is structured into multiple packages under the `packages/` directory.
*   **Python Version**: Strictly pinned to `>=3.13` in the build and setup configuration [setup.py:50](), [setup.py:86]().
*   **Distribution**: The bot is versioned at `3.0.0-beta1` [octobot/__init__.py:19]().

### 2. Dependency Management
*   **Virtual Environment**: A local venv is recommended. The Dockerfile demonstrates creating one at `/opt/venv` and installing the wheel [Dockerfile:26-30]().
*   **Setuptools**: Pinned to `79.0.1` to avoid breaking `easy_install` functionality in newer versions [requirements.txt:6-7]().
*   **Minimal Libs**: Developers can exclude data files when building wheels with minimal libs [setup.py:26-28]().

### 3. CI/CD Pipeline
The GitHub Actions workflow (`OctoBot-CI`) automates building wheels and running tests [README.md:6]().
*   **Entry Points**: The CLI entry point is defined in `setup.py` as `octobot.cli:main` [setup.py:75-79]().
*   **Testing**: Pytest is used for the test suite defined in the `tests` directory [setup.py:67-68]().

Sources: [setup.py:1-88](), [octobot/__init__.py:17-21](), [requirements.txt:1-30](), [Dockerfile:26-30](), [CHANGELOG.md:1-21]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [full_requirements.txt](full_requirements.txt)
- [octobot/cli.py](octobot/cli.py)
- [octobot/commands.py](octobot/commands.py)
- [octobot/config/config_schema.json](octobot/config/config_schema.json)
- [octobot/config/default_config.json](octobot/config/default_config.json)
- [octobot/config/profile_schema.json](octobot/config/profile_schema.json)
- [octobot/configuration_manager.py](octobot/configuration_manager.py)
- [octobot/constants.py](octobot/constants.py)
- [packages/commons/octobot_commons/configuration/configuration.py](packages/commons/octobot_commons/configuration/configuration.py)
- [packages/commons/octobot_commons/constants.py](packages/commons/octobot_commons/constants.py)
- [packages/commons/octobot_commons/profiles/profile_data_import.py](packages/commons/octobot_commons/profiles/profile_data_import.py)
- [packages/commons/octobot_commons/profiles/profile_storage.py](packages/commons/octobot_commons/profiles/profile_storage.py)
- [packages/commons/octobot_commons/profiles/profile_types/profile.py](packages/commons/octobot_commons/profiles/profile_types/profile.py)
- [packages/commons/octobot_commons/user_root_folder_provider.py](packages/commons/octobot_commons/user_root_folder_provider.py)
- [packages/commons/tests/configuration/test_configuration.py](packages/commons/tests/configuration/test_configuration.py)
- [packages/commons/tests/profiles/test_profile.py](packages/commons/tests/profiles/test_profile.py)
- [packages/commons/tests/profiles/test_profile_data_import.py](packages/commons/tests/profiles/test_profile_data_import.py)
- [packages/commons/tests/profiles/test_profile_storage.py](packages/commons/tests/profiles/test_profile_storage.py)
- [packages/commons/tests/test_user_root_folder_provider.py](packages/commons/tests/test_user_root_folder_provider.py)
- [packages/node/tests/scheduler/test_generic_process_octobot.py](packages/node/tests/scheduler/test_generic_process_octobot.py)
- [packages/tentacles/Services/Interfaces/web_interface/models/configuration.py](packages/tentacles/Services/Interfaces/web_interface/models/configuration.py)
- [packages/tentacles/Services/Interfaces/web_interface/templates/profile.html](packages/tentacles/Services/Interfaces/web_interface/templates/profile.html)
- [packages/tentacles/Services/Interfaces/web_interface/templates/profiles_selector.html](packages/tentacles/Services/Interfaces/web_interface/templates/profiles_selector.html)
- [packages/tentacles/Services/Interfaces/web_interface/tests/test_configuration_models.py](packages/tentacles/Services/Interfaces/web_interface/tests/test_configuration_models.py)
- [packages/tentacles/profiles/itm_predictions_market/profile.json](packages/tentacles/profiles/itm_predictions_market/profile.json)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tests/unit_tests/test_cli.py](tests/unit_tests/test_cli.py)

</details>



OctoBot utilizes a multi-layered configuration pipeline designed to handle complex trading parameters, exchange credentials, and strategy profiles. The system ensures data integrity through JSON schema validation, supports dynamic overrides via environment variables, and manages state transitions between "startup" and "edited" configurations.

## Configuration Architecture

The core of the system is the `ConfigurationManager`, which acts as a central repository for different configuration "elements" (such as the main bot config and the tentacles setup config).

### Key Classes and Roles

- **`ConfigurationManager`**: Manages a dictionary of `ConfigurationElement` objects. It provides methods to retrieve or update both the `startup_config` (the state when the bot launched) and the `edited_config` (modifications made during runtime via the UI) [octobot/configuration_manager.py:34-56]().
- **`ConfigurationElement`**: A data wrapper that holds the current `config` and maintains deep copies for `startup_config` and `edited_config` to track changes and allow for "reset to startup" functionality [octobot/configuration_manager.py:57-63]().
- **`Configuration` (octobot_commons)**: The underlying class responsible for file I/O, reading from disk, and saving updates to the filesystem. It is imported and utilized by the manager [octobot/configuration_manager.py:21]().
- **`OctoBot` Class**: Initializes the `ConfigurationManager` and adds the primary `config.json` as the first element [octobot/octobot.py:72-73]().

### Configuration Data Flow

The following diagram illustrates how configuration is loaded, validated, and managed within the OctoBot lifecycle.

**Configuration Pipeline Flow**
```mermaid
graph TD
    subgraph "Storage Layer"
        A["config.json"] --> B["Configuration.read()"]
        C["default_config.json"] -.->|"Fallback if missing"| B
    end

    subgraph "Validation & Initialization"
        B --> D["JSON Schema Validation"]
        D --> E["config_health_check()"]
        E --> F["ConfigurationManager.add_element()"]
    end

    subgraph "Entity Space"
        F --> G["ConfigurationElement: 'config'"]
        G --> H["startup_config (Deep Copy)"]
        G --> I["edited_config (Deep Copy)"]
    end

    subgraph "External Overrides"
        J["Environment Variables / .env"] -->|Override| B
    end

    I -->|Web UI Updates| K["ConfigurationManager.set_edited_config()"]
```
**Sources:** [octobot/configuration_manager.py:34-63](), [octobot/cli.py:123-132](), [octobot/cli.py:134-162](), [octobot/constants.py:34-36]()

---

## Configuration Files and Schemas

OctoBot uses standard JSON files to define bot behavior. The `Configuration` class ensures these files adhere to defined structures.

| File | Purpose | Source |
| :--- | :--- | :--- |
| `config.json` | The active user configuration stored in the user folder. | [octobot/cli.py:124-125]() |
| `default_config.json` | Template used to initialize new installations if `config.json` is missing. | [octobot/configuration_manager.py:119]() |
| `config_schema.json` | JSON Schema for validating the main configuration structure. | [octobot/config/config_schema.json:1-144]() |
| `profile_schema.json` | JSON Schema for validating trading profiles (strategy bundles). | [octobot/config/profile_schema.json:1-197]() |
| `.env` | Environment variable file loaded at startup for infrastructure settings. | [octobot/constants.py:35-36]() |

### Health Checks and Security
During the initialization phase, `config_health_check` performs critical adjustments to ensure the bot is in a valid state:
1.  **Encryption**: Sensitive keys (API keys, secrets) are checked and encrypted if they are currently in plain text using `handle_encrypted_value` [octobot/configuration_manager.py:68-78]().
2.  **Conflict Resolution**: Prevents simultaneous activation of a real trader and a trader simulator. If both are enabled, the simulator is automatically deactivated [octobot/configuration_manager.py:79-88]().
3.  **Trader Status Validation**: Logs an error if neither the real trader nor the simulator is active, as this prevents the bot from performing any trading actions [octobot/configuration_manager.py:97-103]().

**Sources:** [octobot/configuration_manager.py:65-116](), [octobot/cli.py:157-158]()

---

## Profiles System

Profiles allow users to bundle specific sets of trading parameters (currencies, exchanges, and trading modes) into interchangeable units.

- **Profile Selection**: The bot identifies the active profile via the configuration. If no profile is selected, it ensures one is set during startup [octobot/cli.py:157-162]().
- **Default Profiles**: When initializing, OctoBot can set a default profile based on the `default_config.json` content [octobot/configuration_manager.py:138-149]().
- **Profile Overrides**: When a profile is active, its specific strategy settings override the global defaults in the `Configuration` object [octobot/cli.py:155]().
- **Schema Enforcement**: Profiles must adhere to the `profile_schema.json` which defines properties for `crypto-currencies`, `exchanges`, `trader`, and `trading` logic [octobot/config/profile_schema.json:46-195]().

**Sources:** [octobot/cli.py:134-162](), [octobot/configuration_manager.py:138-149](), [octobot/config/profile_schema.json:1-197]()

---

## Environment Variable Overrides

OctoBot supports overriding configuration values via environment variables, which is critical for Docker and distributed node deployments.

### Key Environment Variables
- **Dotenv Support**: The bot loads variables from a `.env` file at the path specified by `DOTENV_PATH` [octobot/constants.py:35-36]().
- **Tentacles Management**: `ENV_TENTACLES_URL`, `ENV_TENTACLES_REPOSITORY`, and `ENV_TENTACLES_PACKAGES_SOURCE` control where the bot fetches its plugins [octobot/configuration_manager.py:151-165]().
- **Wallet Storage**: `OCTOBOT_WALLET_STORAGE_BACKEND` determines if wallets are read from `config.json`, a dedicated `wallets.json`, or the `OCTOBOT_NODE_WALLETS` environment variable [octobot/constants.py:131-136]().
- **Infrastructure**: Variables like `COMMUNITY_BACKEND_URL` and `SYNC_SERVER_URL` define how the bot communicates with external OctoBot services [octobot/constants.py:79-114]().

**Sources:** [octobot/constants.py:34-140](), [octobot/configuration_manager.py:151-165]()

---

## Code Entity Mapping

The following diagram maps configuration concepts to the specific classes and methods that implement them.

**Configuration Entity Mapping**
```mermaid
classDiagram
    class ConfigurationManager {
        +configuration_elements: dict
        +add_element(key, element, has_dict)
        +get_edited_config(key, dict_only)
        +get_startup_config(key, dict_only)
    }
    class ConfigurationElement {
        +config: any
        +startup_config: any
        +edited_config: any
        +has_dict: bool
    }
    class OctoBot {
        +configuration_manager: ConfigurationManager
        +initialize()
    }
    class CLI_Startup {
        +update_config_with_args(starting_args, config, logger)
        +_create_startup_config(logger, default_config_file)
    }
    class ConfigHealthCheck {
        +config_health_check(config, in_backtesting)
    }

    OctoBot "1" *-- "1" ConfigurationManager : owns
    ConfigurationManager "1" *-- "n" ConfigurationElement : contains
    CLI_Startup ..> ConfigurationManager : initializes
    ConfigHealthCheck ..> ConfigurationManager : validates
```
**Sources:** [octobot/configuration_manager.py:34-63](), [octobot/octobot.py:72-74](), [octobot/cli.py:70-85](), [octobot/cli.py:134-162]()

---

## Startup and Runtime Pipeline

The configuration lifecycle follows a strict sequence during the `octobot.cli` execution:

1.  **CLI Argument Parsing**: Arguments like `--simulate` or `--backtesting` are parsed [octobot/cli.py:71-85]().
2.  **Config Initialization**: If `config.json` is missing, `init_config` copies the `default_config.json` [octobot/cli.py:151-154]().
3.  **Schema Validation**: The `Configuration` object validates the file against `config_schema.json` [octobot/cli.py:128]() and `profile_schema.json` [octobot/cli.py:129]().
4.  **Argument Overrides**: `update_config_with_args` modifies the in-memory config based on CLI flags (e.g., forcing simulator mode or setting risk levels) [octobot/cli.py:70-85]().
5.  **Health Check**: `config_health_check` ensures encryption and resolves trader conflicts [octobot/configuration_manager.py:65-116]().
6.  **OctoBot Initialization**: The final config is passed to the `OctoBot` class, which populates the `ConfigurationManager` [octobot/octobot.py:60-74]().

**Sources:** [octobot/cli.py:70-162](), [octobot/octobot.py:60-74](), [octobot/configuration_manager.py:65-116]()

---

# Page: CLI & Startup Entrypoints

# CLI & Startup Entrypoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [full_requirements.txt](full_requirements.txt)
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
- [packages/commons/octobot_commons/dsl_interpreter/operators/process_bound_operator_mixin.py](packages/commons/octobot_commons/dsl_interpreter/operators/process_bound_operator_mixin.py)
- [packages/commons/octobot_commons/managed_child_process_registry.py](packages/commons/octobot_commons/managed_child_process_registry.py)
- [packages/commons/octobot_commons/os_util.py](packages/commons/octobot_commons/os_util.py)
- [packages/commons/octobot_commons/process_util.py](packages/commons/octobot_commons/process_util.py)
- [packages/commons/tests/test_managed_child_process_registry.py](packages/commons/tests/test_managed_child_process_registry.py)
- [packages/commons/tests/test_os_util.py](packages/commons/tests/test_os_util.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [start.py](start.py)
- [tests/unit_tests/test_cli.py](tests/unit_tests/test_cli.py)
- [tests/unit_tests/test_commands.py](tests/unit_tests/test_commands.py)

</details>



OctoBot is a modular trading system that can be launched in various operational modes. The startup sequence is managed by a hierarchy of scripts and modules that handle argument parsing, environment validation, configuration loading, and the eventual initialization of the `OctoBot` runtime or specialized command handlers.

## Startup Entrypoint: `start.py`

The primary entrypoint for the application is `start.py` located in the root directory. Its sole responsibility is to pass command-line arguments to the core CLI logic.

| Component | Responsibility |
| :--- | :--- |
| `start.py` | Minimal wrapper that calls `octobot.cli.main` with `sys.argv` [start.py:18-21](). |
| `octobot/cli.py` | Core startup logic, argument parsing, and environment setup [octobot/cli.py:16-64](). |
| `octobot/commands.py` | High-level operational commands (tentacle management, encryption, optimization) [octobot/commands.py:17-45](). |

**Sources:** [start.py:1-22](), [octobot/cli.py:1-64](), [octobot/commands.py:1-45]()

## CLI Argument Parsing & Operational Modes

OctoBot uses `argparse` to define its operational modes. These modes dictate whether the bot trades live, simulates trades, or performs maintenance tasks like updating tentacles.

### Startup Flow Diagram
The following diagram illustrates the flow from the shell command to the instantiation of the bot or execution of a command.

```mermaid
graph TD
    START["start.py (Entrypoint)"] --> MAIN["octobot.cli.main()"]
    MAIN --> PARSE["argparse.ArgumentParser"]
    
    PARSE --> TENTACLES_CMD{"--tentacles?"}
    TENTACLES_CMD -- "Yes" --> T_MGR["commands.call_tentacles_manager()"]
    
    TENTACLES_CMD -- "No" --> OPT_CMD{"--optimizer?"}
    OPT_CMD -- "Yes" --> OPT_RUN["commands.start_strategy_optimizer()"]
    
    TENTACLES_CMD -- "No" --> NODE_MODE{"--node?"}
    NODE_MODE -- "Yes" --> NODE_RUN["octobot_node_class.OctoBotNode()"]
    
    NODE_MODE -- "No" --> BOT_START["octobot.cli.run_octobot()"]
    
    subgraph "Operational Modes"
    BOT_START --> MODE_LIVE["Live Trading (Default)"]
    BOT_START --> MODE_SIM["Simulation (--simulate)"]
    BOT_START --> MODE_BT["Backtesting (--backtesting)"]
    end
```
**Sources:** [octobot/cli.py:18-55](), [octobot/commands.py:50-57](), [octobot/commands.py:77-83](), [octobot/cli.py:46-49]()

### Argument Mapping to Configuration
The function `update_config_with_args` translates CLI flags into internal configuration overrides [octobot/cli.py:70-86]().

| CLI Argument | Config Impact | Description |
| :--- | :--- | :--- |
| `--backtesting` | `config[CONFIG_BACKTESTING][CONFIG_ENABLED_OPTION] = True` | Disables live trader, enables simulator and backtesting engine [octobot/cli.py:71-78](). |
| `--simulate` | `config[CONFIG_TRADER][CONFIG_ENABLED_OPTION] = False` | Enables `ExchangeSimulator` for risk-free paper trading [octobot/cli.py:79-82](). |
| `--risk` | `config[CONFIG_TRADING][CONFIG_TRADER_RISK]` | Overrides the risk level (0.0 to 1.0) for position sizing [octobot/cli.py:83-85](). |
| `--encrypter` | N/A | Launches an interactive utility to encrypt exchange API keys [octobot/commands.py:61-70](). |

**Sources:** [octobot/cli.py:70-86](), [octobot/commands.py:61-75]()

## Startup Sequence Implementation

The startup sequence in `octobot/cli.py` follows a strict protocol to ensure the environment is valid before the `OctoBot` class is instantiated.

### 1. Environment & Configuration Loading
The bot loads the `config.json` and associated profiles via `_create_configuration` [octobot/cli.py:123-131](). If no configuration exists, it initializes a default one using `configuration_manager.init_config()` [octobot/cli.py:151-154](). It identifies the running environment (Cloud vs Self-hosted) via `constants.IS_CLOUD_ENV` and platform via `os_util.get_current_platform()` [octobot/cli.py:113-118]().

### 2. Disclaimer and Terms
OctoBot checks if the user has accepted the terms of use via `config.accepted_terms()`. If not, it logs the `disclaimer.DISCLAIMER` text to the console [octobot/cli.py:87-95]().

### 3. Tentacle Verification & Repair
OctoBot enforces version compatibility between the core and its "tentacles" (plugins).
- **Update Check:** The bot verifies if tentacles are up to date with the current `constants.VERSION` [octobot/commands.py:121-122]().
- **Repair:** If a mismatch is found or if required by the selected profile, it triggers `update_or_repair_tentacles_if_necessary` [octobot/commands.py:117-155]().

### 4. Bot Initialization
The `OctoBot` class is instantiated with the loaded configuration [octobot/octobot.py:54-61](). During its `initialize()` phase, it:
1.  Ensures clock synchronization via `_ensure_clock()` [octobot/octobot.py:122]().
2.  Initializes the `Initializer` and `TaskManager` [octobot/octobot.py:105-106]().
3.  Creates and starts producers (Exchange, Evaluator, Interface, ServiceFeed) [octobot/octobot.py:128-129]().

### Startup Entity Mapping
This diagram maps the natural language startup steps to the specific code entities responsible for them.

```mermaid
classDiagram
    class start_py {
        +main(args)
    }
    class cli_py {
        +_create_startup_config()
        +_create_configuration()
        +update_config_with_args()
    }
    class commands_py {
        +update_or_repair_tentacles_if_necessary()
        +start_strategy_optimizer()
        +exchange_keys_encrypter()
    }
    class ConfigurationManager {
        +init_config()
        +config_health_check()
    }
    class OctoBot {
        +initialize()
        +create_producers()
        +start_producers()
    }

    start_py --> cli_py : calls main()
    cli_py --> ConfigurationManager : initializes config
    cli_py --> commands_py : checks tentacles/updates
    cli_py --> OctoBot : instantiates & starts
```
**Sources:** [octobot/cli.py:134-162](), [octobot/octobot.py:120-131](), [octobot/commands.py:117-155](), [octobot/configuration_manager.py:117-125]()

## Special Entrypoints

### Strategy Optimizer
Launched via `--optimizer`, this mode bypasses standard trading. It uses `strategy_optimizer_api` to run genetic algorithms or backtesting suites to find optimal parameters for a given strategy [octobot/commands.py:78-84]().

### Tentacles Manager
Launched via the `tentacles` command. It uses `tentacles_manager_cli` to handle installation, uninstallation, and updates of tentacle packages from the official repositories [octobot/commands.py:51-58]().

### OctoBot Node (Distributed Mode)
The latest release runs in **node mode** by default [README.md:15-17](). In this mode, `octobot_node_class` is used as the orchestrator, acting as a backend for the new OctoBot interface [CHANGELOG.md:11-12](). This allows users to start multiple bot instances from a single node [CHANGELOG.md:22]().

### Task Management & Shutdown
The `TaskManager` manages the lifecycle of the bot's asynchronous tasks [octobot/task_manager.py:35-40](). It handles the creation of the `asyncio` event loop [octobot/task_manager.py:57-59]() and ensures a clean shutdown by cancelling tools and closing community sessions [octobot/task_manager.py:98-140]().

**Sources:** [octobot/cli.py:46-49](), [octobot/commands.py:51-58](), [octobot/commands.py:78-84](), [octobot/task_manager.py:35-140](), [README.md:15-21](), [CHANGELOG.md:9-23]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD](BUILD)
- [octobot/__init__.py](octobot/__init__.py)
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
- [start.py](start.py)
- [tests/unit_tests/community/test_community_tentacles_package.py](tests/unit_tests/community/test_community_tentacles_package.py)
- [tests/unit_tests/community/test_tentacles_packages.py](tests/unit_tests/community/test_tentacles_packages.py)
- [tests/unit_tests/test_configuration_manager.py](tests/unit_tests/test_configuration_manager.py)
- [tests/unit_tests/test_octobot_version.py](tests/unit_tests/test_octobot_version.py)
- [tests/unit_tests/updater/test_updater.py](tests/unit_tests/updater/test_updater.py)

</details>



The OctoBot core architecture is built on an asynchronous, event-driven foundation designed to handle high-frequency market data and complex trading strategies concurrently. At its heart, the system utilizes a centralized `OctoBot` instance that orchestrates lifecycle management, inter-module communication via a pub/sub channel system, and a "Producer/Consumer" pattern for data flow.

### The OctoBot Class

The `OctoBot` class [octobot/octobot.py:54-119]() serves as the central hub of the application. It initializes all major components, manages the configuration state through the `ConfigurationManager` [octobot/octobot.py:72-73](), and maintains the global `OctoBotChannel` via the `OctoBotChannelGlobalConsumer` [octobot/octobot.py:90]().

**Key Responsibilities:**
*   **State Management:** Tracks bot initialization status, start time, and unique `bot_id` [octobot/octobot.py:62-93]().
*   **Component Orchestration:** Houses the `Initializer`, `TaskManager`, and the four primary Producers (Exchange, Evaluator, Interface, and Service Feed) [octobot/octobot.py:105-115]().
*   **API Access:** Provides an `OctoBotAPI` instance [octobot/octobot.py:96]() for internal and external requests to the running bot.
*   **Automation:** Orchestrates the `Automation` engine for event-based triggers [octobot/octobot.py:166]().

### High-Level Component Interaction

The following diagram illustrates how the core entities relate to the runtime environment and the communication bus.

**System Component Map**
```mermaid
graph TD
    subgraph "Runtime_Environment"
        TM["TaskManager [octobot/task_manager.py]"]
        Loop["asyncio_Event_Loop"]
    end

    subgraph "Core_Hub"
        OB["OctoBot_Class [octobot/octobot.py]"]
        Init["Initializer [octobot/initializer.py]"]
        CM["ConfigurationManager [octobot/configuration_manager.py]"]
        API["OctoBotAPI [octobot/octobot_api.py]"]
    end

    subgraph "Communication_Bus"
        GC["OctoBotChannelGlobalConsumer [octobot/octobot_channel_consumer.py]"]
        Chan["OctoBot_Channel_PubSub"]
    end

    OB --> TM
    OB --> Init
    OB --> CM
    OB --> API
    TM --> Loop
    OB --> GC
    GC --> Chan
    
    Chan -.->|"Events/Data"| Producers["Producers [octobot/producers/]"]
```
**Sources:** [octobot/octobot.py:54-117](), [octobot/task_manager.py:35-56](), [octobot/initializer.py:23-30](), [octobot/octobot_api.py:40-46]()

---

### OctoBot Lifecycle & Task Manager
The bot's execution is managed by the `TaskManager` [octobot/task_manager.py:35](), which encapsulates the `asyncio` event loop. It handles the transition from synchronous startup (CLI) to the asynchronous runtime via `run_forever` [octobot/task_manager.py:84-97](). The `Initializer` [octobot/initializer.py:23]() handles the sequential setup of databases, tentacle configurations, and internal communication channels before the bot starts processing market data. The bot enters a "ready" state only after `initialize()` [octobot/octobot.py:120-132]() completes.

For details, see [OctoBot Lifecycle & Task Manager](#2.1).

**Sources:** [octobot/task_manager.py:57-97](), [octobot/initializer.py:23-57](), [octobot/octobot.py:120-132]()

---

### Producer & Consumer Architecture
OctoBot uses a specialized Producer pattern to decouple data acquisition from data processing. 
*   **Producers:** Classes such as `ExchangeProducer` [octobot/octobot.py:137](), `EvaluatorProducer` [octobot/octobot.py:139](), `InterfaceProducer` [octobot/octobot.py:140](), and `ServiceFeedProducer` [octobot/octobot.py:141]() publish events to the internal channel.
*   **Channels:** All data is published to the `OctoBotChannel` using the `send` method inherited from `OctoBotChannelProducer`.
*   **Consumers:** The `OctoBotChannelGlobalConsumer` [octobot/octobot.py:90]() manages subscribers that react to specific message types, such as market updates or signal changes.

For details, see [Producer & Consumer Architecture](#2.2).

**Sources:** [octobot/octobot.py:133-149](), [octobot/producers/exchange_producer.py:28-38](), [octobot/producers/evaluator_producer.py:27-39](), [octobot/producers/interface_producer.py:31-43](), [octobot/producers/service_feed_producer.py:29-40]()

---

### Async Logging & Monitoring
To prevent I/O blocking in the trading loop, OctoBot implements a non-blocking logging system. The `OctoBotChannelGlobalConsumer` attaches a dedicated logger consumer [octobot/octobot.py:134-136]() that listens to the internal channel via `init_octobot_chan_logger`. This allows the bot to broadcast system events and trading data—such as OHLCV updates, balance changes, and trade executions—across different interfaces simultaneously.

For details, see [Async Logging & Monitoring](#2.3).

**Sources:** [octobot/octobot.py:134-136](), [octobot/producers/evaluator_producer.py:49-49]()

---

### Code Entity Relationship
This diagram bridges the functional names to the specific classes and files responsible for the core execution.

**Core Entity Relationships**
```mermaid
classDiagram
    class OctoBot {
        +bot_id: str
        +global_consumer: OctoBotChannelGlobalConsumer
        +initialize()
        +create_producers()
    }
    class TaskManager {
        +async_loop: AbstractEventLoop
        +run_forever(coroutine)
        +stop_tasks()
    }
    class Initializer {
        +create(init_bot_storage)
    }
    class OctoBotChannelGlobalConsumer {
        +octobot_channel: OctoBotChannel
        +add_consumer(consumer)
        +initialize()
    }
    class ConfigurationManager {
        +add_element(key, element)
        +get_edited_config(key)
    }

    OctoBot "1" *-- "1" TaskManager : manages_loop
    OctoBot "1" *-- "1" Initializer : handles_setup
    OctoBot "1" *-- "1" OctoBotChannelGlobalConsumer : communicates_via
    OctoBot "1" *-- "1" ConfigurationManager : stores_state
    OctoBotChannelGlobalConsumer "1" o-- "n" OctoBotChannelProducer : receives_from
```
**Sources:** [octobot/octobot.py:54-117](), [octobot/task_manager.py:35-56](), [octobot/initializer.py:23-30](), [octobot/configuration_manager.py:1-40]()

---

# Page: OctoBot Lifecycle & Task Manager

# OctoBot Lifecycle & Task Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD](BUILD)
- [octobot/__init__.py](octobot/__init__.py)
- [octobot/initializer.py](octobot/initializer.py)
- [octobot/octobot.py](octobot/octobot.py)
- [octobot/octobot_api.py](octobot/octobot_api.py)
- [octobot/octobot_channel_consumer.py](octobot/octobot_channel_consumer.py)
- [octobot/producers/evaluator_producer.py](octobot/producers/evaluator_producer.py)
- [octobot/producers/exchange_producer.py](octobot/producers/exchange_producer.py)
- [octobot/producers/interface_producer.py](octobot/producers/interface_producer.py)
- [octobot/producers/service_feed_producer.py](octobot/producers/service_feed_producer.py)
- [octobot/storage/trading_metadata.py](octobot/storage/trading_metadata.py)
- [octobot/task_manager.py](octobot/task_manager.py)
- [packages/tentacles_manager/tests/configuration/test_tentacle_configuration.py](packages/tentacles_manager/tests/configuration/test_tentacle_configuration.py)
- [packages/tentacles_manager/tests/conftest.py](packages/tentacles_manager/tests/conftest.py)
- [start.py](start.py)
- [tests/unit_tests/community/test_community_tentacles_package.py](tests/unit_tests/community/test_community_tentacles_package.py)
- [tests/unit_tests/community/test_tentacles_packages.py](tests/unit_tests/community/test_tentacles_packages.py)
- [tests/unit_tests/test_configuration_manager.py](tests/unit_tests/test_configuration_manager.py)
- [tests/unit_tests/test_octobot_version.py](tests/unit_tests/test_octobot_version.py)
- [tests/unit_tests/updater/test_updater.py](tests/unit_tests/updater/test_updater.py)

</details>



This page provides a technical deep dive into the `OctoBot` class initialization sequence, the management of asynchronous tasks via `TaskManager`, and the supporting roles of the `Initializer` and `ConfigurationManager`.

## OctoBot Class & Initialization Sequence

The `OctoBot` class is the central orchestrator of the application. It manages the transition from configuration loading to a fully operational trading state [octobot/octobot.py:54-54]().

### Initialization Workflow
The lifecycle begins with the constructor `__init__`, which sets up basic identifiers and managers, followed by the asynchronous `initialize()` method which performs the heavy lifting.

1.  **Constructor (`__init__`)**:
    *   Assigns a unique `bot_id` using `uuid.uuid4()` [octobot/octobot.py:93-93]().
    *   Initializes the `ConfigurationManager` and adds the primary configuration [octobot/octobot.py:72-73]().
    *   Instantiates core components: `OctoBotChannelGlobalConsumer`, `Initializer`, and `TaskManager` [octobot/octobot.py:90-106]().
    *   Sets up `CommunityAuthentication` based on the configuration [octobot/octobot.py:86-87]().
2.  **`initialize()`**:
    *   **Clock Sync**: Ensures system clock accuracy via `_ensure_clock()` [octobot/octobot.py:122-122]().
    *   **Storage & Channels**: Calls `initializer.create(True)` to set up database storage and the `OctoBotChannel` [octobot/octobot.py:125-125]().
    *   **Producers**: Creates and starts the four main producers: `ExchangeProducer`, `EvaluatorProducer`, `InterfaceProducer`, and `ServiceFeedProducer` [octobot/octobot.py:128-129]().
    *   **Automation**: Initializes the `Automation` engine using the bot ID and tentacle configuration [octobot/octobot.py:166-166]().

### Initialization Data Flow
The following diagram maps the natural language initialization phases to the specific code entities involved.

**OctoBot Startup Sequence**
```mermaid
sequenceDiagram
    participant CLI as "octobot/cli.py"
    participant OB as "OctoBot Class"
    participant TM as "TaskManager"
    participant IM as "Initializer"
    participant PM as "Producers"

    CLI->>OB: "OctoBot(config)"
    OB->>IM: "Initializer(self)"
    OB->>TM: "TaskManager(self)"
    
    CLI->>TM: "run_forever(initialize())"
    TM->>OB: "initialize()"
    
    activate OB
    OB->>IM: "create(init_bot_storage=True)"
    IM->>IM: "databases.init_bot_storage()"
    IM->>OB: "global_consumer.initialize()"
    
    OB->>OB: "create_producers()"
    Note over OB, PM: "Creates Exchange, Evaluator, Interface, ServiceFeed Producers"
    
    OB->>OB: "start_producers()"
    OB->>PM: "evaluator_producer.run()"
    OB->>PM: "exchange_producer.run()"
    deactivate OB
```
**Sources:** [octobot/octobot.py:60-149](), [octobot/initializer.py:23-57](), [octobot/task_manager.py:78-97](), [start.py:20-21]()

---

## TaskManager & Asyncio Loop Management

The `TaskManager` is responsible for managing the `asyncio` event loop and the threading model [octobot/task_manager.py:35-40](). OctoBot typically runs its main logic in a dedicated background thread to keep the main thread available for certain OS signals or UI interactions.

### Key Responsibilities
*   **Loop Creation**: `init_async_loop()` creates a new `asyncio` event loop and attaches a custom exception handler [octobot/task_manager.py:57-59]().
*   **Thread Management**: `run_forever()` can launch the bot in a named "OctoBot Main Thread" using `threading.Thread` [octobot/task_manager.py:84-91]().
*   **Exception Handling**: The `_loop_exception_handler` catches unhandled task exceptions, formats tracebacks, and filters out ignorable errors defined in `ASYNC_IGNORED_ERROR_MESSAGES` [octobot/task_manager.py:166-175]().
*   **Thread Pool**: Manages a `ThreadPoolExecutor` via `create_pool_executor()` for running blocking synchronous code without freezing the event loop [octobot/task_manager.py:163-164]().

### Threading Model Logic
| Method | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `run_bot_in_thread` | Entry point for the thread | Calls `run_forever()` on the loop [octobot/task_manager.py:78-82]() |
| `run_in_main_asyncio_loop` | Thread-safe execution | Wraps `asyncio_tools.run_coroutine_in_asyncio_loop` [octobot/octobot_api.py:102-107]() |
| `run_in_async_executor` | Sync-to-Async bridge | Uses `executors.submit` [octobot/octobot_api.py:109-110]() |

**Sources:** [octobot/task_manager.py:35-175](), [octobot/octobot.py:106-106](), [octobot/octobot_api.py:102-110]()

---

## ConfigurationManager & Initializer

### ConfigurationManager
The `ConfigurationManager` handles the state of settings throughout the bot's life. It maintains three versions of every configuration element [octobot/octobot.py:72-73]().

1.  **`config`**: The original loaded state.
2.  **`startup_config`**: A deep copy representing the state at launch.
3.  **`edited_config`**: A copy that can be modified via the Web UI or API before being applied or saved.

### Initializer
The `Initializer` class focuses on the environment setup required before trading logic starts [octobot/initializer.py:23-26]():
*   **Tentacle Setup**: Loads `tentacles_setup_config` using `startup_config.get_active_tentacles_setup_config()` [octobot/initializer.py:33-34]().
*   **Storage**: Calls `databases.init_bot_storage` to prepare database files using a unique identifier from `trading_api.get_run_databases_identifier` [octobot/initializer.py:39-46]().
*   **Communication**: Triggers the initialization of the `OctoBotChannel` via `self.octobot.global_consumer.initialize()` [octobot/initializer.py:56-56]().

**Sources:** [octobot/octobot.py:72-73](), [octobot/initializer.py:23-57]()

---

## Shutdown Protocol

The shutdown process is a coordinated sequence managed by `TaskManager.stop_tasks()` to ensure data integrity and clean disconnection from exchanges.

### Shutdown Steps
1.  **Trigger**: `stop_tasks(stop_octobot=True)` is called [octobot/task_manager.py:98-98]().
2.  **Managed Child Processes**: Gracefully stops child processes via `ManagedChildProcessRegistry` [octobot/task_manager.py:148-151]().
3.  **OctoBot Stop**: `octobot.stop()` is awaited, which signals all producers to cease operations [octobot/task_manager.py:109-109]().
4.  **Timeout Protection**: A `stop_timeout` coroutine ensures the process does not hang indefinitely [octobot/task_manager.py:101-103]().
5.  **Community & Tools**: The `activity_metrics` (community handler) and `tools_task_group` are cancelled [octobot/task_manager.py:112-121]().
6.  **Loop Termination**: Once all stop coroutines are gathered, `async_loop.stop()` is called [octobot/task_manager.py:140-140]().

### Trading Emergency Stop
In addition to full bot shutdown, OctoBot supports a partial shutdown of trading activities via `OctoBotAPI.stop_all_trading_modes_and_pause_traders` [octobot/octobot_api.py:112-135](). This:
*   Calls `ExchangeProducer.stop_all_trading_modes_and_pause_traders` [octobot/octobot_api.py:128-128]().
*   Dispatches the request to the exchange producer logic to stop all trading modes and pause traders [octobot/producers/exchange_producer.py:61-65]().
*   Notifies the community backend via `community_auth.community_bot.on_trading_modes_stopped_and_traders_paused` [octobot/octobot_api.py:131-135]().

**Entity Mapping: Shutdown Control Flow**
```mermaid
graph TD
    subgraph "TaskManager Control"
        TM_STOP["TaskManager.stop_tasks()"]
        TM_LOOP_STOP["async_loop.stop()"]
    end

    subgraph "OctoBot Entities"
        OB_STOP["OctoBot.stop()"]
        GLOBAL_CONS["OctoBotChannelGlobalConsumer.stop()"]
        COMM_AUTH["CommunityAuthentication.stop_task()"]
    end

    subgraph "Trading Control"
        API_STOP["OctoBotAPI.stop_all_trading_modes_and_pause_traders()"]
        EX_PROD["ExchangeProducer.stop_all_trading_modes_and_pause_traders()"]
    end

    TM_STOP --> OB_STOP
    OB_STOP --> GLOBAL_CONS
    TM_STOP --> COMM_AUTH
    GLOBAL_CONS --> TM_LOOP_STOP
    COMM_AUTH --> TM_LOOP_STOP
    
    API_STOP --> EX_PROD
    
    style TM_STOP stroke-width:2px
    style OB_STOP stroke-width:2px
    style API_STOP stroke-width:2px
```
**Sources:** [octobot/task_manager.py:98-151](), [octobot/octobot_api.py:112-135](), [octobot/producers/exchange_producer.py:61-78]()

---

# Page: Producer & Consumer Architecture

# Producer & Consumer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [octobot/initializer.py](octobot/initializer.py)
- [octobot/octobot.py](octobot/octobot.py)
- [octobot/octobot_api.py](octobot/octobot_api.py)
- [octobot/octobot_channel_consumer.py](octobot/octobot_channel_consumer.py)
- [octobot/producers/evaluator_producer.py](octobot/producers/evaluator_producer.py)
- [octobot/producers/exchange_producer.py](octobot/producers/exchange_producer.py)
- [octobot/producers/interface_producer.py](octobot/producers/interface_producer.py)
- [octobot/producers/service_feed_producer.py](octobot/producers/service_feed_producer.py)
- [octobot/task_manager.py](octobot/task_manager.py)
- [packages/async_channel/async_channel/util/__init__.py](packages/async_channel/async_channel/util/__init__.py)
- [packages/async_channel/async_channel/util/synchronization_util.py](packages/async_channel/async_channel/util/synchronization_util.py)
- [packages/flow/octobot_flow/jobs/exchange_account_job.py](packages/flow/octobot_flow/jobs/exchange_account_job.py)
- [packages/flow/octobot_flow/repositories/exchange/base_exchange_repository.py](packages/flow/octobot_flow/repositories/exchange/base_exchange_repository.py)
- [packages/flow/octobot_flow/repositories/exchange/ohlcv_repository.py](packages/flow/octobot_flow/repositories/exchange/ohlcv_repository.py)
- [packages/flow/octobot_flow/repositories/exchange/orders_repository.py](packages/flow/octobot_flow/repositories/exchange/orders_repository.py)
- [packages/flow/octobot_flow/repositories/exchange/portfolio_repository.py](packages/flow/octobot_flow/repositories/exchange/portfolio_repository.py)
- [packages/flow/octobot_flow/repositories/exchange/tickers_repository.py](packages/flow/octobot_flow/repositories/exchange/tickers_repository.py)
- [packages/tentacles/Trading/Mode/daily_trading_mode/daily_trading.py](packages/tentacles/Trading/Mode/daily_trading_mode/daily_trading.py)
- [packages/tentacles/Trading/Mode/dip_analyser_trading_mode/dip_analyser_trading.py](packages/tentacles/Trading/Mode/dip_analyser_trading_mode/dip_analyser_trading.py)
- [packages/trading/octobot_trading/exchange_channel.py](packages/trading/octobot_trading/exchange_channel.py)
- [packages/trading/octobot_trading/exchanges/exchange_channels.py](packages/trading/octobot_trading/exchanges/exchange_channels.py)
- [packages/trading/octobot_trading/modes/channel/abstract_mode_producer.py](packages/trading/octobot_trading/modes/channel/abstract_mode_producer.py)
- [packages/trading/octobot_trading/modes/channel/mode.py](packages/trading/octobot_trading/modes/channel/mode.py)
- [packages/trading/tests/modes/test_abstract_mode_producer.py](packages/trading/tests/modes/test_abstract_mode_producer.py)
- [start.py](start.py)

</details>



The Producer & Consumer architecture is the backbone of OctoBot's internal communication and component initialization. This pattern allows for a decoupled system where specific "Producers" are responsible for instantiating and managing the lifecycle of bot components (Exchanges, Evaluators, Interfaces, and Service Feeds) by emitting messages over the **OctoBot Channel** system. Consumers then listen to these channels to perform the actual business logic, such as executing trades or processing market data.

## The OctoBot Channel System

OctoBot uses a pub/sub mechanism where `OctoBotChannelProducer` subclasses send messages to specific subjects. This allows the bot to scale across different execution environments (e.g., local vs. cloud) without changing the core logic of component creation. The `OctoBot` class initializes these producers during its setup phase [octobot/octobot.py:133-142]().

### Data Flow Overview

The following diagram illustrates how the `OctoBot` class utilizes various Producers to trigger the creation of system entities via the channel system and how the `OctoBotChannelGlobalConsumer` coordinates the response.

**OctoBot Component Creation Flow**
```mermaid
graph TD
    subgraph "Producer_Space"
        "OctoBot"["OctoBot"] --> "ExchangeProducer"["ExchangeProducer"]
        "OctoBot" --> "EvaluatorProducer"["EvaluatorProducer"]
        "OctoBot" --> "InterfaceProducer"["InterfaceProducer"]
        "OctoBot" --> "ServiceFeedProducer"["ServiceFeedProducer"]
    end

    subgraph "OctoBot_Channel_PubSub"
        "ExchangeProducer" -- "CREATION:EXCHANGE" --> "OctoBotChannel"["OctoBotChannel"]
        "EvaluatorProducer" -- "CREATION:EVALUATOR" --> "OctoBotChannel"
        "InterfaceProducer" -- "CREATION:INTERFACE" --> "OctoBotChannel"
        "ServiceFeedProducer" -- "CREATION:SERVICE_FEED" --> "OctoBotChannel"
    end

    subgraph "Global_Consumer_Space"
        "OctoBotChannel" --> "OctoBotChannelGlobalConsumer"["OctoBotChannelGlobalConsumer"]
        "OctoBotChannelGlobalConsumer" -- "octobot_channel_callback" --> "Callback_Logic"["Callback_Logic"]
    end

    subgraph "Entity_Activation"
        "Callback_Logic" --> "ExchangeManager"["ExchangeManager"]
        "Callback_Logic" --> "EvaluatorMatrix"["EvaluatorMatrix"]
        "Callback_Logic" --> "Web_Telegram_Interface"["Web_Telegram_Interface"]
    end
```
Sources: [octobot/octobot.py:133-142](), [octobot/octobot_channel_consumer.py:1-50](), [octobot/initializer.py:56-57]()

---

## Core Producers

### ExchangeProducer
The `ExchangeProducer` manages the lifecycle of exchange connections. It reads the bot configuration to determine which exchanges are enabled and sends creation requests to the channel [octobot/producers/exchange_producer.py:40-45]().

*   **Initialization**: It is instantiated with the `global_consumer.octobot_channel` and the bot instance [octobot/octobot.py:137-138]().
*   **State Management**: It tracks created exchanges via `exchange_manager_ids` [octobot/producers/exchange_producer.py:35](). These IDs are accessible via the `OctoBotAPI` [octobot/octobot_api.py:49-50]().
*   **Automation Support**: It provides methods like `stop_all_trading_modes_and_pause_traders` [octobot/producers/exchange_producer.py:61-65](), which is used by the `Automation` system to halt trading activity across all active exchanges [octobot/octobot_api.py:112-128]().

Sources: [octobot/producers/exchange_producer.py:28-38](), [octobot/octobot.py:137-138](), [octobot/octobot_api.py:49-50](), [octobot/octobot_api.py:112-128]()

### EvaluatorProducer
Responsible for setting up the technical, social, and real-time analysis engine.

*   **Matrix ID**: Creates a unique `matrix_id` for the bot instance via `evaluator_api.create_matrix()`, which identifies the specific signal processing matrix [octobot/producers/evaluator_producer.py:42]().
*   **Execution**: The producer is started before exchange and service producers to ensure the analysis infrastructure is ready [octobot/octobot.py:144-149]().
*   **Real-time Config**: It detects if real-time evaluators are activated to enable real-time data fetching on exchanges [octobot/producers/evaluator_producer.py:46-48]().

Sources: [octobot/producers/evaluator_producer.py:27-39](), [octobot/producers/evaluator_producer.py:42](), [octobot/octobot.py:144-149](), [octobot/producers/evaluator_producer.py:46-48]()

### InterfaceProducer
Handles the initialization of user-facing components like the Web UI and Telegram bot, as well as notification services.

*   **Interface Management**: Tracks active interfaces which can be retrieved via `OctoBotAPI.get_interface(interface_class)` [octobot/octobot_api.py:97-100]().
*   **Startup Sequence**: It is the final producer to be started in the `start_producers` sequence [octobot/octobot.py:148]().
*   **Notifier Integration**: Manages the creation of notifiers and processes pending notifications once initialization is complete [octobot/producers/interface_producer.py:70-74]().

Sources: [octobot/producers/interface_producer.py:31-42](), [octobot/octobot_api.py:97-100](), [octobot/octobot.py:148](), [octobot/producers/interface_producer.py:70-74]()

### ServiceFeedProducer
Manages external data streams (e.g., Reddit feeds, News, or OctoBot Cloud signals).

*   **Feed Lifecycle**: It is started after evaluators have registered their specific feed requirements to optimize resource usage [octobot/octobot.py:147]().
*   **Feed Creation**: Iterates through available feeds and creates those activated in the `tentacles_setup_config` [octobot/producers/service_feed_producer.py:46-49]().

Sources: [octobot/octobot.py:147](), [octobot/producers/service_feed_producer.py:46-49]()

---

## Consumer Processing Logic

The `OctoBotChannelGlobalConsumer` acts as the primary router for messages flowing through the `OctoBotChannel`. It is initialized during the `OctoBot` class instantiation [octobot/octobot.py:90]().

### Channel Initialization
Before producers can emit messages, the global consumer must be initialized via the `Initializer` to set up the communication infrastructure [octobot/initializer.py:56]().

Sources: [octobot/octobot.py:90](), [octobot/initializer.py:56]()

### Task Management
The `TaskManager` ensures that consumers and producers run within the correct `asyncio` loop. It manages the lifecycle of these tasks, including graceful shutdown via `stop_tasks` [octobot/task_manager.py:98-110](). It also provides a `ThreadPoolExecutor` for offloading blocking tasks [octobot/task_manager.py:163-164]().

Sources: [octobot/task_manager.py:98-110](), [octobot/task_manager.py:163-164]()

---

## Technical Entities Relationship

The following diagram maps the high-level concepts to the specific Python classes and files that implement them.

**Code Entity Map**
```mermaid
classDiagram
    class OctoBot {
        +global_consumer: OctoBotChannelGlobalConsumer
        +exchange_producer: ExchangeProducer
        +evaluator_producer: EvaluatorProducer
        +interface_producer: InterfaceProducer
        +service_feed_producer: ServiceFeedProducer
        +create_producers()
        +start_producers()
    }

    class OctoBotChannelGlobalConsumer {
        +octobot_channel: OctoBotChannel
        +initialize()
        +add_consumer(consumer)
    }

    class TaskManager {
        +async_loop: AbstractEventLoop
        +executors: ThreadPoolExecutor
        +start_tools_tasks()
        +stop_tasks()
    }

    class OctoBotAPI {
        +get_exchange_manager_ids()
        +get_matrix_id()
        +stop_all_trading_modes_and_pause_traders()
    }

    class AbstractTradingModeProducer {
        +trading_mode: AbstractTradingMode
        +exchange_manager: ExchangeManager
        +start()
        +inner_start()
    }

    OctoBot --> TaskManager : uses
    OctoBot --> OctoBotChannelGlobalConsumer : owns
    OctoBotAPI --> OctoBot : wraps
    OctoBot --> ExchangeProducer : manages
    OctoBot --> EvaluatorProducer : manages
    OctoBot --> InterfaceProducer : manages
    OctoBot --> ServiceFeedProducer : manages
    AbstractTradingModeProducer --> OctoBotChannelProducer : inherits
```
Sources: [octobot/octobot.py:54-118](), [octobot/task_manager.py:35-55](), [octobot/octobot_api.py:40-44](), [octobot/producers/exchange_producer.py:28-38](), [packages/trading/octobot_trading/modes/channel/abstract_mode_producer.py:49-61]()

---

# Page: Async Logging & Monitoring

# Async Logging & Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [octobot/api/__init__.py](octobot/api/__init__.py)
- [octobot/api/backtesting.py](octobot/api/backtesting.py)
- [octobot/api/strategy_optimizer.py](octobot/api/strategy_optimizer.py)
- [octobot/backtesting/independent_backtesting.py](octobot/backtesting/independent_backtesting.py)
- [octobot/backtesting/octobot_backtesting.py](octobot/backtesting/octobot_backtesting.py)
- [octobot/community/activity_analysis/__init__.py](octobot/community/activity_analysis/__init__.py)
- [octobot/community/activity_analysis/activity_metrics.py](octobot/community/activity_analysis/activity_metrics.py)
- [octobot/community/activity_analysis/bot_id_resolver.py](octobot/community/activity_analysis/bot_id_resolver.py)
- [octobot/community/activity_analysis/config_path_binding.py](octobot/community/activity_analysis/config_path_binding.py)
- [octobot/community/errors_upload/__init__.py](octobot/community/errors_upload/__init__.py)
- [octobot/community/errors_upload/sentry_tracker.py](octobot/community/errors_upload/sentry_tracker.py)
- [octobot/logger.py](octobot/logger.py)
- [octobot/octobot_backtesting_factory.py](octobot/octobot_backtesting_factory.py)
- [octobot/strategy_optimizer/strategy_design_optimizer.py](octobot/strategy_optimizer/strategy_design_optimizer.py)
- [octobot/strategy_optimizer/strategy_optimizer.py](octobot/strategy_optimizer/strategy_optimizer.py)
- [octobot/strategy_optimizer/test_suite_result.py](octobot/strategy_optimizer/test_suite_result.py)
- [packages/commons/octobot_commons/logging/__init__.py](packages/commons/octobot_commons/logging/__init__.py)
- [packages/commons/octobot_commons/logging/fastapi_unhandled_exception_handlers.py](packages/commons/octobot_commons/logging/fastapi_unhandled_exception_handlers.py)
- [packages/commons/tests/logging/test_context_based_file_handler.py](packages/commons/tests/logging/test_context_based_file_handler.py)
- [packages/commons/tests/logging/test_fastapi_unhandled_exception_handlers.py](packages/commons/tests/logging/test_fastapi_unhandled_exception_handlers.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/tests/test_exception_handlers.py](packages/tentacles/Services/Interfaces/node_api_interface/tests/test_exception_handlers.py)
- [tests/functional_tests/backtesting_tests/backtesting_test.py](tests/functional_tests/backtesting_tests/backtesting_test.py)
- [tests/functional_tests/launch_test/launch_test.py](tests/functional_tests/launch_test/launch_test.py)
- [tests/test_utils/bot_management.py](tests/test_utils/bot_management.py)
- [tests/test_utils/logging.py](tests/test_utils/logging.py)
- [tests/unit_tests/trading_modes_tests/trading_mode_test_toolkit.py](tests/unit_tests/trading_modes_tests/trading_mode_test_toolkit.py)

</details>



OctoBot utilizes a non-blocking, asynchronous logging and monitoring architecture designed to prevent diagnostic operations from interfering with high-frequency trading tasks. This system leverages the internal channel-based pub/sub mechanism to create a real-time audit trail of market data, trading signals, portfolio changes, and system health.

## Non-Blocking Logging Architecture

The logging system is initialized during the bot's startup sequence via `octobot/logger.py`. It separates standard application logs (errors, warnings, info) from high-volume trading data logs. The bot utilizes a specialized `OctoBot Channel` logger to handle messages flowing through the internal communication bus without blocking the main event loop [octobot/logger.py:43-44](), [octobot/logger.py:86-88]().

### Initialization and Configuration
1.  **Standard Logging**: Initialized using `init_logger`, it sets up file handlers and log rotation to prevent disk exhaustion [octobot/logger.py:52-79]().
2.  **User Customization**: OctoBot allows users to override default logging levels by copying a local configuration file (`logging.json`) to the user folder [octobot/logger.py:90-106]().
3.  **Uncaught Exceptions**: A global exception hook is registered via `sys.excepthook` to ensure that any crash outside of try/except blocks is captured in the logs [octobot/logger.py:47-50](), [octobot/logger.py:80-80]().
4.  **Logger Creation**: The main `OctoBot` class and sub-components like `StrategyDesignOptimizer` initialize their own loggers using `commons_logging.get_logger` [octobot/strategy_optimizer/strategy_design_optimizer.py:94-94]().

### Logger Data Flow
The following diagram illustrates how `octobot/logger.py` interacts with the `OctoBotChannelGlobalConsumer` system to monitor various bot components.

Title: Logging Infrastructure Data Flow
```mermaid
graph TD
    subgraph "Logging_Infrastructure"
        IL["init_logger()"] --> LC["_load_logger_config()"]
        LC --> BCL["init_bot_channel_logger()"]
        BCL -->|Sets| GCL["BOT_CHANNEL_LOGGER"]
    end

    subgraph "Monitoring_Channels"
        EX_CHAN["OHLCV_CHANNEL"]
        BAL_CHAN["BALANCE_CHANNEL"]
        TRD_CHAN["TRADES_CHANNEL"]
        ORD_CHAN["ORDERS_CHANNEL"]
    end

    GCL -.->|Consumes via Callbacks| EX_CHAN
    GCL -.->|Consumes via Callbacks| BAL_CHAN
    GCL -.->|Consumes via Callbacks| TRD_CHAN
    GCL -.->|Consumes via Callbacks| ORD_CHAN

    subgraph "Output_Destinations"
        GCL --> FILE["logs/octobot.log"]
        GCL --> STDOUT["Console Output"]
    end
```
**Sources:** [octobot/logger.py:43-111](), [octobot/logger.py:120-159]()

## Channel-Based Audit Trail

The monitoring system functions by attaching consumers to specific OctoBot channels. This creates a detailed audit trail of every significant event within the bot's lifecycle.

### Market and Exchange Monitoring
`init_exchange_chan_logger(exchange_id)` registers callbacks for real-time exchange data [octobot/logger.py:120-120](). These callbacks are assigned different `ChannelConsumerPriorityLevels` to ensure critical trading data is prioritized over verbose debug information [octobot/logger.py:122-144]().

| Channel Name | Callback Function | Priority | Purpose |
| :--- | :--- | :--- | :--- |
| `OHLCV_CHANNEL` | `ohlcv_callback` | OPTIONAL | Logs new candle data arrivals [octobot/logger.py:121-124](). |
| `BALANCE_CHANNEL` | `balance_callback` | MEDIUM | Tracks changes in exchange wallet balances [octobot/logger.py:125-128](). |
| `TRADES_CHANNEL` | `trades_callback` | MEDIUM | Logs completed trades (fills) [octobot/logger.py:129-132](). |
| `ORDERS_CHANNEL` | `orders_callback` | MEDIUM | Monitors order creation, updates, and cancellations [octobot/logger.py:141-144](). |
| `POSITIONS_CHANNEL` | `positions_callback` | MEDIUM | Tracks open positions in Futures trading [octobot/logger.py:137-140](). |

### Evaluator & Matrix Monitoring
The `init_evaluator_chan_logger` function attaches to the `MATRIX_CHANNEL`, which carries the signals generated by technical analysis and social evaluators [octobot/logger.py:173-179]().

**Sources:** [octobot/logger.py:119-159](), [octobot/logger.py:173-182]()

## Portfolio and Resource Tracking

OctoBot monitors the bot's financial health and the host system's resource usage to ensure operational stability.

### Portfolio Tracking
Portfolio monitoring is handled through the `balance_callback` and `trades_callback`. These functions interact with `octobot_trading.api` and `personal_data` to ensure the bot's internal state matches the exchange's reality [octobot/logger.py:34-37]().

### Backtesting and Optimizer Monitoring
During backtesting and optimization, logging is often suppressed to improve performance but can be enabled for debugging [octobot/backtesting/independent_backtesting.py:84-87]().
*   **Progress Tracking**: The `IndependentBacktesting` class provides methods like `get_progress()` and `is_in_progress()` to monitor the state of a simulation [octobot/backtesting/independent_backtesting.py:162-167]().
*   **Optimizer Logs**: `StrategyDesignOptimizer` uses a shared `multiprocessing.Array` to track run times across multiple CPU cores during parallel optimization [octobot/strategy_optimizer/strategy_design_optimizer.py:147-147]().

### Entity Mapping: Monitoring Logic to Code
This diagram maps the natural language monitoring concepts to the specific classes and functions in the codebase.

Title: Monitoring Logic to Code Entity Space
```mermaid
classDiagram
    class LoggerModule {
        <<octobot/logger.py>>
        +init_logger()
        +init_exchange_chan_logger(exchange_id)
        +init_evaluator_chan_logger()
        +ohlcv_callback(data)
        +balance_callback(data)
    }

    class IndependentBacktesting {
        <<octobot/backtesting/independent_backtesting.py>>
        +initialize_and_run()
        +stop()
        +is_in_progress()
    }

    class StrategyDesignOptimizer {
        <<octobot/strategy_optimizer/strategy_design_optimizer.py>>
        +multi_processed_optimize()
        +total_nb_runs
        +active_processes_count
    }

    LoggerModule ..> IndependentBacktesting : "Logs simulation events"
    StrategyDesignOptimizer ..> LoggerModule : "Logs optimization progress"
```
**Sources:** [octobot/logger.py:52-182](), [octobot/backtesting/independent_backtesting.py:45-106](), [octobot/strategy_optimizer/strategy_design_optimizer.py:135-161]()

## Community Monitoring & Analysis

OctoBot includes mechanisms for error reporting and activity analysis, integrated into the core lifecycle.

### Error Uploading
The bot integrates with Sentry for automated error tracking. When an exception occurs, if enabled, the bot can upload diagnostic data to help developers identify issues.

### Activity Metrics
The `OctoBot` class manages an `activity_metrics` instance [tests/functional_tests/launch_test/launch_test.py:64-65](). This system tracks bot uptime and performance metrics, which are crucial for users managing multiple instances via the OctoBot Cloud interface.

**Sources:** [tests/functional_tests/launch_test/launch_test.py:33-47](), [octobot/backtesting/octobot_backtesting.py:140-141]()

---

# Page: Exchange Integration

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

# Page: Exchange Abstraction & CCXT Connector

# Exchange Abstraction & CCXT Connector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extra_requirements.txt](extra_requirements.txt)
- [packages/commons/octobot_commons/proxy_config.py](packages/commons/octobot_commons/proxy_config.py)
- [packages/commons/tests/test_proxy_config.py](packages/commons/tests/test_proxy_config.py)
- [packages/tentacles/Trading/Blockchain_wallet/bitcoin/__init__.py](packages/tentacles/Trading/Blockchain_wallet/bitcoin/__init__.py)
- [packages/tentacles/Trading/Blockchain_wallet/bitcoin/bitcoin_blockchain_wallet.py](packages/tentacles/Trading/Blockchain_wallet/bitcoin/bitcoin_blockchain_wallet.py)
- [packages/tentacles/Trading/Blockchain_wallet/bitcoin/metadata.json](packages/tentacles/Trading/Blockchain_wallet/bitcoin/metadata.json)
- [packages/tentacles/Trading/Blockchain_wallet/bitcoin/tests/test_bitcoin_blockchain_wallet.py](packages/tentacles/Trading/Blockchain_wallet/bitcoin/tests/test_bitcoin_blockchain_wallet.py)
- [packages/tentacles/Trading/Exchange/hollaex_autofilled/hollaex_autofilled_exchange.py](packages/tentacles/Trading/Exchange/hollaex_autofilled/hollaex_autofilled_exchange.py)
- [packages/trading/octobot_trading/blockchain_wallets/blockchain_wallet.py](packages/trading/octobot_trading/blockchain_wallets/blockchain_wallet.py)
- [packages/trading/octobot_trading/enums.py](packages/trading/octobot_trading/enums.py)
- [packages/trading/octobot_trading/exchanges/__init__.py](packages/trading/octobot_trading/exchanges/__init__.py)
- [packages/trading/octobot_trading/exchanges/config/__init__.py](packages/trading/octobot_trading/exchanges/config/__init__.py)
- [packages/trading/octobot_trading/exchanges/config/exchange_proxy_config.py](packages/trading/octobot_trading/exchanges/config/exchange_proxy_config.py)
- [packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_client_util.py](packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_client_util.py)
- [packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_connector.py](packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_connector.py)
- [packages/trading/octobot_trading/exchanges/exchange_builder.py](packages/trading/octobot_trading/exchanges/exchange_builder.py)
- [packages/trading/octobot_trading/exchanges/exchange_factory.py](packages/trading/octobot_trading/exchanges/exchange_factory.py)
- [packages/trading/octobot_trading/exchanges/exchange_manager.py](packages/trading/octobot_trading/exchanges/exchange_manager.py)
- [packages/trading/octobot_trading/exchanges/types/rest_exchange.py](packages/trading/octobot_trading/exchanges/types/rest_exchange.py)
- [packages/trading/octobot_trading/exchanges/util/__init__.py](packages/trading/octobot_trading/exchanges/util/__init__.py)
- [packages/trading/octobot_trading/exchanges/util/exchange_util.py](packages/trading/octobot_trading/exchanges/util/exchange_util.py)
- [packages/trading/octobot_trading/exchanges/util/websockets_util.py](packages/trading/octobot_trading/exchanges/util/websockets_util.py)
- [packages/trading/octobot_trading/modes/modes_util.py](packages/trading/octobot_trading/modes/modes_util.py)
- [packages/trading/octobot_trading/modes/script_keywords/basic_keywords/price.py](packages/trading/octobot_trading/modes/script_keywords/basic_keywords/price.py)
- [packages/trading/octobot_trading/personal_data/orders/types/limit/limit_order.py](packages/trading/octobot_trading/personal_data/orders/types/limit/limit_order.py)
- [packages/trading/requirements.txt](packages/trading/requirements.txt)
- [packages/trading/tests/exchanges/config/test_exchange_proxy_config.py](packages/trading/tests/exchanges/config/test_exchange_proxy_config.py)
- [packages/trading/tests/exchanges/connectors/ccxt/test_ccxt_client_util.py](packages/trading/tests/exchanges/connectors/ccxt/test_ccxt_client_util.py)
- [packages/trading/tests/exchanges/connectors/ccxt/test_ccxt_connector.py](packages/trading/tests/exchanges/connectors/ccxt/test_ccxt_connector.py)
- [packages/trading/tests/exchanges/implementations/test_default_rest_exchange.py](packages/trading/tests/exchanges/implementations/test_default_rest_exchange.py)
- [packages/trading/tests/exchanges/util/test_exchange_util.py](packages/trading/tests/exchanges/util/test_exchange_util.py)
- [packages/trading/tests_additional/real_exchanges/real_exchange_tester.py](packages/trading/tests_additional/real_exchanges/real_exchange_tester.py)

</details>



This page documents the architecture of OctoBot's exchange integration layer. OctoBot uses a multi-layered abstraction to communicate with cryptocurrency exchanges, primarily leveraging the [octobot-ccxt](https://github.com/Drakkar-Software/octobot-ccxt) library (a customized fork of CCXT) while providing a unified interface for the rest of the bot's subsystems.

## Exchange Class Hierarchy

The exchange system is built on a hierarchical structure that separates high-level management from low-level API communication.

### Key Classes

| Class | Role |
| :--- | :--- |
| `ExchangeManager` | The primary orchestrator for a single exchange instance. It manages the lifecycle of the `RestExchange`, `WebSocketExchange`, `Trader`, and `StorageManager` [packages/trading/octobot_trading/exchanges/exchange_manager.py:39-95](). |
| `AbstractExchange` | The base class defining the interface for all exchange connectors (REST and WebSocket) [packages/trading/octobot_trading/exchanges/abstract_exchange.py:39-40](). |
| `RestExchange` | A high-level abstraction representing a specific exchange (e.g., Binance, Bybit). It defines exchange-specific properties and handles connector instantiation [packages/trading/octobot_trading/exchanges/types/rest_exchange.py:60-91](). |
| `CCXTConnector` | The implementation of `AbstractExchange` that wraps the CCXT library. It handles authentication, client instantiation, and error mapping [packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_connector.py:54-97](). |
| `CCXTAdapter` | Responsible for parsing raw CCXT data into OctoBot-internal data structures to ensure consistency across different exchanges [packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_connector.py:70](). |

### Entity Relationship Diagram
This diagram maps the natural language concept of an "Exchange Connection" to the specific code entities in OctoBot.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Exchange Connection"]
        B["API Credentials"]
        C["Market Data"]
        D["Exchange Logic"]
    end

    subgraph "Code_Entity_Space"
        EM["ExchangeManager"]
        RE["RestExchange"]
        CC["CCXTConnector"]
        AD["CCXTAdapter"]
        ECD["ExchangeCredentialsData"]
        
        EM -- "owns" --> RE
        RE -- "uses" --> CC
        CC -- "parses_with" --> AD
        EM -- "gets_creds" --> ECD
    end

    A <--> EM
    B <--> ECD
    C <--> AD
    D <--> RE
```
Sources: `[packages/trading/octobot_trading/exchanges/exchange_manager.py:39-95]()`, `[packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_connector.py:54-70]()`, `[packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_client_util.py:50-113]()`.

## CCXT Connector Implementation

The `CCXTConnector` is the heart of OctoBot's REST communication. It initializes an `async_support` CCXT client and wraps calls to handle exchange-specific quirks.

### Initialization Sequence
1. **Client Creation**: `_create_client()` instantiates the CCXT class using `ccxt_client_util.create_client` [packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_connector.py:96]().
2. **Sandbox Mode**: If configured, it enables sandbox or demo trading via `ccxt_client_util.set_sandbox_mode`, which checks for `enable_demo_trading` or `set_sandbox_mode` support in the CCXT client [packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_client_util.py:145-152]().
3. **Authentication**: If API keys are provided, it ensures the client is authenticated via `_ensure_auth()` [packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_connector.py:117]().
4. **Market Loading**: Fetches and filters available trading pairs using `load_symbol_markets()`. This ensures that required market types (Spot, Future, or Option) are correctly identified using `commons_symbols.parse_symbol` [packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_connector.py:137-165]().

### Proxy Configuration
OctoBot supports sophisticated proxy setups via `ExchangeProxyConfig`, allowing for protocol-specific routing.

- **ExchangeProxyConfig**: Manages HTTP, HTTPS, SOCKS, and WebSocket proxies [packages/trading/octobot_trading/exchanges/config/exchange_proxy_config.py:27-52]().
- **SOCKS Support**: SOCKS proxies are supported via `aiohttp_socks`. However, they cannot currently be used simultaneously with the CCXT request counter [packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_client_util.py:136-141]().
- **Aiohttp Integration**: The proxy configuration provides `get_aiohttp_session_proxy_args()` to facilitate session creation with the correct proxy settings [packages/commons/octobot_commons/proxy_config.py:100-103]().
- **Authenticated Requests Only Proxy**: The `use_authenticated_exchange_requests_only_proxy` flag in `ExchangeProxyConfig` allows the proxy to be applied only to authenticated requests [packages/trading/octobot_trading/exchanges/config/exchange_proxy_config.py:48](). The `_create_callback` method handles this logic, dynamically applying the proxy based on the request's authentication status [packages/trading/octobot_trading/exchanges/config/exchange_proxy_config.py:91-120]().

Sources: `[packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_connector.py:95-120]()`, `[packages/trading/octobot_trading/exchanges/config/exchange_proxy_config.py:27-67]()`, `[packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_client_util.py:131-157]()`, `[packages/commons/octobot_commons/proxy_config.py:100-103]()`.

## Data Flow: Request to Response

The following diagram illustrates how a call to fetch market data or place orders flows through the system.

```mermaid
sequenceDiagram
    participant TM as Trading_Mode
    participant EM as ExchangeManager
    participant RE as RestExchange
    participant CC as CCXTConnector
    participant CX as CCXT_Library
    participant AD as CCXTAdapter

    TM->>EM: Request Data
    EM->>RE: api_call (e.g. fetch_ohlcv)
    RE->>CC: connector_method()
    CC->>CX: ccxt_async_method()
    CX-->>CC: Raw CCXT Dict
    CC->>AD: adapt_data(raw_data)
    AD-->>CC: OctoBot Data Structure
    CC-->>RE: OctoBot Object
    RE-->>EM: OctoBot Object
    EM-->>TM: Final Result
```
Sources: `[packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_connector.py:54-70]()`, `[packages/trading/octobot_trading/exchanges/types/rest_exchange.py:60-90]()`, `[packages/trading/octobot_trading/exchanges/exchange_manager.py:77-83]()`.

## Exchange-Specific Overrides (Tentacles)

OctoBot allows specific exchange implementations to override default behavior through the Tentacles system.

### Custom Connectors and Adapters
Exchanges can define their own `connector_class` or `adapter_class` within a `RestExchange` subclass [packages/trading/octobot_trading/exchanges/types/rest_exchange.py:81-91](). Specific exchange tentacles (e.g. `DefaultRestExchange`) are searched and loaded via `exchange_util.get_rest_exchange_class` [packages/trading/octobot_trading/exchanges/util/exchange_util.py:54-59]().

- **Market Status Fixers**: If an exchange provides incomplete market data (e.g., missing minimum cost), OctoBot uses `ExchangeMarketStatusFixer` to ensure order compliance [packages/trading/octobot_trading/exchanges/util/exchange_util.py:67-68]().
- **Order Handling**: The `RestExchange` can use the `fetching_orders_request` decorator to ensure completeness, such as fetching stop orders in separate requests if the exchange requires it [packages/trading/octobot_trading/exchanges/types/rest_exchange.py:44-57]().

### Precision and Limits
OctoBot strictly enforces exchange limits (quantity, cost, price) before sending orders.
- **Precision Validation**: The system validates that market precision (decimal places or tick size) is positive and correctly formatted [packages/trading/tests_additional/real_exchanges/real_exchange_tester.py:115-151]().
- **Market Filters**: Exchanges can apply custom filters to the fetched markets list via `market_filter` in the `ExchangeManager` [packages/trading/octobot_trading/exchanges/exchange_manager.py:56]().

Sources: `[packages/trading/octobot_trading/exchanges/types/rest_exchange.py:44-91]()`, `[packages/trading/octobot_trading/exchanges/util/exchange_util.py:54-68]()`, `[packages/trading/octobot_trading/exchanges/exchange_manager.py:56-65]()`, `[packages/trading/tests_additional/real_exchanges/real_exchange_tester.py:115-151]()`.

---

# Page: Exchange WebSocket Feeds & Real-Time Data

# Exchange WebSocket Feeds & Real-Time Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [additional_tests/exchanges_tests/test_kraken.py](additional_tests/exchanges_tests/test_kraken.py)
- [packages/flow/octobot_flow/jobs/exchange_account_job.py](packages/flow/octobot_flow/jobs/exchange_account_job.py)
- [packages/flow/octobot_flow/repositories/exchange/base_exchange_repository.py](packages/flow/octobot_flow/repositories/exchange/base_exchange_repository.py)
- [packages/flow/octobot_flow/repositories/exchange/ohlcv_repository.py](packages/flow/octobot_flow/repositories/exchange/ohlcv_repository.py)
- [packages/flow/octobot_flow/repositories/exchange/orders_repository.py](packages/flow/octobot_flow/repositories/exchange/orders_repository.py)
- [packages/flow/octobot_flow/repositories/exchange/portfolio_repository.py](packages/flow/octobot_flow/repositories/exchange/portfolio_repository.py)
- [packages/flow/octobot_flow/repositories/exchange/tickers_repository.py](packages/flow/octobot_flow/repositories/exchange/tickers_repository.py)
- [packages/tentacles/Trading/Exchange/kraken/kraken_exchange.py](packages/tentacles/Trading/Exchange/kraken/kraken_exchange.py)
- [packages/trading/octobot_trading/constants.py](packages/trading/octobot_trading/constants.py)
- [packages/trading/octobot_trading/exchange_channel.py](packages/trading/octobot_trading/exchange_channel.py)
- [packages/trading/octobot_trading/exchange_data/kline/channel/kline_updater.py](packages/trading/octobot_trading/exchange_data/kline/channel/kline_updater.py)
- [packages/trading/octobot_trading/exchange_data/ohlcv/channel/ohlcv_updater.py](packages/trading/octobot_trading/exchange_data/ohlcv/channel/ohlcv_updater.py)
- [packages/trading/octobot_trading/exchange_data/ohlcv/channel/ohlcv_updater_simulator.py](packages/trading/octobot_trading/exchange_data/ohlcv/channel/ohlcv_updater_simulator.py)
- [packages/trading/octobot_trading/exchange_data/ticker/channel/ticker_updater.py](packages/trading/octobot_trading/exchange_data/ticker/channel/ticker_updater.py)
- [packages/trading/octobot_trading/exchanges/exchange_channels.py](packages/trading/octobot_trading/exchanges/exchange_channels.py)
- [packages/trading/octobot_trading/personal_data/orders/channel/orders_updater.py](packages/trading/octobot_trading/personal_data/orders/channel/orders_updater.py)
- [packages/trading/octobot_trading/util/test_tools/exchanges_test_tools.py](packages/trading/octobot_trading/util/test_tools/exchanges_test_tools.py)
- [packages/trading/tests/util/test_tools/test_wait_for_other_status.py](packages/trading/tests/util/test_tools/test_wait_for_other_status.py)

</details>



OctoBot utilizes a high-performance, asynchronous real-time data pipeline to ingest market information from cryptocurrency exchanges. This system leverages WebSockets where available to minimize latency, falling back to optimized REST polling when necessary. The data flows through specialized **Producers** and **Channels** before reaching the evaluator pipeline.

## Real-Time Data Architecture

The architecture is built around the `ExchangeChannel` and `ExchangeChannelProducer` hierarchy. Each exchange integrated into OctoBot has an `ExchangeManager` that coordinates these data feeds.

### Data Flow Overview

1.  **Ingestion**: The `ExchangeManager` triggers the creation of producers which fetch data via REST or WebSocket [packages/trading/octobot_trading/exchanges/exchange_channels.py:38-54]().
2.  **Processing**: `ExchangeChannelProducer` subclasses (like `OHLCVUpdater` or `TickerUpdater`) format the raw data into standardized OctoBot structures [packages/trading/octobot_trading/exchange_data/ohlcv/channel/ohlcv_updater.py:41](), [packages/trading/octobot_trading/exchange_data/ticker/channel/ticker_updater.py:38]().
3.  **Distribution**: Data is published to an `ExchangeChannel`, which routes it to filtered consumers (evaluators, trading modes, or the web interface) [packages/trading/octobot_trading/exchange_channel.py:91-105]().

### System Entity Map: Data Ingestion

```mermaid
graph TD
    subgraph "Exchange Layer"
        EX["Exchange (CCXT/Websocket)"]
    end

    subgraph "Producer Layer (Code Entities)"
        OU["OHLCVUpdater"]
        TU["TickerUpdater"]
        KU["KlineUpdater"]
        OBU["OrderBookUpdater"]
    end

    subgraph "Channel Layer (Pub/Sub)"
        OC["OHLCV_CHANNEL"]
        TC["TICKER_CHANNEL"]
        KC["KLINE_CHANNEL"]
        OBC["ORDER_BOOK_CHANNEL"]
    end

    EX -->|Raw Stream| OU
    EX -->|Raw Stream| TU
    
    OU -->|push()| OC
    TU -->|push()| TC
    KU -->|push()| KC
    OBU -->|push()| OBC

    OC -->|notify| Consumers["Evaluators / Trading Engine"]
```
**Sources:** [packages/trading/octobot_trading/exchange_channel.py:49-60](), [packages/trading/octobot_trading/exchanges/exchange_channels.py:38-54](), [packages/trading/octobot_trading/exchange_data/ohlcv/channel/ohlcv_updater.py:41](), [packages/trading/octobot_trading/exchange_data/ticker/channel/ticker_updater.py:41]()

## WebSocket Management

OctoBot determines whether to use WebSockets or REST polling based on the exchange's capabilities and the specific data channel.

-   **Websocket Check**: The system checks if a specific channel is managed by WebSocket using `is_channel_managed_by_websocket` [packages/trading/octobot_trading/exchange_data/ohlcv/channel/ohlcv_updater.py:138-139]().
-   **Hybrid Handling**: If a channel is managed by WebSocket but requires an initial state, the producer triggers a REST-based `fetch_and_push` via `trigger_single_update` before handing over to the WebSocket stream [packages/trading/octobot_trading/exchange_channel.py:66-67](), [packages/trading/octobot_trading/exchanges/exchange_channels.py:154-156]().
-   **Update Loops**: For REST fallback, `TickerUpdater` and `KlineUpdater` run loops at intervals defined by constants like `TICKER_REFRESH_TIME` (64s) [packages/trading/octobot_trading/exchange_data/ticker/channel/ticker_updater.py:42](). `OHLCVUpdater` uses a backoff strategy for retries based on `OHLCV_REFRESH_TIME_THRESHOLD_BY_RETRY_ATTEMPT` [packages/trading/octobot_trading/exchange_data/ohlcv/channel/ohlcv_updater.py:49-56]().
-   **Proxy Support**: The system supports various proxy types (HTTP, HTTPS, SOCKS, WS, WSS) for both REST and WebSocket connections, configurable via environment variables [packages/trading/octobot_trading/constants.py:94-102]().

**Sources:** [packages/trading/octobot_trading/exchanges/exchange_channels.py:147-160](), [packages/trading/octobot_trading/exchange_data/ohlcv/channel/ohlcv_updater.py:49-93](), [packages/trading/octobot_trading/exchange_data/ticker/channel/ticker_updater.py:77-95](), [packages/trading/octobot_trading/constants.py:94-102]()

## OHLCV Data Pipeline

The `OHLCVUpdater` is the primary class responsible for maintaining candle data. It manages historical fetching and real-time updates for all traded pairs and timeframes.

### Key Functions
-   `start()`: Initializes candle history and creates update tasks for each pair/timeframe if not managed by WebSocket [packages/trading/octobot_trading/exchange_data/ohlcv/channel/ohlcv_updater.py:69-98]().
-   `_initialize()`: Coordinates the initial fetch of historical candles for all configured pairs and timeframes [packages/trading/octobot_trading/exchange_data/ohlcv/channel/ohlcv_updater.py:148-161]().
-   `fetch_all_tickers()`: Utilizes `_TICKER_CACHE` (a `TickerCache` with TTL) to provide rapid access to price data while respecting `TICKER_CACHE_TTL` [packages/trading/octobot_trading/exchange_data/ticker/channel/ticker_updater.py:32-35](), [packages/trading/octobot_trading/exchange_data/ticker/channel/ticker_updater.py:120-146]().

### OHLCV Initialization Sequence

```mermaid
sequenceDiagram
    participant OM as ExchangeManager
    participant OU as OHLCVUpdater
    participant EX as Exchange API
    participant CH as OHLCV_CHANNEL

    OM->>OU: start()
    OU->>OU: _get_traded_pairs()
    OU->>EX: _initialize_candles(pair, tf)
    EX-->>OU: Historical Candle Data
    OU->>CH: push(initial_candles)
    Note over OU: if not WebSocket managed
    OU->>OU: Create _candle_update_loop tasks
    loop Every Candle Close
        OU->>EX: Fetch latest candle
        EX-->>OU: New Candle
        OU->>CH: push(new_candle)
    end
```
**Sources:** [packages/trading/octobot_trading/exchange_data/ohlcv/channel/ohlcv_updater.py:69-156](), [packages/trading/octobot_trading/exchange_channel.py:106-122]()

## Simulated Real-Time Data

When running in simulation or backtesting mode, OctoBot replaces real exchange updaters with `Simulator` variants. These classes mimic the behavior of real WebSocket feeds by replaying historical data from the database.

-   **`OHLCVUpdaterSimulator`**: Consumes timestamps from the backtesting clock and pushes candles from the `exchange_data_importer` as if they were arriving in real-time [packages/trading/octobot_trading/exchange_data/ohlcv/channel/ohlcv_updater_simulator.py:50-77]().
-   **Future Candles**: In simulation, it manages "future candles" via `get_current_future_candles()` to allow the `ExchangeSimulator` to execute orders at the most realistic price within a timeframe [packages/trading/octobot_trading/exchange_data/ohlcv/channel/ohlcv_updater_simulator.py:97-108]().

**Sources:** [packages/trading/octobot_trading/exchange_data/ohlcv/channel/ohlcv_updater_simulator.py:26-44](), [packages/trading/octobot_trading/exchange_data/ohlcv/channel/ohlcv_updater_simulator.py:50-95]()

## Repository Access Pattern

To decouple logic from the underlying channel system, OctoBot uses **Repositories** within the `octobot_flow` package. These repositories provide a clean API for fetching data without directly interacting with the `ExchangeChannel` objects.

-   **`TickersRepository`**: Used to get the latest cached price for a symbol by accessing the `TickerUpdater` cache [packages/flow/octobot_flow/repositories/exchange/tickers_repository.py:13-29]().
-   **`OhlcvRepository`**: Used to fetch market history for evaluators by calling the `OHLCVUpdater` [packages/flow/octobot_flow/repositories/exchange/ohlcv_repository.py:12-22]().
-   **`OrdersRepository`**: Fetches open orders for specified symbols using the `OrdersUpdater` [packages/flow/octobot_flow/repositories/exchange/orders_repository.py:14-23]().
-   **`PortfolioRepository`**: Retrieves the current portfolio balance using the `BalanceUpdater` [packages/flow/octobot_flow/repositories/exchange/portfolio_repository.py:11-17]().
-   **`ExchangeAccountJob`**: Orchestrates the fetching of public data (tickers, OHLCVs) and authenticated data (portfolio, orders, positions, trades) for a specific automation context [packages/flow/octobot_flow/jobs/exchange_account_job.py:39-62]().

### Repository Data Flow

```mermaid
graph TD
    subgraph "Application Layer (octobot_flow)"
        EAJ["ExchangeAccountJob"]
        TR["TickersRepository"]
        OR["OhlcvRepository"]
        OrdR["OrdersRepository"]
        PR["PortfolioRepository"]
    end

    subgraph "Channel Layer (octobot_trading)"
        TU["TickerUpdater"]
        OU["OHLCVUpdater"]
        OrdU["OrdersUpdater"]
        BU["BalanceUpdater"]
    end

    EAJ -->|calls _fetch_tickers()| TR
    EAJ -->|calls _fetch_ohlcvs()| OR
    EAJ -->|calls _fetch_open_orders()| OrdR
    EAJ -->|calls _fetch_portfolio()| PR

    TR -->|get_channel_updater(TICKER_CHANNEL)| TU
    OR -->|get_channel_updater(OHLCV_CHANNEL)| OU
    OrdR -->|get_channel_updater(ORDERS_CHANNEL)| OrdU
    PR -->|get_channel_updater(BALANCE_CHANNEL)| BU

    TU -->|fetch_all_tickers()| ExchangeAPI["Exchange API"]
    OU -->|fetch_ohlcv()| ExchangeAPI
    OrdU -->|fetch_open_orders()| ExchangeAPI
    BU -->|fetch_portfolio()| ExchangeAPI

    ExchangeAPI -->> TU
    ExchangeAPI -->> OU
    ExchangeAPI -->> OrdU
    ExchangeAPI -->> BU
```
**Sources:** [packages/flow/octobot_flow/repositories/exchange/tickers_repository.py:11-18](), [packages/flow/octobot_flow/repositories/exchange/ohlcv_repository.py:10-22](), [packages/flow/octobot_flow/jobs/exchange_account_job.py:28-62](), [packages/flow/octobot_flow/repositories/exchange/orders_repository.py:14-23](), [packages/flow/octobot_flow/repositories/exchange/portfolio_repository.py:11-17](), [packages/flow/octobot_flow/repositories/exchange/base_exchange_repository.py:17-18]()

---

# Page: Exchange Simulator & Paper Trading

# Exchange Simulator & Paper Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [additional_tests/exchanges_tests/test_kraken.py](additional_tests/exchanges_tests/test_kraken.py)
- [packages/commons/octobot_commons/__init__.py](packages/commons/octobot_commons/__init__.py)
- [packages/commons/octobot_commons/symbols/symbol.py](packages/commons/octobot_commons/symbols/symbol.py)
- [packages/commons/octobot_commons/symbols/symbol_util.py](packages/commons/octobot_commons/symbols/symbol_util.py)
- [packages/commons/tests/symbols/test_symbol.py](packages/commons/tests/symbols/test_symbol.py)
- [packages/commons/tests/symbols/test_symbol_util.py](packages/commons/tests/symbols/test_symbol_util.py)
- [packages/protocol/docs/ExchangeConfig.md](packages/protocol/docs/ExchangeConfig.md)
- [packages/protocol/docs/MarketMakingReferencePair.md](packages/protocol/docs/MarketMakingReferencePair.md)
- [packages/tentacles/Trading/Exchange/kraken/kraken_exchange.py](packages/tentacles/Trading/Exchange/kraken/kraken_exchange.py)
- [packages/trading/octobot_trading/constants.py](packages/trading/octobot_trading/constants.py)
- [packages/trading/octobot_trading/exchange_data/kline/channel/kline_updater.py](packages/trading/octobot_trading/exchange_data/kline/channel/kline_updater.py)
- [packages/trading/octobot_trading/exchange_data/ohlcv/channel/ohlcv_updater.py](packages/trading/octobot_trading/exchange_data/ohlcv/channel/ohlcv_updater.py)
- [packages/trading/octobot_trading/exchange_data/ohlcv/channel/ohlcv_updater_simulator.py](packages/trading/octobot_trading/exchange_data/ohlcv/channel/ohlcv_updater_simulator.py)
- [packages/trading/octobot_trading/exchange_data/ticker/channel/ticker_updater.py](packages/trading/octobot_trading/exchange_data/ticker/channel/ticker_updater.py)
- [packages/trading/octobot_trading/exchanges/connectors/simulator/ccxt_client_simulation.py](packages/trading/octobot_trading/exchanges/connectors/simulator/ccxt_client_simulation.py)
- [packages/trading/octobot_trading/personal_data/orders/channel/orders_updater.py](packages/trading/octobot_trading/personal_data/orders/channel/orders_updater.py)
- [packages/trading/octobot_trading/personal_data/orders/decimal_order_adapter.py](packages/trading/octobot_trading/personal_data/orders/decimal_order_adapter.py)
- [packages/trading/octobot_trading/util/test_tools/exchanges_test_tools.py](packages/trading/octobot_trading/util/test_tools/exchanges_test_tools.py)
- [packages/trading/tests/exchanges/connectors/simulator/test_ccxt_client_simulation.py](packages/trading/tests/exchanges/connectors/simulator/test_ccxt_client_simulation.py)
- [packages/trading/tests/util/test_tools/test_wait_for_other_status.py](packages/trading/tests/util/test_tools/test_wait_for_other_status.py)

</details>



The Exchange Simulator is a core component of OctoBot designed to mimic the behavior of a real cryptocurrency exchange without risking actual capital. It serves two primary purposes: **Paper Trading** (simulating live market conditions using real-time data) and **Backtesting** (replaying historical data to evaluate strategy performance). By abstracting the exchange interface, OctoBot allows the same trading logic to run seamlessly in both live and simulated environments.

## Architecture Overview

The simulation system is built upon two main pillars: the `ExchangeSimulator` (managed via `ExchangeManager`), which handles market data and order matching logic, and the `TraderSimulator`, which manages the virtual portfolio and mirrors the behavior of a real `Trader`.

### System Components and Data Flow

The following diagram illustrates how the simulator components interact with the rest of the OctoBot ecosystem, mapping system roles to specific code entities.

**Simulator Data Flow & Entity Mapping**
```mermaid
graph TD
    subgraph "Data Sources"
        [A]OHLCVUpdater -- "Real-time OHLCV" --> [B]ExchangeManager
        [C]ExchangeHistoryCollector -- "Historical Data" --> [B]ExchangeManager
        [D]TickerUpdater -- "Price Source" --> [B]ExchangeManager
    end

    subgraph "Simulation Core"
        [B]ExchangeManager -- "is_simulated" --> [E]TraderSimulator
        [F]OrdersManager -- "Track Simulated Orders" --> [E]
    end

    subgraph "Order Lifecycle"
        [G]AbstractTradingMode -- "create_order()" --> [F]
        [H]Order -- "Simulated Fill" --> [I]PortfolioManager
        [I]PortfolioManager -- "Update Balances" --> [E]
    end

    [A] --> [ohlcv_updater.py]
    [B] --> [exchange_manager.py]
    [E] --> [trader_simulator.py]
    [F] --> [orders_manager.py]
    [I] --> [portfolio_manager.py]
```
Sources: [packages/trading/octobot_trading/exchange_data/ohlcv/channel/ohlcv_updater.py:41-68](), [packages/trading/octobot_trading/constants.py:31-38](), [packages/trading/octobot_trading/personal_data/orders/decimal_order_adapter.py:138-155]()

## The TraderSimulator

The `TraderSimulator` operates in a local sandbox, inheriting from the base `Trader` class. While a standard `Trader` communicates with real exchange endpoints to verify balances and orders, the `TraderSimulator` manages a virtual state.

### Key Responsibilities
- **Simulation State**: It marks the trader type with the `SIMULATOR_TRADER_STR` string for identification [packages/trading/octobot_trading/constants.py:31]().
- **Mocked Responses**: It provides simulated responses for exchange actions that don't involve order execution, such as providing a `SIMULATED_DEPOSIT_ADDRESS` [packages/trading/octobot_trading/constants.py:121]() and operating on the `SIMULATED` blockchain network [packages/trading/octobot_trading/constants.py:122]().
- **Order Management**: It tracks order counts against limits like `DEFAULT_MAX_DEFAULT_ORDERS_COUNT` (100) and `DEFAULT_MAX_STOP_ORDERS_COUNT` (10) [packages/trading/octobot_trading/constants.py:50-51]().

### Configuration and Risk
A critical constant `ALLOW_SIMULATED_ORDERS_INSTANT_FILL` [packages/trading/octobot_trading/constants.py:36-38]() determines if simulated orders should be filled immediately regardless of market conditions, which is often used for rapid testing or debugging.

Sources: [packages/trading/octobot_trading/constants.py:30-40](), [packages/trading/octobot_trading/constants.py:121-125]()

## Market Simulation & Order Adaptation

For a simulation to be accurate, it must respect exchange-specific constraints such as price precision and minimum order sizes.

### Decimal Order Adaptation
OctoBot uses a `decimal_order_adapter` to ensure simulated orders match the requirements of the exchange being simulated.
- **Precision**: Prices and quantities are truncated or rounded according to the exchange's market metadata via `decimal_adapt_price` [packages/trading/octobot_trading/personal_data/orders/decimal_order_adapter.py:66-72]() and `decimal_adapt_quantity` [packages/trading/octobot_trading/personal_data/orders/decimal_order_adapter.py:75-81]().
- **Minimal Limits**: The simulator checks for minimal order amounts [packages/trading/octobot_trading/personal_data/orders/decimal_order_adapter.py:31-43]() and minimal costs [packages/trading/octobot_trading/personal_data/orders/decimal_order_adapter.py:46-63]().
- **Fees**: It calculates potential fees using `decimal_adapt_order_quantity_because_fees` [packages/trading/octobot_trading/personal_data/orders/decimal_order_adapter.py:138-141](). This ensures simulated "Buy" orders have enough quote currency to cover the transaction, including a `FEES_SAFETY_MARGIN` [packages/trading/octobot_trading/personal_data/orders/decimal_order_adapter.py:157-158]().

### CCXT Simulation Client
The `ccxt_client_simulation` module provides a way to fetch exchange metadata without full authentication.

**CCXT Simulation Entities**
```mermaid
graph LR
    subgraph "Simulation Logic"
        [S]ccxt_client_simulation -- "create temp client" --> [C]ccxt_exchange_class_factory
    end
    subgraph "Metadata Retrieval"
        [S] -- "fetch" --> [M]parse_markets
        [S] -- "fetch" --> [F]get_fees
    end
    
    [C] --> [ccxt_client_util.py]
    [M] --> [ccxt_client_simulation.py]
    [F] --> [ccxt_client_simulation.py]
```
Sources: [packages/trading/octobot_trading/exchanges/connectors/simulator/ccxt_client_simulation.py:26-50](), [packages/trading/octobot_trading/personal_data/orders/decimal_order_adapter.py:31-81]()

## Historical Data Replay (OHLCVUpdaterSimulator)

In backtesting mode, OctoBot uses the `OHLCVUpdaterSimulator` [packages/trading/octobot_trading/exchange_data/ohlcv/channel/ohlcv_updater_simulator.py:26]() to replay data.

### Key Logic
- **Timestamp Handling**: The function `handle_timestamp` [packages/trading/octobot_trading/exchange_data/ohlcv/channel/ohlcv_updater_simulator.py:50]() fetches OHLCV data from the `exchange_data_importer` between the last pushed timestamp and the current simulated time [packages/trading/octobot_trading/exchange_data/ohlcv/channel/ohlcv_updater_simulator.py:59-66]().
- **Future Candle Simulation**: It identifies the "future" candle (the one currently forming) to provide realistic price data for the exchange simulator [packages/trading/octobot_trading/exchange_data/ohlcv/channel/ohlcv_updater_simulator.py:97-104]().
- **Unreachable State**: If no data is found and the exchange is not configured to skip empty candles, it marks the exchange as `is_unreachable = True` [packages/trading/octobot_trading/exchange_data/ohlcv/channel/ohlcv_updater_simulator.py:82]().

Sources: [packages/trading/octobot_trading/exchange_data/ohlcv/channel/ohlcv_updater_simulator.py:50-125](), [packages/trading/octobot_trading/exchange_data/ohlcv/channel/ohlcv_updater.py:41-68]()

## Portfolio and Value Calculation

In a simulated environment, tracking the portfolio value is critical for evaluating performance.

| Component | Constant / Logic | Role |
| :--- | :--- | :--- |
| **Reference Market** | `DEFAULT_REFERENCE_MARKET` | Default currency for valuation (e.g., "BTC") [packages/trading/octobot_trading/constants.py:34](). |
| **Price Precision** | `CURRENCY_DEFAULT_MAX_PRICE_DIGITS` | Default precision (8) used if metadata is missing [packages/trading/octobot_trading/constants.py:35](). |
| **Dust Management** | `INCLUDE_DUSTS_IN_SELL_ORDERS_WHEN_POSSIBLE` | Boolean to include small balances in simulated sell orders [packages/trading/octobot_trading/constants.py:52-54](). |
| **Portfolio Sync** | `MAX_PORTFOLIO_SYNC_ATTEMPTS` | Set to 1 for simulations to avoid retry overhead [packages/trading/octobot_trading/constants.py:60](). |

Sources: [packages/trading/octobot_trading/constants.py:34-122](), [packages/trading/octobot_trading/personal_data/orders/decimal_order_adapter.py:142-158]()

## Simulation Constraints & Utilities

- **Symbol Parsing**: All simulated trades rely on the `Symbol` class [packages/commons/octobot_commons/symbols/symbol.py:25]() to correctly identify base and quote assets [packages/commons/octobot_commons/symbols/symbol.py:108-112]().
- **Price Sources**: In some cases, tickers are used as the primary price source for simulation if OHLCV data is unavailable, managed by `TickerUpdater` [packages/trading/octobot_trading/exchange_data/ticker/channel/ticker_updater.py:58-61]().
- **Testing Tools**: The `exchanges_test_tools.py` provides utility functions like `create_test_exchange_manager` [packages/trading/octobot_trading/util/test_tools/exchanges_test_tools.py:41-50]() which can toggle `is_real` vs `is_simulated` for automated testing.

Sources: [packages/commons/octobot_commons/symbols/symbol.py:25-112](), [packages/trading/octobot_trading/exchange_data/ticker/channel/ticker_updater.py:38-70](), [packages/trading/octobot_trading/util/test_tools/exchanges_test_tools.py:41-73]()

---

# Page: Supported Exchanges & Testing

# Supported Exchanges & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [additional_tests/exchanges_tests/abstract_authenticated_exchange_tester.py](additional_tests/exchanges_tests/abstract_authenticated_exchange_tester.py)
- [additional_tests/exchanges_tests/abstract_authenticated_future_exchange_tester.py](additional_tests/exchanges_tests/abstract_authenticated_future_exchange_tester.py)
- [additional_tests/exchanges_tests/test_ascendex.py](additional_tests/exchanges_tests/test_ascendex.py)
- [additional_tests/exchanges_tests/test_binance.py](additional_tests/exchanges_tests/test_binance.py)
- [additional_tests/exchanges_tests/test_binance_futures.py](additional_tests/exchanges_tests/test_binance_futures.py)
- [additional_tests/exchanges_tests/test_bingx.py](additional_tests/exchanges_tests/test_bingx.py)
- [additional_tests/exchanges_tests/test_bitget.py](additional_tests/exchanges_tests/test_bitget.py)
- [additional_tests/exchanges_tests/test_bybit.py](additional_tests/exchanges_tests/test_bybit.py)
- [additional_tests/exchanges_tests/test_bybit_futures.py](additional_tests/exchanges_tests/test_bybit_futures.py)
- [additional_tests/exchanges_tests/test_coinbase.py](additional_tests/exchanges_tests/test_coinbase.py)
- [additional_tests/exchanges_tests/test_coinex.py](additional_tests/exchanges_tests/test_coinex.py)
- [additional_tests/exchanges_tests/test_cryptocom.py](additional_tests/exchanges_tests/test_cryptocom.py)
- [additional_tests/exchanges_tests/test_hollaex.py](additional_tests/exchanges_tests/test_hollaex.py)
- [additional_tests/exchanges_tests/test_kucoin.py](additional_tests/exchanges_tests/test_kucoin.py)
- [additional_tests/exchanges_tests/test_kucoin_futures.py](additional_tests/exchanges_tests/test_kucoin_futures.py)
- [additional_tests/exchanges_tests/test_mexc.py](additional_tests/exchanges_tests/test_mexc.py)
- [additional_tests/exchanges_tests/test_okx.py](additional_tests/exchanges_tests/test_okx.py)
- [additional_tests/exchanges_tests/test_okx_futures.py](additional_tests/exchanges_tests/test_okx_futures.py)
- [additional_tests/exchanges_tests/test_phemex.py](additional_tests/exchanges_tests/test_phemex.py)
- [packages/tentacles/Trading/Exchange/binance/binance_exchange.py](packages/tentacles/Trading/Exchange/binance/binance_exchange.py)
- [packages/tentacles/Trading/Exchange/bingx/bingx_exchange.py](packages/tentacles/Trading/Exchange/bingx/bingx_exchange.py)
- [packages/tentacles/Trading/Exchange/bithumb/bithumb_exchange.py](packages/tentacles/Trading/Exchange/bithumb/bithumb_exchange.py)
- [packages/tentacles/Trading/Exchange/coinbase/coinbase_exchange.py](packages/tentacles/Trading/Exchange/coinbase/coinbase_exchange.py)
- [packages/tentacles/Trading/Exchange/hollaex/hollaex_exchange.py](packages/tentacles/Trading/Exchange/hollaex/hollaex_exchange.py)
- [packages/tentacles/Trading/Exchange/kucoin/kucoin_exchange.py](packages/tentacles/Trading/Exchange/kucoin/kucoin_exchange.py)
- [packages/tentacles/Trading/Exchange/lbank/lbank_exchange.py](packages/tentacles/Trading/Exchange/lbank/lbank_exchange.py)
- [packages/tentacles/Trading/Exchange/mexc/mexc_exchange.py](packages/tentacles/Trading/Exchange/mexc/mexc_exchange.py)
- [packages/tentacles/Trading/Exchange/ndax/ndax_exchange.py](packages/tentacles/Trading/Exchange/ndax/ndax_exchange.py)
- [packages/tentacles/Trading/Exchange/okx/okx_exchange.py](packages/tentacles/Trading/Exchange/okx/okx_exchange.py)
- [packages/tentacles/Trading/Exchange/phemex/phemex_exchange.py](packages/tentacles/Trading/Exchange/phemex/phemex_exchange.py)
- [packages/tentacles/Trading/Exchange/polymarket/ccxt/polymarket_async.py](packages/tentacles/Trading/Exchange/polymarket/ccxt/polymarket_async.py)
- [packages/tentacles/Trading/Exchange/polymarket/ccxt/polymarket_sync.py](packages/tentacles/Trading/Exchange/polymarket/ccxt/polymarket_sync.py)
- [packages/tentacles/Trading/Exchange/polymarket/tests/test_polymarket_exchange.py](packages/tentacles/Trading/Exchange/polymarket/tests/test_polymarket_exchange.py)
- [packages/trading/octobot_trading/exchanges/adapters/abstract_adapter.py](packages/trading/octobot_trading/exchanges/adapters/abstract_adapter.py)
- [packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_adapter.py](packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_adapter.py)
- [packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_clients_cache.py](packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_clients_cache.py)
- [packages/trading/octobot_trading/exchanges/market_filters/market_filter_factory.py](packages/trading/octobot_trading/exchanges/market_filters/market_filter_factory.py)
- [packages/trading/tests/exchanges/__init__.py](packages/trading/tests/exchanges/__init__.py)
- [packages/trading/tests/exchanges/market_filters/test_market_filter_factory.py](packages/trading/tests/exchanges/market_filters/test_market_filter_factory.py)
- [packages/trading/tests/personal_data/portfolios/test_portfolio_value_holder.py](packages/trading/tests/personal_data/portfolios/test_portfolio_value_holder.py)
- [packages/trading/tests_additional/real_exchanges/test_polymarket.py](packages/trading/tests_additional/real_exchanges/test_polymarket.py)

</details>



OctoBot provides a robust integration layer for numerous cryptocurrency exchanges through CCXT and custom connectors. To ensure reliability across diverse API implementations, OctoBot utilizes an automated **Authenticated Exchange Tester** framework. This framework performs live integration tests—including order placement, cancellation, and portfolio fetching—using real API credentials.

## Supported Exchanges

OctoBot supports a wide range of exchanges for both Spot and Futures trading. Each supported exchange has a corresponding test suite in `additional_tests/exchanges_tests/` that validates its specific implementation details, such as fee parsing, order type mapping, and balance filtering.

### Exchange Support Matrix

| Exchange | Spot Support | Futures Support | Notable Characteristics |
| :--- | :---: | :---: | :--- |
| **Binance** | Yes | Yes | Supports sub-accounts and complex stop/take-profit types [additional_tests/exchanges_tests/test_binance.py:31-73](). |
| **Bybit** | Yes | Yes | Dedicated futures testing for linear and inverse contracts [additional_tests/exchanges_tests/test_bybit_futures.py:25-30](). |
| **KuCoin** | Yes | Yes | Includes special order type parsing for market and limit stops [additional_tests/exchanges_tests/test_kucoin.py:43-70](). |
| **OKX** | Yes | Yes | Extensive support for futures and options [additional_tests/exchanges_tests/test_okx_futures.py:25-30](). |
| **Coinbase** | Yes | No | Uses `USE_ORDER_OPERATION_TO_CHECK_API_KEY_RIGHTS` for permission checks [additional_tests/exchanges_tests/test_coinbase.py:30-38](). |
| **MEXC** | Yes | No | Handles symbols that may be untradable via API [additional_tests/exchanges_tests/test_mexc.py:28-40](). |
| **BingX** | Yes | No | Custom stop-market and stop-limit parsing [additional_tests/exchanges_tests/test_bingx.py:29-69](). |
| **AscendEX** | Yes | No | Custom tentacle naming: `AscendEx` [additional_tests/exchanges_tests/test_ascendex.py:28-32](). |
| **Phemex** | Yes | No | Validates portfolio and recent trades [additional_tests/exchanges_tests/test_phemex.py:28-32](). |
| **HollaEx** | Yes | No | Requires real production exchange for stop order tests [additional_tests/exchanges_tests/test_hollaex.py:28-98](). |
| **Polymarket** | Yes (Options) | No | Integrated via custom CCXT-compatible classes for prediction markets [packages/tentacles/Trading/Exchange/polymarket/ccxt/polymarket_async.py:32-67](). |
| **Hyperliquid** | Yes | No | Supported via dedicated exchange tentacles. |

**Sources:** [additional_tests/exchanges_tests/test_binance.py:25-32](), [additional_tests/exchanges_tests/test_kucoin.py:25-30](), [additional_tests/exchanges_tests/test_coinbase.py:26-30](), [additional_tests/exchanges_tests/test_mexc.py:24-28](), [additional_tests/exchanges_tests/test_bingx.py:25-29](), [packages/tentacles/Trading/Exchange/polymarket/ccxt/polymarket_async.py:32-67]().

---

## Authenticated Testing Framework

The testing framework is designed to bridge the gap between abstract trading logic and concrete exchange API behavior. It uses a hierarchical class structure to share common test logic while allowing exchange-specific overrides.

### Tester Class Hierarchy

The framework is built upon `AbstractAuthenticatedExchangeTester`, which defines the core lifecycle of an exchange integration test.

Title: Exchange Tester Inheritance and Code Entities
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Base Spot Tester"]
        B["Base Futures Tester"]
        C["Specific Exchange Implementation"]
    end

    subgraph "Code Entity Space"
        direction TB
        Base["AbstractAuthenticatedExchangeTester"]
        FutureBase["AbstractAuthenticatedFutureExchangeTester"]
        Specific["TestBinanceFuturesAuthenticatedExchange"]
        
        Base -->|Inherits| FutureBase
        FutureBase -->|Inherits| Specific
        
        Base -.->|Defines| T1["test_get_portfolio()"]
        Base -.->|Defines| T2["test_create_and_cancel_limit_orders()"]
        FutureBase -.->|Overrides| T3["test_get_and_set_leverage()"]
    end

    A --- Base
    B --- FutureBase
    C --- Specific
```
**Sources:** [additional_tests/exchanges_tests/abstract_authenticated_exchange_tester.py:66](), [additional_tests/exchanges_tests/abstract_authenticated_future_exchange_tester.py:26-30]().

### Key Components & Data Flow

1.  **Credentials Management**: Tests require a `.env` file (based on `.env.template`) containing real API keys. The `CREDENTIALS_EXCHANGE_NAME` variable links the test to the specific environment variable keys [additional_tests/exchanges_tests/test_binance_futures.py:32]().
2.  **Exchange Manager**: The `get_authenticated_exchange_manager` context manager (imported in tester) initializes a real `ExchangeManager` instance for the duration of the test, configuring the exchange builder with the necessary credentials [additional_tests/exchanges_tests/abstract_authenticated_exchange_tester.py:45]().
3.  **Mocking & Safety**: While tests use real accounts, they typically operate on small percentages of the portfolio (`ORDER_SIZE`) to minimize risk [additional_tests/exchanges_tests/abstract_authenticated_exchange_tester.py:90]().
4.  **Read-Only Protection**: The `expect_not_supported_on_read_only` decorator is used to ensure that exchanges marked as `IS_READ_ONLY_EXCHANGE` correctly raise `trading_errors.NotSupported` errors for write operations [additional_tests/exchanges_tests/abstract_authenticated_exchange_tester.py:52-63]().

Title: Testing Execution Flow
```mermaid
sequenceDiagram
    participant T as "Test Runner (pytest)"
    participant AT as "AbstractAuthenticatedExchangeTester"
    participant EM as "ExchangeManager"
    participant C as "CCXT Connector"
    participant EX as "Real Exchange API"

    T->>AT: "run test_create_and_cancel_limit_orders()"
    AT->>EM: "local_exchange_manager() context"
    EM->>C: "Initialize with API Keys"
    AT->>C: "create_order(symbol, type, side, amount, price)"
    C->>EX: "POST /api/v3/order"
    EX-->>C: "Order Confirmation (ID)"
    C-->>AT: "Order Object"
    AT->>C: "cancel_order(order_id)"
    C->>EX: "DELETE /api/v3/order"
    EX-->>C: "Cancellation Success"
    AT->>AT: "verify portfolio balance updates"
```
**Sources:** [additional_tests/exchanges_tests/abstract_authenticated_exchange_tester.py:123-141](), [additional_tests/exchanges_tests/abstract_authenticated_exchange_tester.py:66-112]().

---

## Implementation Details

### AbstractAuthenticatedExchangeTester
This is the root class for all authenticated tests. It defines configuration variables that subclasses must override to match the exchange's capabilities:

*   `EXCHANGE_NAME`: The identifier used by CCXT [additional_tests/exchanges_tests/abstract_authenticated_exchange_tester.py:68]().
*   `ORDER_SIZE`: Percentage of the available balance to use for test orders [additional_tests/exchanges_tests/abstract_authenticated_exchange_tester.py:90]().
*   `SPECIAL_ORDER_TYPES_BY_EXCHANGE_ID`: A mapping to verify that the exchange connector correctly parses complex types like `STOP_LOSS` or `TAKE_PROFIT` from raw API responses [additional_tests/exchanges_tests/abstract_authenticated_exchange_tester.py:78-87]().
*   `EXPECT_MISSING_FEE_IN_CANCELLED_ORDERS`: Boolean flag for exchanges that do not provide fee data for orders that never filled [additional_tests/exchanges_tests/abstract_authenticated_exchange_tester.py:97]().
*   `local_exchange_manager()`: A context manager used within tests to ensure the `ExchangeManager` is properly built and stopped [additional_tests/exchanges_tests/abstract_authenticated_exchange_tester.py:137-141]().

### AbstractAuthenticatedFutureExchangeTester
Extends the base tester to handle derivative-specific functionality:
*   **Leverage**: Tests `get_leverage()` and `set_leverage()` [additional_tests/exchanges_tests/abstract_authenticated_future_exchange_tester.py:79-84]().
*   **Margin Type**: Validates switching between `ISOLATED` and `CROSS` margin [additional_tests/exchanges_tests/abstract_authenticated_future_exchange_tester.py:107-112]().
*   **Position Management**: Ensures empty positions are correctly reported for both `LINEAR` and `INVERSE` contracts [additional_tests/exchanges_tests/abstract_authenticated_future_exchange_tester.py:38-43]().

**Sources:** [additional_tests/exchanges_tests/abstract_authenticated_exchange_tester.py:66-135](), [additional_tests/exchanges_tests/abstract_authenticated_future_exchange_tester.py:26-115]().

---

## Adding a New Exchange Integration

To add and test a new exchange:

1.  **Create Test File**: Create `additional_tests/exchanges_tests/test_[exchange_name].py`.
2.  **Inherit**: Inherit from `AbstractAuthenticatedExchangeTester` (Spot) or `AbstractAuthenticatedFutureExchangeTester` (Futures).
3.  **Configure Constants**: Set `EXCHANGE_NAME`, `SYMBOL`, and any required flags (e.g., `IS_AUTHENTICATED_REQUEST_CHECK_AVAILABLE`).
4.  **Implement Overrides**: If the exchange has unique behavior (e.g., MEXC's untradable symbols), override the relevant properties [additional_tests/exchanges_tests/test_mexc.py:40-41]().
5.  **Run Tests**:
    ```bash
    pytest additional_tests/exchanges_tests/test_[exchange_name].py
    ```

### Example Configuration (KuCoin Futures)
```python
class TestKucoinFuturesAuthenticatedExchange(
    abstract_authenticated_future_exchange_tester.AbstractAuthenticatedFutureExchangeTester
):
    EXCHANGE_NAME = "kucoin"
    CREDENTIALS_EXCHANGE_NAME = "KUCOIN_FUTURES"
    SYMBOL = "DOT/USDT:USDT"
    ORDER_SIZE = 80
    SUPPORTS_GET_LEVERAGE = False
    USE_ORDER_OPERATION_TO_CHECK_API_KEY_RIGHTS = True
```
[additional_tests/exchanges_tests/test_kucoin_futures.py:25-38]()

**Sources:** [additional_tests/exchanges_tests/test_kucoin_futures.py:25-45](), [additional_tests/exchanges_tests/abstract_authenticated_exchange_tester.py:66-80]().

---

# Page: Trading Engine

# Trading Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/commons/full_requirements.txt](packages/commons/full_requirements.txt)
- [packages/copy/octobot_copy/orders_mirroring/mirrored_order_replication_failure.py](packages/copy/octobot_copy/orders_mirroring/mirrored_order_replication_failure.py)
- [packages/copy/octobot_copy/orders_mirroring/mirrored_order_replication_failure_util.py](packages/copy/octobot_copy/orders_mirroring/mirrored_order_replication_failure_util.py)
- [packages/copy/octobot_copy/orders_mirroring/mirrored_quantity_compute_result.py](packages/copy/octobot_copy/orders_mirroring/mirrored_quantity_compute_result.py)
- [packages/copy/tests/python/orders_mirroring/test_mirrored_order_replication_failure_util.py](packages/copy/tests/python/orders_mirroring/test_mirrored_order_replication_failure_util.py)
- [packages/copy/tests/python/orders_mirroring/test_orders_synchronizer_grace_period.py](packages/copy/tests/python/orders_mirroring/test_orders_synchronizer_grace_period.py)
- [packages/copy/tests/python/orders_mirroring/test_orders_synchronizer_reconciliation.py](packages/copy/tests/python/orders_mirroring/test_orders_synchronizer_reconciliation.py)
- [packages/tentacles/Meta/DSL_operators/exchange_operators/exchange_public_data_operators/ohlcv_operators.py](packages/tentacles/Meta/DSL_operators/exchange_operators/exchange_public_data_operators/ohlcv_operators.py)
- [packages/tentacles/Meta/DSL_operators/exchange_operators/tests/exchange_public_data_operators/__init__.py](packages/tentacles/Meta/DSL_operators/exchange_operators/tests/exchange_public_data_operators/__init__.py)
- [packages/tentacles/Meta/DSL_operators/exchange_operators/tests/exchange_public_data_operators/test_ohlcv_operators.py](packages/tentacles/Meta/DSL_operators/exchange_operators/tests/exchange_public_data_operators/test_ohlcv_operators.py)
- [packages/tentacles/Meta/DSL_operators/exchange_operators/tests/exchange_public_data_operators/test_price_operators.py](packages/tentacles/Meta/DSL_operators/exchange_operators/tests/exchange_public_data_operators/test_price_operators.py)
- [packages/trading/octobot_trading/exchanges/connectors/ccxt/enums.py](packages/trading/octobot_trading/exchanges/connectors/ccxt/enums.py)
- [packages/trading/octobot_trading/exchanges/traders/trader.py](packages/trading/octobot_trading/exchanges/traders/trader.py)
- [packages/trading/octobot_trading/exchanges/util/exchange_market_status_fixer.py](packages/trading/octobot_trading/exchanges/util/exchange_market_status_fixer.py)
- [packages/trading/octobot_trading/modes/abstract_trading_mode.py](packages/trading/octobot_trading/modes/abstract_trading_mode.py)
- [packages/trading/octobot_trading/personal_data/__init__.py](packages/trading/octobot_trading/personal_data/__init__.py)
- [packages/trading/octobot_trading/personal_data/orders/__init__.py](packages/trading/octobot_trading/personal_data/orders/__init__.py)
- [packages/trading/octobot_trading/personal_data/orders/order_util.py](packages/trading/octobot_trading/personal_data/orders/order_util.py)
- [packages/trading/octobot_trading/personal_data/portfolios/portfolio_manager.py](packages/trading/octobot_trading/personal_data/portfolios/portfolio_manager.py)
- [packages/trading/octobot_trading/signals/signal_creation.py](packages/trading/octobot_trading/signals/signal_creation.py)
- [packages/trading/tests/exchanges/traders/test_trader.py](packages/trading/tests/exchanges/traders/test_trader.py)
- [packages/trading/tests/modes/test_abstract_trading_mode.py](packages/trading/tests/modes/test_abstract_trading_mode.py)
- [packages/trading/tests/personal_data/orders/test_decimal_order_adapter.py](packages/trading/tests/personal_data/orders/test_decimal_order_adapter.py)
- [packages/trading/tests/personal_data/orders/test_order_util.py](packages/trading/tests/personal_data/orders/test_order_util.py)

</details>



The Trading Engine is the core subsystem of OctoBot responsible for transforming market analysis (signals) into execution (orders) while managing the bot's financial state (portfolio, positions, and trades). It acts as the bridge between the **Evaluator System**, which suggests market directions, and the **Exchange Integration**, which interacts with real or simulated trading venues.

### Trading Logic Flow

The conversion of signals to orders follows a structured pipeline managed by the `Trader` and the active `Trading Mode`. The `ExchangeManager` coordinates the lifecycle of these components for each configured exchange.

Title: Signal to Order Execution Flow
```mermaid
graph TD
    subgraph "Evaluator Space [octobot_evaluators]"
        S["Evaluator Signal"] --> EM["EvaluatorMatrix"]
    end

    subgraph "Trading Engine Space [octobot_trading]"
        EM --> TM["AbstractTradingMode"]
        TM --> T["Trader"]
        T --> OM["OrdersManager"]
        T --> PM["PortfolioManager"]
        T --> PSM["PositionsManager"]
    end

    subgraph "Exchange Space [octobot_trading.exchanges]"
        OM --> EX["RestExchange / ExchangeSimulator"]
        EX --> OR["Exchange Order / Position"]
    end

    PM -.->|"Check Funds"| T
    OR -.->|"Fill/Cancel Update"| OM
    OM -.->|"Update Balance"| PM
    OR -.->|"Position Change"| PSM
```
Sources: [packages/trading/octobot_trading/exchanges/traders/trader.py:76-80](), [packages/trading/octobot_trading/personal_data/orders/orders_manager.py:101-103](), [packages/trading/octobot_trading/personal_data/portfolios/portfolio_manager.py:41-46]()

---

### Core Components

The Trading Engine is composed of several specialized managers that handle the lifecycle of trading entities. These are initialized to maintain the bot's personal state across different markets.

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Trader** | `Trader` | Central orchestrator for an exchange account; handles order creation and risk [packages/trading/octobot_trading/exchanges/traders/trader.py:76-80](). |
| **Orders Manager** | `OrdersManager` | Tracks open, pending, and closed orders; manages order groups and compliance [packages/trading/octobot_trading/personal_data/orders/orders_manager.py:101-103](). |
| **Portfolio Manager** | `PortfolioManager` | Manages balances, asset valuation, and profitability reference [packages/trading/octobot_trading/personal_data/portfolios/portfolio_manager.py:41-46](). |
| **Trades Manager** | `TradesManager` | Maintains trade history and calculates realized PnL [packages/trading/octobot_trading/personal_data/__init__.py:228-230](). |
| **Positions Manager**| `PositionsManager` | Tracks margin/future positions, leverage, and liquidation prices [packages/trading/octobot_trading/personal_data/positions/positions_manager.py:213-213](). |
| **Trading Mode** | `AbstractTradingMode` | Strategy logic for entry/exit execution (e.g., DCA, Grid, AI) [packages/trading/octobot_trading/modes/abstract_trading_mode.py:55-60](). |

Sources: [packages/trading/octobot_trading/exchanges/traders/trader.py:76-80](), [packages/trading/octobot_trading/personal_data/orders/orders_manager.py:101-103](), [packages/trading/octobot_trading/personal_data/portfolios/portfolio_manager.py:41-46](), [packages/trading/octobot_trading/modes/abstract_trading_mode.py:55-60]()

---

### Order & Portfolio Interaction

The engine ensures that every order is compliant with exchange constraints and that the portfolio accurately reflects locked vs. available funds.

*   **Order Creation**: The `Trader` uses `OrderFactory` to generate order instances from raw exchange data or specific types [packages/trading/octobot_trading/personal_data/orders/order_factory.py:185-186]().
*   **Compliance**: `order_util.get_min_max_amounts` extracts exchange limits (min/max quantity, cost, price) from market data to validate orders before submission [packages/trading/octobot_trading/personal_data/orders/order_util.py:60-94]().
*   **Order Validation**: `order_util.check_cost` verifies if the total order price meets the exchange's minimum cost requirements [packages/trading/octobot_trading/personal_data/orders/order_util.py:97-118]().
*   **Precision Handling**: The `decimal_order_adapter` provides utilities like `decimal_adapt_quantity` and `decimal_adapt_price` to ensure orders match exchange-specific step sizes and decimal limits [packages/trading/octobot_trading/personal_data/orders/__init__.py:166-167]().
*   **Asset Conversion**: The engine provides utilities to convert between assets while respecting market status and liquidity via the `ValueConverter` [packages/trading/octobot_trading/personal_data/portfolios/portfolio_manager.py:161-161]().

Title: Internal Entity Relationships
```mermaid
classDiagram
    class Trader {
        +risk: Decimal
        +is_enabled: bool
        +initialize_impl()
    }
    class PortfolioManager {
        +portfolio: Portfolio
        +portfolio_value_holder: PortfolioValueHolder
        +handle_balance_update_from_order()
    }
    class OrdersManager {
        +orders: OrderedDict
        +order_groups: dict
        +handle_order_update()
    }
    class OrderFactory {
        +create_order_from_raw()
        +create_order_instance()
    }
    class AbstractTradingMode {
        +exchange_manager: ExchangeManager
        +producers: list
        +consumers: list
    }
    
    Trader --> PortfolioManager : manages
    Trader --> OrdersManager : manages
    OrdersManager ..> OrderFactory : uses
    AbstractTradingMode --> Trader : triggers via ExchangeManager
```
Sources: [packages/trading/octobot_trading/exchanges/traders/trader.py:76-80](), [packages/trading/octobot_trading/personal_data/portfolios/portfolio_manager.py:41-46](), [packages/trading/octobot_trading/personal_data/orders/orders_manager.py:101-103](), [packages/trading/octobot_trading/modes/abstract_trading_mode.py:73-81]()

---

### Detailed Subsystems

For in-depth technical documentation on specific components of the Trading Engine, refer to the following child pages:

#### [Trader, Orders & Portfolio](#4.1)
Covers the internal mechanics of the `Trader` class, the state machine for `Order` objects (Open, Filled, Canceled), and how the `Portfolio` handles different asset types. It details the **OrdersManager** logic for tracking exchange IDs and the logic for splitting orders to meet exchange limits via `get_valid_split_orders` [packages/trading/octobot_trading/personal_data/orders/order_util.py:121-140]().
*   **Key Entities**: `Trader`, `Order`, `OrdersManager`, `PortfolioManager`, `TradesManager`, `PositionsManager`.

#### [Trading Modes](#4.2)
Explains the architecture of `AbstractTradingMode` and how signals from evaluators are processed by specific strategies. This section documents built-in modes like **Grid**, **DCA**, and the **AI Trading Mode**. It highlights how trading modes coordinate producers and consumers to handle market signals [packages/trading/octobot_trading/modes/abstract_trading_mode.py:107-111]().
*   **Key Entities**: `AbstractTradingMode`, `AbstractModeCreator`, `AbstractModeDecider`, `AbstractTradingModeConsumer`.

---
Sources: [packages/trading/octobot_trading/personal_data/orders/order_util.py:60-94](), [packages/trading/octobot_trading/modes/abstract_trading_mode.py:55-60](), [packages/trading/octobot_trading/personal_data/portfolios/portfolio_manager.py:94-98]()

---

# Page: Trader, Orders & Portfolio

# Trader, Orders & Portfolio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/commons/full_requirements.txt](packages/commons/full_requirements.txt)
- [packages/commons/octobot_commons/__init__.py](packages/commons/octobot_commons/__init__.py)
- [packages/commons/octobot_commons/symbols/symbol.py](packages/commons/octobot_commons/symbols/symbol.py)
- [packages/commons/octobot_commons/symbols/symbol_util.py](packages/commons/octobot_commons/symbols/symbol_util.py)
- [packages/commons/tests/symbols/test_symbol.py](packages/commons/tests/symbols/test_symbol.py)
- [packages/commons/tests/symbols/test_symbol_util.py](packages/commons/tests/symbols/test_symbol_util.py)
- [packages/copy/octobot_copy/orders_mirroring/mirrored_order_replication_failure.py](packages/copy/octobot_copy/orders_mirroring/mirrored_order_replication_failure.py)
- [packages/copy/octobot_copy/orders_mirroring/mirrored_order_replication_failure_util.py](packages/copy/octobot_copy/orders_mirroring/mirrored_order_replication_failure_util.py)
- [packages/copy/octobot_copy/orders_mirroring/mirrored_quantity_compute_result.py](packages/copy/octobot_copy/orders_mirroring/mirrored_quantity_compute_result.py)
- [packages/copy/tests/python/orders_mirroring/test_mirrored_order_replication_failure_util.py](packages/copy/tests/python/orders_mirroring/test_mirrored_order_replication_failure_util.py)
- [packages/copy/tests/python/orders_mirroring/test_orders_synchronizer_grace_period.py](packages/copy/tests/python/orders_mirroring/test_orders_synchronizer_grace_period.py)
- [packages/copy/tests/python/orders_mirroring/test_orders_synchronizer_reconciliation.py](packages/copy/tests/python/orders_mirroring/test_orders_synchronizer_reconciliation.py)
- [packages/protocol/docs/ExchangeConfig.md](packages/protocol/docs/ExchangeConfig.md)
- [packages/protocol/docs/MarketMakingReferencePair.md](packages/protocol/docs/MarketMakingReferencePair.md)
- [packages/tentacles/Meta/DSL_operators/exchange_operators/exchange_public_data_operators/ohlcv_operators.py](packages/tentacles/Meta/DSL_operators/exchange_operators/exchange_public_data_operators/ohlcv_operators.py)
- [packages/tentacles/Meta/DSL_operators/exchange_operators/tests/exchange_public_data_operators/__init__.py](packages/tentacles/Meta/DSL_operators/exchange_operators/tests/exchange_public_data_operators/__init__.py)
- [packages/tentacles/Meta/DSL_operators/exchange_operators/tests/exchange_public_data_operators/test_ohlcv_operators.py](packages/tentacles/Meta/DSL_operators/exchange_operators/tests/exchange_public_data_operators/test_ohlcv_operators.py)
- [packages/tentacles/Meta/DSL_operators/exchange_operators/tests/exchange_public_data_operators/test_price_operators.py](packages/tentacles/Meta/DSL_operators/exchange_operators/tests/exchange_public_data_operators/test_price_operators.py)
- [packages/trading/octobot_trading/exchange_data/contracts/__init__.py](packages/trading/octobot_trading/exchange_data/contracts/__init__.py)
- [packages/trading/octobot_trading/exchange_data/contracts/contract_factory.py](packages/trading/octobot_trading/exchange_data/contracts/contract_factory.py)
- [packages/trading/octobot_trading/exchange_data/exchange_symbols_data.py](packages/trading/octobot_trading/exchange_data/exchange_symbols_data.py)
- [packages/trading/octobot_trading/exchanges/connectors/ccxt/enums.py](packages/trading/octobot_trading/exchanges/connectors/ccxt/enums.py)
- [packages/trading/octobot_trading/exchanges/connectors/simulator/ccxt_client_simulation.py](packages/trading/octobot_trading/exchanges/connectors/simulator/ccxt_client_simulation.py)
- [packages/trading/octobot_trading/exchanges/traders/trader.py](packages/trading/octobot_trading/exchanges/traders/trader.py)
- [packages/trading/octobot_trading/exchanges/traders/trader_simulator.py](packages/trading/octobot_trading/exchanges/traders/trader_simulator.py)
- [packages/trading/octobot_trading/exchanges/util/exchange_market_status_fixer.py](packages/trading/octobot_trading/exchanges/util/exchange_market_status_fixer.py)
- [packages/trading/octobot_trading/modes/abstract_trading_mode.py](packages/trading/octobot_trading/modes/abstract_trading_mode.py)
- [packages/trading/octobot_trading/personal_data/__init__.py](packages/trading/octobot_trading/personal_data/__init__.py)
- [packages/trading/octobot_trading/personal_data/orders/__init__.py](packages/trading/octobot_trading/personal_data/orders/__init__.py)
- [packages/trading/octobot_trading/personal_data/orders/decimal_order_adapter.py](packages/trading/octobot_trading/personal_data/orders/decimal_order_adapter.py)
- [packages/trading/octobot_trading/personal_data/orders/order_util.py](packages/trading/octobot_trading/personal_data/orders/order_util.py)
- [packages/trading/octobot_trading/personal_data/orders/orders_manager.py](packages/trading/octobot_trading/personal_data/orders/orders_manager.py)
- [packages/trading/octobot_trading/personal_data/portfolios/portfolio_manager.py](packages/trading/octobot_trading/personal_data/portfolios/portfolio_manager.py)
- [packages/trading/octobot_trading/personal_data/portfolios/portfolio_value_holder.py](packages/trading/octobot_trading/personal_data/portfolios/portfolio_value_holder.py)
- [packages/trading/octobot_trading/personal_data/positions/positions_manager.py](packages/trading/octobot_trading/personal_data/positions/positions_manager.py)
- [packages/trading/octobot_trading/personal_data/trades/trades_manager.py](packages/trading/octobot_trading/personal_data/trades/trades_manager.py)
- [packages/trading/octobot_trading/signals/signal_creation.py](packages/trading/octobot_trading/signals/signal_creation.py)
- [packages/trading/tests/exchange_data/test_exchange_symbols_data.py](packages/trading/tests/exchange_data/test_exchange_symbols_data.py)
- [packages/trading/tests/exchanges/connectors/simulator/test_ccxt_client_simulation.py](packages/trading/tests/exchanges/connectors/simulator/test_ccxt_client_simulation.py)
- [packages/trading/tests/exchanges/traders/test_trader.py](packages/trading/tests/exchanges/traders/test_trader.py)
- [packages/trading/tests/modes/test_abstract_trading_mode.py](packages/trading/tests/modes/test_abstract_trading_mode.py)
- [packages/trading/tests/personal_data/orders/test_decimal_order_adapter.py](packages/trading/tests/personal_data/orders/test_decimal_order_adapter.py)
- [packages/trading/tests/personal_data/orders/test_order_util.py](packages/trading/tests/personal_data/orders/test_order_util.py)
- [packages/trading/tests/personal_data/orders/test_orders_manager.py](packages/trading/tests/personal_data/orders/test_orders_manager.py)

</details>



This page documents the core components of the OctoBot trading engine responsible for managing orders, tracking portfolio state, and handling the execution lifecycle. These components bridge the gap between high-level trading signals and low-level exchange interactions.

## Order Management

The order system is built around the `Order` class and its specialized subclasses. It handles everything from compliance with exchange rules (precision, minimum amounts) to complex execution logic like OCO (One-Cancels-the-Other) and trailing stops.

### Order Lifecycle and States
Every order in OctoBot transitions through a series of states managed by `OrderState` objects. This allows for asynchronous tracking of order progress on the exchange or within the simulator.

*   **Creation**: Orders are instantiated via `OrderFactory.create_order_instance` [packages/trading/octobot_trading/personal_data/orders/order_factory.py:81-112]() or `create_order_instance_from_raw` when syncing from an exchange [packages/trading/octobot_trading/personal_data/orders/order_factory.py:34-43]().
*   **Validation**: Before being sent to an exchange, orders are validated against market limits (min/max quantity, price, and cost) using `order_util.get_min_max_amounts` [packages/trading/octobot_trading/personal_data/orders/order_util.py:60-94]() and `order_util.check_cost` [packages/trading/octobot_trading/personal_data/orders/order_util.py:97-118]().
*   **Decimal Adaptation**: To ensure exchange compliance, `decimal_order_adapter` provides utilities like `decimal_adapt_quantity` and `decimal_adapt_price` to truncate values based on exchange precision [packages/trading/octobot_trading/personal_data/orders/decimal_order_adapter.py:66-82]().
*   **Execution**: Orders are managed by the `OrdersManager` [packages/trading/octobot_trading/personal_data/orders/orders_manager.py:43-58](), which tracks open, closed, and pending cancellation orders.

### Order Entities and Utilities
| Entity | Description |
| :--- | :--- |
| `Order` | Base class for all order types (Market, Limit, Stop, etc.) [packages/trading/octobot_trading/personal_data/orders/order.py:63-65](). |
| `OrdersManager` | Central hub for tracking active and historical orders [packages/trading/octobot_trading/personal_data/orders/orders_manager.py:43-58](). |
| `OrderGroup` | Container for related orders (e.g., OCO, Balanced TP/Stop) [packages/trading/octobot_trading/personal_data/orders/order_group.py:22-24](). |
| `PriceTrigger` | Logic to trigger an order when a specific price level is reached [packages/trading/octobot_trading/personal_data/orders/triggers/price_trigger.py:18-20](). |
| `OrderCancelPolicy` | Logic to automatically cancel orders based on time or conditions [packages/trading/octobot_trading/personal_data/orders/orders_manager.py:97-103](). |

**Order Execution Flow**
```mermaid
graph TD
    subgraph "OrderLogicSpace"
        A["AbstractTradingMode"] -- "Signal" --> B["Trader.create_order()"]
        B --> C["OrderFactory.create_order_instance()"]
        C --> D["order_util.check_cost()"]
    end

    subgraph "ExecutionSpace"
        D --> E["OrdersManager.upsert_order_from_raw()"]
        E --> F["ExchangeDispatcher.create_order()"]
        F --> G["OrdersProducer"]
        G -- "Fill/Cancel" --> H["PortfolioManager.handle_balance_update_from_order()"]
    end
```
Sources: [packages/trading/octobot_trading/personal_data/orders/order_factory.py:81-145](), [packages/trading/octobot_trading/personal_data/orders/order_util.py:97-118](), [packages/trading/octobot_trading/personal_data/orders/orders_manager.py:159-160](), [packages/trading/octobot_trading/exchanges/traders/trader.py:28-36]()

## Portfolio Management

The `PortfolioManager` is responsible for maintaining an accurate view of the bot's assets across different accounts (Spot, Future, Margin).

### Portfolio Synchronization
The portfolio can be updated in three ways:
1.  **Direct Update**: Via `BalanceProducer` when receiving a balance update from the exchange.
2.  **Order Filling**: Via `handle_balance_update_from_order`. In simulation, this predicts the new balance; in real trading, it triggers a synchronization event.
3.  **Sub-Portfolio Concept**: OctoBot supports splitting the main portfolio into `SubPortfolio` instances, allowing multiple strategies to operate on the same exchange account without interfering with each other's allocated funds [packages/trading/octobot_trading/personal_data/__init__.py:159-160]().

### Portfolio Entities
| Class | Role |
| :--- | :--- |
| `Portfolio` | Represents the global collection of assets [packages/trading/octobot_trading/personal_data/__init__.py:154](). |
| `SubPortfolio` | A logical partition of a Portfolio for specific trading modes [packages/trading/octobot_trading/personal_data/__init__.py:159](). |
| `PortfolioManager` | Manages updates, conversion of values, and sub-portfolio resolution [packages/trading/octobot_trading/personal_data/__init__.py:160](). |
| `Asset` | Represents a single currency and its amount (total, free, locked) [packages/trading/octobot_trading/personal_data/__init__.py:172](). |

**Portfolio Architecture**
```mermaid
classDiagram
    class PortfolioManager {
        +handle_balance_update(balance)
        +handle_balance_update_from_order(order)
        +get_portfolio(portfolio_type)
    }
    class Portfolio {
        +dict assets
        +get_currency_portfolio(symbol)
    }
    class SubPortfolio {
        +Portfolio parent
        +dict allocated_assets
    }
    class Asset {
        +Decimal total
        +Decimal free
        +Decimal locked
    }
    PortfolioManager "1" *-- "many" Portfolio
    Portfolio "1" *-- "many" Asset
    Portfolio <|-- SubPortfolio
```
Sources: [packages/trading/octobot_trading/personal_data/__init__.py:146-202](), [packages/trading/octobot_trading/personal_data/portfolios/portfolio_manager.py:1-50]()

## Trader and Simulation

The `Trader` class acts as the high-level interface for executing strategies. It handles risk management and authentication.

### Trader Configuration
The `Trader` initializes with risk settings from the configuration [packages/trading/octobot_trading/exchanges/traders/trader.py:85-90](). It uses decorators like `@authentication_required` to handle credential errors [packages/trading/octobot_trading/exchanges/traders/trader.py:63-74]() and `@enabled_or_forced_only` to prevent actions when the bot is paused [packages/trading/octobot_trading/exchanges/traders/trader.py:42-60]().

### Simulated Trading
In simulation mode, `TraderSimulator` [packages/trading/octobot_trading/exchanges/traders/trader_simulator.py:24-31]() mirrors real trader behavior but operates on simulated funds. 

*   **Order Filling Logic**: In simulation, orders are filled by price matching. `OrdersUpdaterSimulator` monitors price updates from the OHLCV or Ticker feed to trigger limit/stop conditions.
*   **Exchange Simulation**: `CCXTClientSimulation` provides the low-level mock for exchange methods like `create_order` and `fetch_balance` [packages/trading/octobot_trading/exchanges/connectors/simulator/ccxt_client_simulation.py:1-50]().

**Simulation Entity Mapping**
```mermaid
graph LR
    subgraph "CodeEntitySpace"
        TS["TraderSimulator"]
        OMS["OrdersManager"]
        PM["PortfolioManager"]
        CCS["CCXTClientSimulation"]
    end

    subgraph "SystemProcess"
        TS -- "Uses" --> OMS
        OMS -- "Triggers" --> PM
        TS -- "Calls" --> CCS
    end

    style TS stroke-dasharray: 5 5
    style CCS stroke-dasharray: 2 2
```
Sources: [packages/trading/octobot_trading/exchanges/traders/trader_simulator.py:24-31](), [packages/trading/octobot_trading/exchanges/traders/trader.py:76-103]()

### Technical Components Summary
| Class/Function | Role |
| :--- | :--- |
| `Trader` | High-level interface for order creation and risk settings [packages/trading/octobot_trading/exchanges/traders/trader.py:76-103](). |
| `OrdersManager` | Stores and filters orders by status (Open, Closed, etc.) [packages/trading/octobot_trading/personal_data/orders/orders_manager.py:72-95](). |
| `order_util.get_valid_split_orders` | Splits large orders into smaller ones to meet exchange max limits [packages/trading/octobot_trading/personal_data/orders/order_util.py:121-140](). |
| `decimal_order_adapter.decimal_adapt_order_quantity_because_fees` | Adjusts buy order quantity to ensure enough quote currency remains for fees [packages/trading/octobot_trading/personal_data/orders/decimal_order_adapter.py:138-158](). |
| `TradesManager` | Tracks executed trades and calculates realized PnL [packages/trading/octobot_trading/personal_data/trades/trades_manager.py:20-40](). |

Sources: [packages/trading/octobot_trading/exchanges/traders/trader.py:76-152](), [packages/trading/octobot_trading/personal_data/orders/orders_manager.py:43-118](), [packages/trading/octobot_trading/personal_data/orders/order_util.py:1-140](), [packages/trading/octobot_trading/personal_data/orders/decimal_order_adapter.py:1-158]()

---

# Page: Trading Modes

# Trading Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/async_channel/async_channel/util/__init__.py](packages/async_channel/async_channel/util/__init__.py)
- [packages/async_channel/async_channel/util/synchronization_util.py](packages/async_channel/async_channel/util/synchronization_util.py)
- [packages/copy/octobot_copy/copiers/account_copier.py](packages/copy/octobot_copy/copiers/account_copier.py)
- [packages/copy/octobot_copy/entities/account_copy_settings.py](packages/copy/octobot_copy/entities/account_copy_settings.py)
- [packages/copy/octobot_copy/errors.py](packages/copy/octobot_copy/errors.py)
- [packages/copy/octobot_copy/exchange/__init__.py](packages/copy/octobot_copy/exchange/__init__.py)
- [packages/copy/octobot_copy/exchange/exchange_interface.py](packages/copy/octobot_copy/exchange/exchange_interface.py)
- [packages/copy/octobot_copy/exchange/market.py](packages/copy/octobot_copy/exchange/market.py)
- [packages/copy/octobot_copy/exchange/orders.py](packages/copy/octobot_copy/exchange/orders.py)
- [packages/copy/octobot_copy/exchange/portfolio.py](packages/copy/octobot_copy/exchange/portfolio.py)
- [packages/copy/octobot_copy/orders_mirroring/orders_synchronizer.py](packages/copy/octobot_copy/orders_mirroring/orders_synchronizer.py)
- [packages/copy/octobot_copy/rebalancing/__init__.py](packages/copy/octobot_copy/rebalancing/__init__.py)
- [packages/copy/octobot_copy/rebalancing/planner/__init__.py](packages/copy/octobot_copy/rebalancing/planner/__init__.py)
- [packages/copy/octobot_copy/rebalancing/planner/base_rebalance_actions_planner.py](packages/copy/octobot_copy/rebalancing/planner/base_rebalance_actions_planner.py)
- [packages/copy/octobot_copy/rebalancing/planner/historical_configuration_rebalance_actions_planner.py](packages/copy/octobot_copy/rebalancing/planner/historical_configuration_rebalance_actions_planner.py)
- [packages/copy/octobot_copy/rebalancing/rebalancer/__init__.py](packages/copy/octobot_copy/rebalancing/rebalancer/__init__.py)
- [packages/copy/octobot_copy/rebalancing/rebalancer/futures_rebalancer.py](packages/copy/octobot_copy/rebalancing/rebalancer/futures_rebalancer.py)
- [packages/copy/octobot_copy/rebalancing/rebalancer/rebalancer.py](packages/copy/octobot_copy/rebalancing/rebalancer/rebalancer.py)
- [packages/copy/octobot_copy/rebalancing/rebalancer/spot_rebalancer.py](packages/copy/octobot_copy/rebalancing/rebalancer/spot_rebalancer.py)
- [packages/copy/octobot_copy/rebalancing/rebalancing_client_interface.py](packages/copy/octobot_copy/rebalancing/rebalancing_client_interface.py)
- [packages/copy/tests/python/__init__.py](packages/copy/tests/python/__init__.py)
- [packages/copy/tests/python/conftest.py](packages/copy/tests/python/conftest.py)
- [packages/copy/tests/python/functional_tests/test_rebalance_plan_and_execution.py](packages/copy/tests/python/functional_tests/test_rebalance_plan_and_execution.py)
- [packages/copy/tests/python/orders_mirroring/test_orders_synchronizer.py](packages/copy/tests/python/orders_mirroring/test_orders_synchronizer.py)
- [packages/copy/tests/python/orders_mirroring/test_orders_synchronizer_live_portfolio_sync.py](packages/copy/tests/python/orders_mirroring/test_orders_synchronizer_live_portfolio_sync.py)
- [packages/flow/octobot_flow/constants.py](packages/flow/octobot_flow/constants.py)
- [packages/flow/octobot_flow/logic/actions/account_copy_util.py](packages/flow/octobot_flow/logic/actions/account_copy_util.py)
- [packages/flow/tests/functionnal_tests/trading_modes_actions/simulator/test_grid_trading_mode_action.py](packages/flow/tests/functionnal_tests/trading_modes_actions/simulator/test_grid_trading_mode_action.py)
- [packages/flow/tests/functionnal_tests/trading_modes_actions/simulator/test_grid_trading_mode_sync_grace_period.py](packages/flow/tests/functionnal_tests/trading_modes_actions/simulator/test_grid_trading_mode_sync_grace_period.py)
- [packages/tentacles/Meta/DSL_operators/exchange_operators/exchange_public_data_operators/ticker_operators.py](packages/tentacles/Meta/DSL_operators/exchange_operators/exchange_public_data_operators/ticker_operators.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/exchanges.py](packages/tentacles/Services/Interfaces/node_api_interface/api/routes/exchanges.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/core/exchanges.py](packages/tentacles/Services/Interfaces/node_api_interface/core/exchanges.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/tests/core/test_exchanges.py](packages/tentacles/Services/Interfaces/node_api_interface/tests/core/test_exchanges.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/tests/test_exchanges_api.py](packages/tentacles/Services/Interfaces/node_api_interface/tests/test_exchanges_api.py)
- [packages/tentacles/Services/Interfaces/web_interface/models/dsl.py](packages/tentacles/Services/Interfaces/web_interface/models/dsl.py)
- [packages/tentacles/Services/Services_bases/telegram_api_service/telegram_api.py](packages/tentacles/Services/Services_bases/telegram_api_service/telegram_api.py)
- [packages/tentacles/Services/Services_feeds/exchange_service_feed/exchange_feed.py](packages/tentacles/Services/Services_feeds/exchange_service_feed/exchange_feed.py)
- [packages/tentacles/Trading/Blockchain_wallet/evm/__init__.py](packages/tentacles/Trading/Blockchain_wallet/evm/__init__.py)
- [packages/tentacles/Trading/Blockchain_wallet/evm/evm_blockchain_wallet.py](packages/tentacles/Trading/Blockchain_wallet/evm/evm_blockchain_wallet.py)
- [packages/tentacles/Trading/Blockchain_wallet/evm/metadata.json](packages/tentacles/Trading/Blockchain_wallet/evm/metadata.json)
- [packages/tentacles/Trading/Blockchain_wallet/evm/tests/test_evm_blockchain_wallet.py](packages/tentacles/Trading/Blockchain_wallet/evm/tests/test_evm_blockchain_wallet.py)
- [packages/tentacles/Trading/Exchange/polymarket/ccxt/polymarket_pro.py](packages/tentacles/Trading/Exchange/polymarket/ccxt/polymarket_pro.py)
- [packages/tentacles/Trading/Exchange/polymarket/polymarket_exchange.py](packages/tentacles/Trading/Exchange/polymarket/polymarket_exchange.py)
- [packages/tentacles/Trading/Mode/daily_trading_mode/daily_trading.py](packages/tentacles/Trading/Mode/daily_trading_mode/daily_trading.py)
- [packages/tentacles/Trading/Mode/dip_analyser_trading_mode/dip_analyser_trading.py](packages/tentacles/Trading/Mode/dip_analyser_trading_mode/dip_analyser_trading.py)
- [packages/tentacles/Trading/Mode/grid_trading_mode/grid_trading.py](packages/tentacles/Trading/Mode/grid_trading_mode/grid_trading.py)
- [packages/tentacles/Trading/Mode/index_trading_mode/index_trading.py](packages/tentacles/Trading/Mode/index_trading_mode/index_trading.py)
- [packages/tentacles/Trading/Mode/index_trading_mode/tests/test_index_trading_mode.py](packages/tentacles/Trading/Mode/index_trading_mode/tests/test_index_trading_mode.py)
- [packages/tentacles/Trading/Mode/market_making_trading_mode/market_making_trading.py](packages/tentacles/Trading/Mode/market_making_trading_mode/market_making_trading.py)
- [packages/tentacles/Trading/Mode/market_making_trading_mode/tests/test_market_making_trading.py](packages/tentacles/Trading/Mode/market_making_trading_mode/tests/test_market_making_trading.py)
- [packages/tentacles/Trading/Mode/profile_copy_trading_mode/profile_copy_trading.py](packages/tentacles/Trading/Mode/profile_copy_trading_mode/profile_copy_trading.py)
- [packages/tentacles/Trading/Mode/profile_copy_trading_mode/profile_distribution.py](packages/tentacles/Trading/Mode/profile_copy_trading_mode/profile_distribution.py)
- [packages/tentacles/Trading/Mode/profile_copy_trading_mode/resources/ProfileCopyTradingMode.md](packages/tentacles/Trading/Mode/profile_copy_trading_mode/resources/ProfileCopyTradingMode.md)
- [packages/tentacles/Trading/Mode/profile_copy_trading_mode/tests/test_profile_copy_trading.py](packages/tentacles/Trading/Mode/profile_copy_trading_mode/tests/test_profile_copy_trading.py)
- [packages/tentacles/Trading/Mode/profile_copy_trading_mode/tests/test_profile_distribution.py](packages/tentacles/Trading/Mode/profile_copy_trading_mode/tests/test_profile_distribution.py)
- [packages/tentacles/Trading/Mode/simple_market_making_trading_mode/api/api_handlers.py](packages/tentacles/Trading/Mode/simple_market_making_trading_mode/api/api_handlers.py)
- [packages/tentacles/Trading/Mode/simple_market_making_trading_mode/api/core.py](packages/tentacles/Trading/Mode/simple_market_making_trading_mode/api/core.py)
- [packages/tentacles/Trading/Mode/simple_market_making_trading_mode/simple_market_making_profile_data_adapter.py](packages/tentacles/Trading/Mode/simple_market_making_trading_mode/simple_market_making_profile_data_adapter.py)
- [packages/tentacles/Trading/Mode/simple_market_making_trading_mode/simple_market_making_trading.py](packages/tentacles/Trading/Mode/simple_market_making_trading_mode/simple_market_making_trading.py)
- [packages/tentacles/Trading/Mode/simple_market_making_trading_mode/tests/api/conftest.py](packages/tentacles/Trading/Mode/simple_market_making_trading_mode/tests/api/conftest.py)
- [packages/tentacles/Trading/Mode/simple_market_making_trading_mode/tests/api/test_api_handlers.py](packages/tentacles/Trading/Mode/simple_market_making_trading_mode/tests/api/test_api_handlers.py)
- [packages/tentacles/Trading/Mode/simple_market_making_trading_mode/tests/api/test_core.py](packages/tentacles/Trading/Mode/simple_market_making_trading_mode/tests/api/test_core.py)
- [packages/tentacles/Trading/Mode/simple_market_making_trading_mode/tests/api/test_market_making_api.py](packages/tentacles/Trading/Mode/simple_market_making_trading_mode/tests/api/test_market_making_api.py)
- [packages/tentacles/Trading/Mode/simple_market_making_trading_mode/tests/functional_tests/test_api.py](packages/tentacles/Trading/Mode/simple_market_making_trading_mode/tests/functional_tests/test_api.py)
- [packages/tentacles/Trading/Mode/simple_market_making_trading_mode/tests/test_simple_market_making_trading.py](packages/tentacles/Trading/Mode/simple_market_making_trading_mode/tests/test_simple_market_making_trading.py)
- [packages/tentacles/Trading/Mode/staggered_orders_trading_mode/staggered_orders_trading.py](packages/tentacles/Trading/Mode/staggered_orders_trading_mode/staggered_orders_trading.py)
- [packages/trading/octobot_trading/modes/channel/abstract_mode_producer.py](packages/trading/octobot_trading/modes/channel/abstract_mode_producer.py)
- [packages/trading/octobot_trading/modes/channel/mode.py](packages/trading/octobot_trading/modes/channel/mode.py)
- [packages/trading/octobot_trading/personal_data/orders/order_factory.py](packages/trading/octobot_trading/personal_data/orders/order_factory.py)
- [packages/trading/octobot_trading/personal_data/portfolios/channel/balance.py](packages/trading/octobot_trading/personal_data/portfolios/channel/balance.py)
- [packages/trading/tests/modes/test_abstract_mode_producer.py](packages/trading/tests/modes/test_abstract_mode_producer.py)
- [packages/trading/tests/personal_data/orders/test_order_factory.py](packages/trading/tests/personal_data/orders/test_order_factory.py)

</details>



Trading Modes in OctoBot define the high-level logic and execution strategy for how the bot interacts with markets. While Evaluators provide signals (Buy, Sell, Neutral), the Trading Mode determines exactly how to translate those signals into orders, manage portfolio allocation, and handle specific strategy archetypes like Grid trading, DCA, or Index rebalancing.

## Architecture Overview

The trading mode system is built on a provider-consumer architecture that separates signal processing from order execution. This allows the same trading logic to be applied across different exchange types (Spot, Futures) with minimal modification.

### Key Base Classes

*   **`AbstractTradingMode`**: The base class for all trading modes. It defines the lifecycle and common utilities for interacting with the `Trader` and `ExchangeManager`. [packages/trading/octobot_trading/modes/channel/mode.py:29-30]()
*   **`AbstractTradingModeProducer`**: Responsible for monitoring market data, evaluators, or external feeds (like TradingView webhooks) and triggering trading actions. [packages/trading/octobot_trading/modes/channel/abstract_mode_producer.py:18-20]()
*   **`AbstractTradingModeConsumer`**: Handles the actual creation of orders on the exchange. It implements the `create_new_orders` method which is called when the producer triggers an action. [packages/tentacles/Trading/Mode/index_trading_mode/index_trading.py:63-69]()

### Trading Mode Execution Flow

The following diagram illustrates how a Trading Mode orchestrates data from Evaluators to the Exchange.

**Trading Mode Execution Flow**
```mermaid
graph TD
    subgraph "Evaluator Space"
        E["EvaluatorMatrix"] -- "Signals" --> P["AbstractTradingModeProducer"]
    end

    subgraph "Trading Mode Logic"
        P -- "Trigger" --> C["AbstractTradingModeConsumer"]
        C -- "Logic (e.g., Rebalancing)" --> RM["AbstractRebalancer"]
        RM -- "Plan" --> BP["BaseRebalanceActionsPlanner"]
    end

    subgraph "Execution Space"
        C -- "create_order()" --> T["Trader"]
        T -- "execute()" --> EX["AbstractExchange"]
    end

    subgraph "Data Space"
        EX -- "Updates" --> PD["PortfolioManager"]
        PD -- "Context" --> C
    end
```
Sources: [packages/tentacles/Trading/Mode/index_trading_mode/index_trading.py:69-79](), [packages/copy/octobot_copy/rebalancing/rebalancer/rebalancer.py:36-42](), [packages/copy/octobot_copy/rebalancing/planner/base_rebalance_actions_planner.py:32-37]()

---

## Built-in Trading Modes

### Index Trading Mode
The Index Trading Mode maintains a portfolio distribution based on a predefined or dynamic list of assets. It periodically rebalances the portfolio to match target ratios.

*   **Rebalancing Logic**: Uses a `Rebalancer` (Spot or Futures) to calculate the difference between current holdings and target ratios. It follows a 3-step process: ensure funds, sell targeted coins for reference market, and split reference market into targeted coins. [packages/tentacles/Trading/Mode/index_trading_mode/index_trading.py:90-114]()
*   **Trigger**: Rebalancing is triggered by the `IndexTradingModeProducer` based on a `refresh_interval` or significant price deviations defined by `REBALANCE_TRIGGER_MIN_PERCENT`. [packages/tentacles/Trading/Mode/index_trading_mode/index_trading.py:138-141]()
*   **Implementation**:
    *   `IndexTradingMode`: Main class coordinating the rebalance. [packages/tentacles/Trading/Mode/index_trading_mode/index_trading.py:43-47]()
    *   `SpotRebalancer`: Handles asset swaps in spot markets, including "efficient" delta-based rebalancing to reduce transaction counts. [packages/copy/octobot_copy/rebalancing/rebalancer/spot_rebalancer.py:32-42]()
    *   `FuturesRebalancer`: Adjusts position sizes for perpetual contracts. [packages/copy/octobot_copy/rebalancing/rebalancer/futures_rebalancer.py:1-10]()

Sources: [packages/tentacles/Trading/Mode/index_trading_mode/index_trading.py:90-114](), [packages/tentacles/Trading/Mode/index_trading_mode/index_trading.py:138-141](), [packages/tentacles/Trading/Mode/index_trading_mode/index_trading.py:43-47](), [packages/copy/octobot_copy/rebalancing/rebalancer/spot_rebalancer.py:32-42](), [packages/copy/octobot_copy/rebalancing/rebalancer/futures_rebalancer.py:1-10]()

### Profile Copy Trading
This mode allows OctoBot to mirror the portfolio or positions of a specific profile (often from OctoBot Cloud or a public leaderboard). It inherits from `IndexTradingMode`. [packages/tentacles/Trading/Mode/profile_copy_trading_mode/profile_copy_trading.py:37]()

*   **Distribution Source**: Can copy either `POSITIONS` or the entire `PORTFOLIO` distribution. [packages/tentacles/Trading/Mode/profile_copy_trading_mode/profile_distribution.py:1-10]()
*   **Allocation**: Uses `per_exchange_profile_portfolio_ratio` to determine the percentage of the local portfolio allocated to each copied profile, ensuring total allocation does not exceed 100%. [packages/tentacles/Trading/Mode/profile_copy_trading_mode/tests/test_profile_copy_trading.py:102-113]()
*   **Order Mirroring**: Uses `OrdersSynchronizer` to sync open orders from a reference account to the local exchange. It implements a grace period for orphaned orders via `mirrored_orphan_cancel_grace_seconds`. [packages/copy/octobot_copy/copiers/account_copier.py:40-46](), [packages/copy/octobot_copy/orders_mirroring/orders_synchronizer.py:105-110]()

Sources: [packages/tentacles/Trading/Mode/profile_copy_trading_mode/profile_copy_trading.py:37](), [packages/tentacles/Trading/Mode/profile_copy_trading_mode/profile_distribution.py:1-10](), [packages/tentacles/Trading/Mode/profile_copy_trading_mode/tests/test_profile_copy_trading.py:102-113](), [packages/copy/octobot_copy/copiers/account_copier.py:40-46](), [packages/copy/octobot_copy/orders_mirroring/orders_synchronizer.py:105-120]()

### Simple Market Making
The Simple Market Making mode provides liquidity by placing multiple limit orders on both sides of the order book (Bids and Asks). It supports advanced features like reference price formulas and hedging.

*   **Order Distribution**: Creates a spread defined by `MIN_SPREAD` and `MAX_SPREAD`. [packages/tentacles/Trading/Mode/simple_market_making_trading_mode/simple_market_making_trading.py:117-125]()
*   **Advanced Reference Price**: Can calculate midpoint prices using DSL formulas (e.g., `price('BTC/USDT') * 1.001`) or weighted averages across multiple exchanges. [packages/tentacles/Trading/Mode/simple_market_making_trading_mode/api/core.py:91-100]()
*   **Hedging**: Includes a `HedgingEngine` to offset exposure on other exchanges or pairs. [packages/tentacles/Trading/Mode/simple_market_making_trading_mode/simple_market_making_trading.py:89-93]()
*   **Volume Adaptation**: Can auto-adapt order sizes based on `PERCENT_DAILY_TRADING_VOLUME`. [packages/tentacles/Trading/Mode/simple_market_making_trading_mode/simple_market_making_trading.py:63-66]()

Sources: [packages/tentacles/Trading/Mode/simple_market_making_trading_mode/simple_market_making_trading.py:117-125](), [packages/tentacles/Trading/Mode/simple_market_making_trading_mode/api/core.py:91-100](), [packages/tentacles/Trading/Mode/simple_market_making_trading_mode/simple_market_making_trading.py:89-93](), [packages/tentacles/Trading/Mode/simple_market_making_trading_mode/simple_market_making_trading.py:63-66]()

### Staggered Orders
An advanced grid-like trading mode that places orders across a wide price range.

*   **Modes**: Supports various allocation profiles like `MOUNTAIN`, `VALLEY`, `SELL_SLOPE`, and `BUY_SLOPE`. [packages/tentacles/Trading/Mode/staggered_orders_trading_mode/staggered_orders_trading.py:44-51]()
*   **Trailing**: Supports trailing orders up or down to follow price trends. [packages/tentacles/Trading/Mode/staggered_orders_trading_mode/staggered_orders_trading.py:134-136]()
*   **Operational Depth**: Manages a subset of the total grid (operational depth) to optimize capital usage. [packages/tentacles/Trading/Mode/staggered_orders_trading_mode/staggered_orders_trading.py:131]()

Sources: [packages/tentacles/Trading/Mode/staggered_orders_trading_mode/staggered_orders_trading.py:44-51](), [packages/tentacles/Trading/Mode/staggered_orders_trading_mode/staggered_orders_trading.py:134-136](), [packages/tentacles/Trading/Mode/staggered_orders_trading_mode/staggered_orders_trading.py:131]()

### DCA & Grid Trading
*   **DCA (Dollar Cost Averaging)**: Periodically purchases an asset to reduce the impact of volatility. [packages/tentacles/Trading/Mode/dca_trading_mode/dca_trading.py:1-10]()
*   **Grid Trading**: Places a grid of buy and sell orders at fixed intervals to profit from sideways market movements. [packages/tentacles/Trading/Mode/grid_trading_mode/grid_trading.py:1-10]()

Sources: [packages/tentacles/Trading/Mode/dca_trading_mode/dca_trading.py:1-10](), [packages/tentacles/Trading/Mode/grid_trading_mode/grid_trading.py:1-10]()

### DSL & AI Trading
*   **DSL Trading Mode**: Executes strategies defined in OctoBot's Domain Specific Language, allowing for complex logic without writing Python code. [packages/trading/octobot_trading/modes/mode_dsl_factory.py:1-10]()
*   **AI Trading**: Leverages LLMs or deep agents to generate trading signals and manage positions. [packages/tentacles/Trading/Mode/simple_market_making_trading_mode/api/core.py:44-45]()

Sources: [packages/trading/octobot_trading/modes/mode_dsl_factory.py:1-10](), [packages/tentacles/Trading/Mode/simple_market_making_trading_mode/api/core.py:44-45]()

---

## Technical Components

### Rebalancer Architecture
The Rebalancer is a specialized component used by Index and Copy Trading modes to align the current portfolio with a target state.

| Class | Responsibility |
| :--- | :--- |
| `AbstractRebalancer` | Base interface for executing rebalance actions. [packages/copy/octobot_copy/rebalancing/rebalancer/rebalancer.py:36-39]() |
| `BaseRebalanceActionsPlanner` | Calculates target ratios and identifies necessary swaps/buys/sells. [packages/copy/octobot_copy/rebalancing/planner/base_rebalance_actions_planner.py:32-37]() |
| `SpotRebalancer` | Implements spot-specific logic like `try_efficient_spot_rebalance`. [packages/copy/octobot_copy/rebalancing/rebalancer/spot_rebalancer.py:38-42]() |
| `OrdersInterface` | Provides a unified API for the rebalancer to create orders via the Trading Mode. [packages/copy/octobot_copy/exchange/orders.py:24-29]() |

Sources: [packages/copy/octobot_copy/rebalancing/rebalancer/rebalancer.py:36-42](), [packages/copy/octobot_copy/rebalancing/planner/base_rebalance_actions_planner.py:32-37](), [packages/copy/octobot_copy/rebalancing/rebalancer/spot_rebalancer.py:32-35]()

### Portfolio Integration
Trading modes interact with the portfolio via the `PortfolioInterface`, which abstracts the underlying `PortfolioManager`.

*   **Holdings Analysis**: Uses `get_holdings_ratio` to determine current asset distribution. [packages/copy/octobot_copy/exchange/portfolio.py:21-27]()
*   **Available Funds**: `get_free_reference_market_holding` checks for tradable quote currency. [packages/copy/octobot_copy/exchange/portfolio.py:46-48]()

**Entity Mapping: Trading Mode to Code**
```mermaid
graph LR
    subgraph "Natural Language Space"
        TM["Trading Mode"]
        RB["Rebalancing"]
        PL["Planner"]
    end

    subgraph "Code Entity Space"
        TM_C["AbstractTradingMode"]
        RB_C["AbstractRebalancer"]
        PL_C["BaseRebalanceActionsPlanner"]
        OI_C["OrdersInterface"]
        
        TM_C -- "initializes" --> RB_C
        RB_C -- "uses" --> PL_C
        RB_C -- "creates orders via" --> OI_C
        OI_C -- "calls" --> TM_C
    end
```
Sources: [packages/tentacles/Trading/Mode/index_trading_mode/index_trading.py:87-88](), [packages/copy/octobot_copy/rebalancing/rebalancer/rebalancer.py:41-43](), [packages/copy/octobot_copy/exchange/orders.py:63-72]()

### Order Mirroring and Synchronization
For copy trading and grid synchronization, the `OrdersSynchronizer` manages the lifecycle of mirrored orders.

*   **Orphan Detection**: `_cancel_mirrored_orphan_orders` identifies orders on the copier exchange that no longer exist in the reference account. [packages/copy/octobot_copy/orders_mirroring/orders_synchronizer.py:65-74]()
*   **Grace Period**: To avoid premature cancellations due to network latency, a grace period is implemented via `get_mirrored_orphan_grace_started_at`. [packages/copy/octobot_copy/orders_mirroring/orders_synchronizer.py:105-120]()
*   **Quantity Adaptation**: `adapt_order_quantity_and_target_price_for_order_creation` ensures mirrored orders account for exchange fees. [packages/copy/octobot_copy/exchange/orders.py:84-92]()

Sources: [packages/copy/octobot_copy/orders_mirroring/orders_synchronizer.py:65-74](), [packages/copy/octobot_copy/orders_mirroring/orders_synchronizer.py:105-120](), [packages/copy/octobot_copy/exchange/orders.py:84-110]()

### Error Handling
The trading engine defines specific exceptions for mode-related failures:
*   `MissingMinimalExchangeTradeVolume`: Raised when funds are insufficient for a rebalance step. [packages/copy/octobot_copy/rebalancing/rebalancer/rebalancer.py:66-70]()
*   `RebalanceAborted`: Generic failure in the rebalancing pipeline. [packages/copy/octobot_copy/errors.py:13-14]()
*   `ForceResetOrdersException`: Used in Staggered Orders to trigger a full grid reset. [packages/tentacles/Trading/Mode/staggered_orders_trading_mode/staggered_orders_trading.py:53-54]()

Sources: [packages/copy/octobot_copy/rebalancing/rebalancer/rebalancer.py:66-70](), [packages/copy/octobot_copy/errors.py:13-14](), [packages/tentacles/Trading/Mode/staggered_orders_trading_mode/staggered_orders_trading.py:53-54]()

## Implementation Checklist for New Modes
To implement a new trading mode, one must:
1. Inherit from `AbstractTradingMode`. [packages/trading/octobot_trading/modes/channel/mode.py:29-30]()
2. Implement `init_user_inputs` for configuration. [packages/tentacles/Trading/Mode/simple_market_making_trading_mode/simple_market_making_trading.py:100-104]()
3. Define a `Producer` (inheriting from `AbstractTradingModeProducer`) to listen to specific market events. [packages/trading/octobot_trading/modes/channel/abstract_mode_producer.py:18-20]()
4. Define a `Consumer` (inheriting from `AbstractTradingModeConsumer`) to implement order creation logic in `create_new_orders`. [packages/tentacles/Trading/Mode/index_trading_mode/index_trading.py:63-69]()

Sources: [packages/tentacles/Trading/Mode/index_trading_mode/index_trading.py:63-74](), [packages/trading/octobot_trading/modes/channel/mode.py:29-30](), [packages/tentacles/Trading/Mode/simple_market_making_trading_mode/simple_market_making_trading.py:100-104]()

---

# Page: Evaluators & Strategy Engine

# Evaluators & Strategy Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev_requirements.txt](dev_requirements.txt)
- [octobot/backtesting/abstract_backtesting_test.py](octobot/backtesting/abstract_backtesting_test.py)
- [octobot/community/errors_upload/sentry_aiohttp_transport.py](octobot/community/errors_upload/sentry_aiohttp_transport.py)
- [octobot/strategy_optimizer/optimizer_data_files/ExchangeHistoryDataCollector_1711122002.311132.data](octobot/strategy_optimizer/optimizer_data_files/ExchangeHistoryDataCollector_1711122002.311132.data)
- [setup.cfg](setup.cfg)
- [tests/functional_tests/evaluators_tests/__init__.py](tests/functional_tests/evaluators_tests/__init__.py)
- [tests/functional_tests/evaluators_tests/abstract_TA_test.py](tests/functional_tests/evaluators_tests/abstract_TA_test.py)
- [tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py](tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py)
- [tests/static/AbstractExchangeHistoryCollector_1586017993.616272.data](tests/static/AbstractExchangeHistoryCollector_1586017993.616272.data)
- [tests/static/config.json](tests/static/config.json)
- [tests/static/default_tentacles_config.json](tests/static/default_tentacles_config.json)
- [tests/test_utils/config.py](tests/test_utils/config.py)
- [tests/test_utils/data_bank.py](tests/test_utils/data_bank.py)
- [tests/test_utils/memory_check_util.py](tests/test_utils/memory_check_util.py)
- [tests/unit_tests/community/errors_upload/test_sentry_aiohttp_transport.py](tests/unit_tests/community/errors_upload/test_sentry_aiohttp_transport.py)

</details>



OctoBot's analysis engine is built on a modular "Evaluator" system. Evaluators are responsible for consuming data—ranging from raw market OHLCV to social media sentiment and LLM analysis—and transforming it into standardized signals. These signals are aggregated within a central **Matrix** to drive trading decisions.

The system is managed primarily by the `EvaluatorProducer` [octobot/producers/evaluator_producer.py:27-30](), which initializes the evaluation environment, creates the signal matrix via the `evaluator_api`, and manages the lifecycle of analysis tentacles.

### Analysis Pipeline Overview

The evaluation process follows a structured flow from data acquisition to signal generation:
1.  **Data Ingestion**: Market data (via `ExchangeProducer` [octobot/producers/exchange_producer.py:28-30]()) or external feeds (via `ServiceFeedProducer` [octobot/producers/service_feed_producer.py:29-32]()) provide raw inputs.
2.  **Evaluation**: Specialized Evaluator tentacles process this data. The `EvaluatorProducer` triggers their creation via the `EVALUATOR` action [octobot/producers/evaluator_producer.py:54-62]().
3.  **Signal Matrix**: Evaluators publish their findings to a central matrix identified by a unique `matrix_id` [octobot/producers/evaluator_producer.py:42]().
4.  **Strategy Consumption**: Trading modes listen to the matrix to decide when to open or close positions based on `EvaluatorStates` (e.g., `VERY_LONG`, `SHORT`).

#### System Architecture Diagram
This diagram illustrates the relationship between the producers and the evaluation entities.

```mermaid
graph TD
    subgraph "Producers [octobot/producers/]"
        EP["ExchangeProducer"]
        SFP["ServiceFeedProducer"]
        EvP["EvaluatorProducer"]
    end

    subgraph "Evaluator Engine [octobot_evaluators]"
        Matrix["Matrix (evaluator_api.create_matrix)"]
        Chan["Evaluator Channels"]
    end

    subgraph "Analysis Tentacles"
        TA["TAEvaluator (Technical Analysis)"]
        Social["SocialEvaluator (Sentiment/Trends)"]
        AI["AI/LLM Evaluators"]
    end

    EP -- "OHLCV Data" --> TA
    SFP -- "Social/External Feeds" --> Social
    SFP -- "LLM Services" --> AI
    
    TA -- "Signals" --> Matrix
    Social -- "Signals" --> Matrix
    AI -- "Signals" --> Matrix

    EvP -- "Manages [octobot/producers/evaluator_producer.py:42]" --> Matrix
    EvP -- "Initializes Channels [octobot/producers/evaluator_producer.py:43]" --> Chan
```
**Sources:** [octobot/producers/evaluator_producer.py:40-49](), [octobot/producers/service_feed_producer.py:41-50](), [octobot/octobot_channel_consumer.py:63-69]()

---

### Evaluator Architecture & Social Evaluators
The core of the system is the `Matrix`, which acts as a pub/sub hub for signals. Evaluators are categorized by their data sources. **Social Evaluators** leverage the `ServiceFeedProducer` to analyze external data like Google Trends or Reddit sentiment.

*   **Evaluator Channels**: Created by the `EvaluatorProducer` to broadcast signal updates [octobot/producers/evaluator_producer.py:43-45]().
*   **Matrix System**: Aggregates signals from multiple timeframes and symbols into a unified state, allowing strategies to query the overall market sentiment.
*   **Testing**: Evaluators are tested using frameworks like `AbstractStrategyTest` [tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py:37-40]() which handle tentacle activation and configuration for backtesting scenarios via `_update_tentacles_config` [tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py:78-98]().

For details on base classes and social logic, see [Evaluator Architecture & Social Evaluators](#5.1).

---

### Technical Analysis (TA) Evaluators
TA Evaluators process OHLCV (Open, High, Low, Close, Volume) data. They are initialized when an exchange is registered [octobot/octobot_channel_consumer.py:96-97]().

| Component | Role |
| :--- | :--- |
| **OHLCV Consumer** | Receives real-time candle updates from the `OHLCV_CHANNEL` [octobot/logger.py:120-123](). |
| **Indicators** | Implements logic for RSI, MACD, Bollinger Bands, etc. |
| **Data Bank** | `DataBank` [tests/test_utils/data_bank.py:40-42]() provides standardized market scenarios (e.g., `sudden_dump_mode` [tests/test_utils/data_bank.py:117-119]()) for testing. |
| **Testing Framework** | `AbstractTATest` [tests/functional_tests/evaluators_tests/abstract_TA_test.py:27-31]() provides a black-box testing suite for stress tests and pump/dump reactions. |

For details on technical indicators, see [Technical Analysis Evaluators](#5.2).

---

### AI & LLM-Based Evaluators
OctoBot supports advanced AI analysis, bridging traditional technical analysis with Large Language Models. These evaluators often require specialized service feeds managed by the `ServiceFeedProducer` [octobot/producers/service_feed_producer.py:43-46]().

*   **AI Trading Mode**: A specialized trading mode that consumes signals generated by AI agents.
*   **Deep Agent Teams**: Complex strategies involving multiple agents (e.g., Research, Risk, Signal) to provide comprehensive market analysis.
*   **Error Tracking**: AI and community services utilize `SentryAiohttpTransport` [octobot/community/errors_upload/sentry_aiohttp_transport.py:28-31]() and its `AiohttpWorker` [octobot/community/errors_upload/sentry_aiohttp_transport.py:172-175]() for non-blocking error reporting during async operations.

For details on AI agents and LangChain integration, see [AI & LLM-Based Evaluators](#5.4).

---

### DSL Trading Mode & Scripting
For users requiring complex logic beyond standard evaluators, OctoBot provides a **Domain Specific Language (DSL)**. This allows for the composition of evaluators into logic flows. The DSL interpreter processes expressions, which can include operators for exchange data, automation, and standard Python functions.

*   **OctoBot Flow**: The execution engine that handles DAG-based automation and trading logic.
*   **Signal Translation**: Translates external signals (like TradingView) into internal actions.
*   **Backtesting Integration**: DSL strategies can be validated using `create_independent_backtesting` [tests/test_utils/memory_check_util.py:72-74]() which supports isolated runs with specific data files [tests/test_utils/memory_check_util.py:71]().

For details on scripting and automation flows, see [DSL Trading Mode & Scripting](#5.3).

---

### Signal Routing Entity Map
This diagram shows how code entities translate market data into signals stored in the Matrix.

```mermaid
sequenceDiagram
    participant E as ExchangeManager
    participant P as EvaluatorProducer
    participant T as Evaluator (Tentacle)
    participant M as EvaluatorMatrix (evaluator_api)
    
    E->>P: Register Exchange [octobot/octobot_channel_consumer.py:94]
    P->>T: Create Evaluators [octobot/producers/evaluator_producer.py:51]
    Note over T: Subscribes to OHLCV_CHANNEL [octobot/logger.py:120]
    T->>M: Publish Signal (matrix_id) [octobot/producers/evaluator_producer.py:42]
    Note over M: Aggregates EvaluatorStates
```
**Sources:** [octobot/producers/evaluator_producer.py:42-62](), [octobot/octobot_channel_consumer.py:91-97](), [octobot/logger.py:120-123]()

---

# Page: Evaluator Architecture & Social Evaluators

# Evaluator Architecture & Social Evaluators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev_requirements.txt](dev_requirements.txt)
- [octobot/backtesting/abstract_backtesting_test.py](octobot/backtesting/abstract_backtesting_test.py)
- [octobot/community/errors_upload/sentry_aiohttp_transport.py](octobot/community/errors_upload/sentry_aiohttp_transport.py)
- [octobot/strategy_optimizer/optimizer_data_files/ExchangeHistoryDataCollector_1711122002.311132.data](octobot/strategy_optimizer/optimizer_data_files/ExchangeHistoryDataCollector_1711122002.311132.data)
- [setup.cfg](setup.cfg)
- [tests/functional_tests/evaluators_tests/__init__.py](tests/functional_tests/evaluators_tests/__init__.py)
- [tests/functional_tests/evaluators_tests/abstract_TA_test.py](tests/functional_tests/evaluators_tests/abstract_TA_test.py)
- [tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py](tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py)
- [tests/static/AbstractExchangeHistoryCollector_1586017993.616272.data](tests/static/AbstractExchangeHistoryCollector_1586017993.616272.data)
- [tests/static/config.json](tests/static/config.json)
- [tests/static/default_tentacles_config.json](tests/static/default_tentacles_config.json)
- [tests/test_utils/config.py](tests/test_utils/config.py)
- [tests/test_utils/data_bank.py](tests/test_utils/data_bank.py)
- [tests/test_utils/memory_check_util.py](tests/test_utils/memory_check_util.py)
- [tests/unit_tests/community/errors_upload/test_sentry_aiohttp_transport.py](tests/unit_tests/community/errors_upload/test_sentry_aiohttp_transport.py)

</details>



The evaluator system in OctoBot is responsible for processing market and social data to generate trading signals. These signals are aggregated into a centralized "Matrix" which trading modes consume to make execution decisions. The architecture relies on a decoupled producer-consumer model using asynchronous channels.

## Evaluator System Architecture

The core of the evaluation logic is managed by the `EvaluatorProducer`. It initializes the evaluator environment, creates the signal matrix, and manages the lifecycle of evaluator channels.

### Key Components

| Component | Class / Entity | Responsibility |
| :--- | :--- | :--- |
| **Evaluator Producer** | `EvaluatorProducer` | Orchestrates evaluator creation and matrix initialization. [octobot/producers/evaluator_producer.py:28-30]() |
| **Matrix** | `Matrix` | A centralized storage and dispatching system for signals generated by evaluators. [octobot/producers/evaluator_producer.py:42]() |
| **Evaluator Channels** | `EvaluatorChannel` | Specialized async channels for passing data between evaluators and the matrix. [octobot/producers/evaluator_producer.py:43-45]() |
| **Social Evaluators** | `SocialEvaluator` | Evaluators that consume non-market data (Reddit, Google Trends, etc.) via service feeds. |
| **Data Bank** | `DataBank` | Utility used in testing to simulate market conditions (pumps, dumps, flat trends) for evaluator validation. [tests/test_utils/data_bank.py:40-41]() |

### Evaluator Initialization Sequence

The `EvaluatorProducer` starts by initializing the matrix and creating channels. It then sends a `CREATION` subject with the `EVALUATOR` action over the OctoBot channel to trigger the actual instantiation of individual evaluator tentacles.

**Evaluator Initialization Sequence**
```mermaid
sequenceDiagram
    participant EP as "[octobot.producers.evaluator_producer.EvaluatorProducer]"
    participant API as "[octobot_evaluators.api]"
    participant OC as "[octobot.channels.OctoBotChannel]"
    participant M as "[octobot_evaluators.matrix.Matrix]"

    EP->>API: "initialize_evaluators(config)"
    EP->>API: "create_matrix()"
    API-->>EP: "matrix_id"
    EP->>API: "create_evaluator_channels(matrix_id)"
    EP->>OC: "send(subject=CREATION, action=EVALUATOR)"
    Note over OC: "Triggers Evaluator Tentacles instantiation"
```
Sources: [octobot/producers/evaluator_producer.py:40-62]()

## The Matrix System

The Matrix is the central hub for all evaluation results. Every evaluator (Technical or Social) publishes its state and "final note" (signal strength) to the matrix.

1.  **Signal Publication**: Evaluators calculate their logic and publish signals. The `EvaluatorProducer` facilitates this by ensuring `has_real_time_evaluators_configured` is correctly set based on the `tentacles_setup_config`. [octobot/producers/evaluator_producer.py:46-48]()
2.  **Signal Consumption**: Trading modes and other producers register as consumers. For example, the `ExchangeProducer` passes the `matrix_id` to new exchanges so they can correctly route data to the evaluators. [octobot/producers/exchange_producer.py:94-95]()

**Matrix Signal Dispatching Logic**
```mermaid
graph TD
    subgraph "Evaluator Space"
        TA["[octobot_evaluators.evaluators.TAEvaluator]"]
        SE["[octobot_evaluators.evaluators.SocialEvaluator]"]
    end

    subgraph "Matrix Infrastructure"
        MC["[octobot_evaluators.evaluators.channel.EvaluatorChannel]"]
    end

    subgraph "Trading Engine"
        EP["[octobot.producers.exchange_producer.ExchangeProducer]"]
    end

    TA -- "send(final_note, state)" --> MC
    SE -- "send(final_note, state)" --> MC
    MC -- "filtered dispatch" --> EP
```
Sources: [octobot/producers/evaluator_producer.py:42-45](), [octobot/producers/exchange_producer.py:87-103]()

## Social Evaluators & Service Feeds

Social evaluators differ from Technical Analysis (TA) evaluators because they consume data from external services rather than OHLCV data from exchanges. These are supported by `ServiceFeedProducer`.

### Service Feeds
Service feeds provide the raw data for social evaluation. These include:
*   **Google Trends**: Tracking search volume for specific cryptocurrencies. [tests/static/default_tentacles_config.json:15]()
*   **Reddit**: Scraping subreddits for sentiment and activity. [tests/static/default_tentacles_config.json:26]()
*   **Telegram/Twitter**: Processing social signals and news feeds. [tests/static/default_tentacles_config.json:31-34]()

The `ServiceFeedProducer` manages these feeds:
*   It identifies activated social tentacles via `tentacles_setup_config`. [octobot/producers/service_feed_producer.py:47-49]()
*   It creates feed instances and registers them to the bot. [octobot/producers/service_feed_producer.py:76-77]()
*   Feeds are started asynchronously, allowing them to fetch data without blocking the main trading loop. [octobot/producers/service_feed_producer.py:51-61]()

**Social Data Flow**
```mermaid
graph LR
    subgraph "External Services"
        GT["Google Trends API"]
        RD["Reddit API"]
    end

    subgraph "Service Layer"
        SFP["[octobot.producers.service_feed_producer.ServiceFeedProducer]"]
        SF["[octobot_services.ServiceFeed]"]
    end

    subgraph "Evaluator Layer"
        SE["[octobot_evaluators.evaluators.SocialEvaluator]"]
    end

    GT --> SF
    RD --> SF
    SFP -- "start_feeds" --> SF
    SF -- "Data Update" --> SE
    SE -- "Publish Signal" --> Matrix["[octobot_evaluators.matrix.Matrix]"]
```
Sources: [octobot/producers/service_feed_producer.py:29-50](), [octobot/producers/service_feed_producer.py:79-83](), [tests/static/default_tentacles_config.json:36-54]()

## Evaluator Testing Framework

Evaluators are validated using a rigorous testing framework that includes stress tests and market scenario simulations.

### Data Bank and Scenario Replay
The `DataBank` class provides a controlled environment for replaying historical data. It supports specific market "modes" to test evaluator reactions:
*   **Sudden Dump**: Tests if evaluators correctly identify sharp price drops. [tests/test_utils/data_bank.py:117-119]()
*   **Sudden Pump**: Tests reaction to rapid price increases. [tests/test_utils/data_bank.py:122-125]()
*   **Over-Sold/Over-Bought**: Validates mean-reversion signals. [tests/test_utils/data_bank.py:102-113]()

### Abstract Strategy and TA Tests
*   `AbstractStrategyTest`: Provides a base for functional testing of strategies by running independent backtests and asserting profitability. [tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py:37-40]()
*   `AbstractTATest`: Defines a standard for technical analysis testing, ensuring evaluators meet a `required_not_neutral_evaluation_ratio` during stress tests. [tests/functional_tests/evaluators_tests/abstract_TA_test.py:27-33](), [tests/functional_tests/evaluators_tests/abstract_TA_test.py:85-89]()

## Error Handling & Sentry Integration
In the context of asynchronous evaluation, OctoBot uses a custom Sentry transport, `SentryAiohttpTransport`, to report errors without blocking the event loop. This is crucial for evaluators that might encounter network issues when fetching social data.
*   **AiohttpWorker**: Manages a non-blocking queue for error reports. [octobot/community/errors_upload/sentry_aiohttp_transport.py:172-180]()
*   **Rate Limiting**: Implements `status_429` handling to respect Sentry quotas. [octobot/community/errors_upload/sentry_aiohttp_transport.py:68-73]()

Sources: [octobot/producers/evaluator_producer.py:32-49](), [octobot/community/errors_upload/sentry_aiohttp_transport.py:28-38](), [tests/test_utils/data_bank.py:40-145](), [tests/functional_tests/evaluators_tests/abstract_TA_test.py:1-126](), [tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py:1-98]()

---

# Page: Technical Analysis Evaluators

# Technical Analysis Evaluators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev_requirements.txt](dev_requirements.txt)
- [octobot/backtesting/abstract_backtesting_test.py](octobot/backtesting/abstract_backtesting_test.py)
- [octobot/community/errors_upload/sentry_aiohttp_transport.py](octobot/community/errors_upload/sentry_aiohttp_transport.py)
- [octobot/strategy_optimizer/optimizer_data_files/ExchangeHistoryDataCollector_1711122002.311132.data](octobot/strategy_optimizer/optimizer_data_files/ExchangeHistoryDataCollector_1711122002.311132.data)
- [setup.cfg](setup.cfg)
- [tests/functional_tests/evaluators_tests/__init__.py](tests/functional_tests/evaluators_tests/__init__.py)
- [tests/functional_tests/evaluators_tests/abstract_TA_test.py](tests/functional_tests/evaluators_tests/abstract_TA_test.py)
- [tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py](tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py)
- [tests/static/AbstractExchangeHistoryCollector_1586017993.616272.data](tests/static/AbstractExchangeHistoryCollector_1586017993.616272.data)
- [tests/static/config.json](tests/static/config.json)
- [tests/static/default_tentacles_config.json](tests/static/default_tentacles_config.json)
- [tests/test_utils/config.py](tests/test_utils/config.py)
- [tests/test_utils/data_bank.py](tests/test_utils/data_bank.py)
- [tests/test_utils/memory_check_util.py](tests/test_utils/memory_check_util.py)
- [tests/unit_tests/community/errors_upload/test_sentry_aiohttp_transport.py](tests/unit_tests/community/errors_upload/test_sentry_aiohttp_transport.py)

</details>



Technical Analysis (TA) Evaluators are the core analytical components in OctoBot that process historical price and volume data (OHLCV) to generate trading signals. These evaluators implement various mathematical indicators (RSI, MACD, Bollinger Bands, etc.) and candle pattern recognition to provide an evaluation note (`eval_note`) that influences the bot's trading decisions.

## Evaluator Implementation & Data Flow

TA Evaluators inherit from a specialized class hierarchy designed to consume market data and produce signals. They typically operate on specific time frames and symbols, utilizing the `ExchangeSymbolData` and `CandlesManager` to access the necessary data points.

### TA Data Consumption Model

The following diagram illustrates how a TA Evaluator interacts with the data management layers to retrieve OHLCV data for analysis, specifically highlighting the relationship between the `ExchangeManager` and the `ExchangeSymbolData` container.

**TA Evaluator Data Retrieval Flow**

```mermaid
graph TD
    subgraph "octobot_trading Space"
        A["ExchangeManager"] -- "manages" --> B["ExchangeSymbolData"]
        B -- "holds" --> C["CandlesManager"]
    end

    subgraph "Evaluator Space"
        D["AbstractTAEvaluator"] -- "calls get_exchange_symbol_data()" --> B
        D -- "requests candles via" --> C
        E["Specific TA Evaluator (e.g. RSI)"] -- "inherits" --> D
        E -- "executes" --> F["eval_impl()"]
    end

    C -- "returns OHLCV list" --> E
    F -- "sets" --> G["eval_note"]
```
Sources: [tests/test_utils/data_bank.py:54-56](), [tests/functional_tests/evaluators_tests/abstract_TA_test.py:39-42]()

### Key Classes and Functions

| Entity | Role |
| :--- | :--- |
| `TAEvaluator` | Base class for all TA indicators. |
| `eval_impl()` | The primary execution method where the indicator logic resides. |
| `CandlesManager` | Manages storage and retrieval of OHLCV candles via `create_new_candles_manager`. |
| `eval_note` | A numerical value representing the evaluator's signal (e.g., Bullish, Bearish, Neutral). |
| `DataBank` | Utility for replaying OHLCV data from `ExchangeDataImporter` during tests. |
| `ExchangeSymbolData` | Container for exchange-specific symbol data including candles and tickers. |

Sources: [tests/test_utils/data_bank.py:22-22](), [tests/functional_tests/evaluators_tests/abstract_TA_test.py:109-111](), [tests/test_utils/data_bank.py:55-56]()

## Strategy Integration via Backtesting

Evaluators are often validated within the context of a strategy. The `AbstractStrategyTest` provides a framework to run full backtesting cycles using specific strategy evaluators and trading modes.

### Strategy Testing Flow

When testing a strategy, the framework ensures that only the required evaluators are activated. This is managed by `_update_tentacles_config`, which identifies the default evaluators for a strategy and enables them while disabling others to ensure test isolation.

**Strategy Evaluator Activation Flow**

```mermaid
graph LR
    A["AbstractStrategyTest"] -- "calls" --> B["_update_tentacles_config"]
    B -- "queries" --> C["strategy_evaluator_class.get_default_evaluators"]
    C -- "returns list" --> D["TA Evaluators (RSI, etc.)"]
    B -- "updates" --> E["tentacles_setup_config"]
    E -- "loaded into" --> F["IndependentBacktesting"]
```
Sources: [tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py:78-98](), [tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py:65-73]()

## Technical Analysis Test Framework

OctoBot employs a robust black-box testing framework for TA evaluators. This ensures that indicators react correctly to specific market conditions like pumps, dumps, or flat trends.

### The Data Bank

The `DataBank` class is a utility used in functional tests to simulate market moves. It loads historical data from static files using `ExchangeDataImporter` and provides methods to simulate specific market "modes."

| Mode | Description |
| :--- | :--- |
| `sudden_dump_mode` | Simulates a sharp price drop (TimeFrames.ONE_HOUR) to test bearish signal generation. |
| `sudden_pump_mode` | Simulates a sharp price rise (TimeFrames.HEIGHT_HOURS) to test bullish signal generation. |
| `rise_after_over_sold_mode` | Tests the evaluator's ability to detect a reversal (TimeFrames.FOUR_HOURS) after a period of selling. |
| `dip_after_over_bought_mode` | Tests reaction to a dip (TimeFrames.ONE_DAY) following an overbought state. |
| `overall_flat_trend_mode` | Ensures the evaluator remains neutral during sideways price action using TimeFrames.FIFTEEN_MINUTES data. |

Sources: [tests/test_utils/data_bank.py:40-46](), [tests/test_utils/data_bank.py:102-144]()

### Abstract TA Test Logic

The `AbstractTATest` class defines the interface for testing any TA evaluator. It uses `mock.patch` to replace live exchange data with controlled data from the `DataBank`.

**TA Evaluator Testing Architecture**

```mermaid
classDiagram
    class DataBank {
        +origin_ohlcv_by_symbol: dict
        +standard_mode(initial_candles)
        +sudden_dump_mode()
        +sudden_pump_mode()
        +get_last_candle_for_default_symbol(time_frame)
    }
    class AbstractTATest {
        +evaluator: TAEvaluator
        +data_bank: DataBank
        +run_stress_test_without_exceptions()
        +run_test_reactions_to_dump()
        +_mocked_get_exchange_symbol_data()
    }
    class SpecificEvaluatorTest {
        +test_stress_test()
        +test_reactions_to_dump()
    }

    AbstractTATest <|-- SpecificEvaluatorTest
    AbstractTATest o-- DataBank
```
Sources: [tests/functional_tests/evaluators_tests/abstract_TA_test.py:27-45](), [tests/test_utils/data_bank.py:40-56]()

### Stress Testing and Validation

The `run_stress_test_without_exceptions` method performs the following:
1.  **Initialization:** Loads the evaluator with test tentacles config and initializes the `DataBank` [tests/functional_tests/evaluators_tests/abstract_TA_test.py:39-42]().
2.  **Mocking:** Patches `get_exchange_symbol_data` to return simulated data and `evaluation_completed` to an `AsyncMock` [tests/functional_tests/evaluators_tests/abstract_TA_test.py:93-94]().
3.  **Iteration:** Feeds candles one by one into the evaluator using `_increment_bank_data_and_call_evaluator` [tests/functional_tests/evaluators_tests/abstract_TA_test.py:108-112]().
4.  **Assertion:** Validates that `eval_note` is not `NaN` and that the "not neutral" evaluation ratio meets the requirement (default 75%) [tests/functional_tests/evaluators_tests/abstract_TA_test.py:114-121]().
5.  **Performance:** Ensures the total processing time stays within a defined limit (default 15 seconds) [tests/functional_tests/evaluators_tests/abstract_TA_test.py:122-123]().

Sources: [tests/functional_tests/evaluators_tests/abstract_TA_test.py:85-125]()

## Memory Management in TA Tests

Given the high volume of OHLCV data processed during backtesting and TA evaluation, OctoBot includes utilities to ensure no memory leaks occur. The `run_independent_backtestings_with_memory_check` function uses a `memory_check` flag when stopping backtesting to verify that objects are correctly garbage collected.

Sources: [tests/test_utils/memory_check_util.py:29-61]()

---

# Page: DSL Trading Mode & Scripting

# DSL Trading Mode & Scripting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/commons/octobot_commons/asyncio_tools.py](packages/commons/octobot_commons/asyncio_tools.py)
- [packages/commons/octobot_commons/dsl_interpreter/__init__.py](packages/commons/octobot_commons/dsl_interpreter/__init__.py)
- [packages/commons/octobot_commons/dsl_interpreter/dsl_call_result.py](packages/commons/octobot_commons/dsl_interpreter/dsl_call_result.py)
- [packages/commons/octobot_commons/dsl_interpreter/interpreter.py](packages/commons/octobot_commons/dsl_interpreter/interpreter.py)
- [packages/commons/octobot_commons/dsl_interpreter/operator.py](packages/commons/octobot_commons/dsl_interpreter/operator.py)
- [packages/commons/octobot_commons/dsl_interpreter/operators/__init__.py](packages/commons/octobot_commons/dsl_interpreter/operators/__init__.py)
- [packages/commons/octobot_commons/dsl_interpreter/operators/nested_interpretation_mixin.py](packages/commons/octobot_commons/dsl_interpreter/operators/nested_interpretation_mixin.py)
- [packages/commons/octobot_commons/dsl_interpreter/operators/re_callable_operator_mixin.py](packages/commons/octobot_commons/dsl_interpreter/operators/re_callable_operator_mixin.py)
- [packages/commons/octobot_commons/dsl_interpreter/parameters_util.py](packages/commons/octobot_commons/dsl_interpreter/parameters_util.py)
- [packages/commons/octobot_commons/errors.py](packages/commons/octobot_commons/errors.py)
- [packages/commons/tests/dsl_interpreter/operators/test_re_callable_operator_mixin.py](packages/commons/tests/dsl_interpreter/operators/test_re_callable_operator_mixin.py)
- [packages/commons/tests/dsl_interpreter/test_custom_operators.py](packages/commons/tests/dsl_interpreter/test_custom_operators.py)
- [packages/commons/tests/dsl_interpreter/test_nested_interpretation.py](packages/commons/tests/dsl_interpreter/test_nested_interpretation.py)
- [packages/commons/tests/dsl_interpreter/test_parameters_util.py](packages/commons/tests/dsl_interpreter/test_parameters_util.py)
- [packages/flow/octobot_flow/entities/actions/action_details.py](packages/flow/octobot_flow/entities/actions/action_details.py)
- [packages/flow/octobot_flow/entities/actions/actions_dag.py](packages/flow/octobot_flow/entities/actions/actions_dag.py)
- [packages/flow/octobot_flow/entities/automations/post_iteration_actions_details.py](packages/flow/octobot_flow/entities/automations/post_iteration_actions_details.py)
- [packages/flow/octobot_flow/logic/configuration/automation_configuration_updater.py](packages/flow/octobot_flow/logic/configuration/automation_configuration_updater.py)
- [packages/flow/octobot_flow/logic/dsl/__init__.py](packages/flow/octobot_flow/logic/dsl/__init__.py)
- [packages/flow/octobot_flow/logic/dsl/dsl_action_execution_context.py](packages/flow/octobot_flow/logic/dsl/dsl_action_execution_context.py)
- [packages/flow/octobot_flow/logic/dsl/dsl_actions_util.py](packages/flow/octobot_flow/logic/dsl/dsl_actions_util.py)
- [packages/flow/octobot_flow/logic/dsl/dsl_executor.py](packages/flow/octobot_flow/logic/dsl/dsl_executor.py)
- [packages/flow/octobot_flow/logic/exchange/__init__.py](packages/flow/octobot_flow/logic/exchange/__init__.py)
- [packages/flow/octobot_flow/parsers/actions_dag_parser.py](packages/flow/octobot_flow/parsers/actions_dag_parser.py)
- [packages/flow/octobot_flow/repositories/exchange/exchange_context_mixin.py](packages/flow/octobot_flow/repositories/exchange/exchange_context_mixin.py)
- [packages/flow/tests/entities/automations/test_octobot_process_state.py](packages/flow/tests/entities/automations/test_octobot_process_state.py)
- [packages/flow/tests/entities/test_execution_details.py](packages/flow/tests/entities/test_execution_details.py)
- [packages/flow/tests/functionnal_tests/actions_reset/test_exchange_actions_reset.py](packages/flow/tests/functionnal_tests/actions_reset/test_exchange_actions_reset.py)
- [packages/flow/tests/functionnal_tests/actions_reset/test_exchange_actions_split_by_wait.py](packages/flow/tests/functionnal_tests/actions_reset/test_exchange_actions_split_by_wait.py)
- [packages/flow/tests/functionnal_tests/automation_management/test_stop_automation.py](packages/flow/tests/functionnal_tests/automation_management/test_stop_automation.py)
- [packages/flow/tests/functionnal_tests/blockchains_actions/test_no_exchange_action.py](packages/flow/tests/functionnal_tests/blockchains_actions/test_no_exchange_action.py)
- [packages/flow/tests/functionnal_tests/blockchains_actions/test_simulator_blockchain_actions.py](packages/flow/tests/functionnal_tests/blockchains_actions/test_simulator_blockchain_actions.py)
- [packages/flow/tests/functionnal_tests/exchanges_actions/test_authenticated_exchange_actions.py](packages/flow/tests/functionnal_tests/exchanges_actions/test_authenticated_exchange_actions.py)
- [packages/flow/tests/functionnal_tests/exchanges_actions/test_simulated_exchange_actions.py](packages/flow/tests/functionnal_tests/exchanges_actions/test_simulated_exchange_actions.py)
- [packages/flow/tests/functionnal_tests/octobot_process_actions/octobot_process_functional_shared.py](packages/flow/tests/functionnal_tests/octobot_process_actions/octobot_process_functional_shared.py)
- [packages/flow/tests/functionnal_tests/octobot_process_actions/test_octobot_process_edit_config.py](packages/flow/tests/functionnal_tests/octobot_process_actions/test_octobot_process_edit_config.py)
- [packages/flow/tests/functionnal_tests/octobot_process_actions/test_octobot_process_start.py](packages/flow/tests/functionnal_tests/octobot_process_actions/test_octobot_process_start.py)
- [packages/flow/tests/functionnal_tests/state_initialization/test_start_with_empty_state.py](packages/flow/tests/functionnal_tests/state_initialization/test_start_with_empty_state.py)
- [packages/flow/tests/logic/dsl/test_dsl_action_execution_context.py](packages/flow/tests/logic/dsl/test_dsl_action_execution_context.py)
- [packages/flow/tests/logic/dsl/test_dsl_actions_util.py](packages/flow/tests/logic/dsl/test_dsl_actions_util.py)
- [packages/flow/tests/parsers/test_actions_dag_parser.py](packages/flow/tests/parsers/test_actions_dag_parser.py)
- [packages/node/octobot_node/scheduler/user_actions/user_actions_executor/automation/create_automation.py](packages/node/octobot_node/scheduler/user_actions/user_actions_executor/automation/create_automation.py)
- [packages/node/octobot_node/scheduler/user_actions/user_actions_executor/util/action_details_factory.py](packages/node/octobot_node/scheduler/user_actions/user_actions_executor/util/action_details_factory.py)
- [packages/node/tests/protocol/test_automations.py](packages/node/tests/protocol/test_automations.py)
- [packages/node/tests/protocol/util/test_privacy_filter.py](packages/node/tests/protocol/util/test_privacy_filter.py)
- [packages/node/tests/scheduler/user_actions/user_actions_executor/automation/test_create_automation.py](packages/node/tests/scheduler/user_actions/user_actions_executor/automation/test_create_automation.py)
- [packages/node/tests/scheduler/user_actions/user_actions_executor/automation/test_stop_automation.py](packages/node/tests/scheduler/user_actions/user_actions_executor/automation/test_stop_automation.py)
- [packages/node/tests/scheduler/user_actions/user_actions_executor/util/test_action_details_factory.py](packages/node/tests/scheduler/user_actions/user_actions_executor/util/test_action_details_factory.py)
- [packages/tentacles/Automation/conditions/scripted_condition/scripted_condition.py](packages/tentacles/Automation/conditions/scripted_condition/scripted_condition.py)
- [packages/tentacles/Meta/DSL_operators/automation_operators/__init__.py](packages/tentacles/Meta/DSL_operators/automation_operators/__init__.py)
- [packages/tentacles/Meta/DSL_operators/automation_operators/automation_management.py](packages/tentacles/Meta/DSL_operators/automation_operators/automation_management.py)
- [packages/tentacles/Meta/DSL_operators/exchange_operators/__init__.py](packages/tentacles/Meta/DSL_operators/exchange_operators/__init__.py)
- [packages/tentacles/Meta/DSL_operators/exchange_operators/exchange_personal_data_operators/__init__.py](packages/tentacles/Meta/DSL_operators/exchange_operators/exchange_personal_data_operators/__init__.py)
- [packages/tentacles/Meta/DSL_operators/exchange_operators/exchange_public_data_operators/__init__.py](packages/tentacles/Meta/DSL_operators/exchange_operators/exchange_public_data_operators/__init__.py)
- [packages/tentacles/Meta/DSL_operators/exchange_operators/exchange_public_data_operators/price_operators.py](packages/tentacles/Meta/DSL_operators/exchange_operators/exchange_public_data_operators/price_operators.py)
- [packages/tentacles/Meta/DSL_operators/octobot_process_operators/octobot_process_ops.py](packages/tentacles/Meta/DSL_operators/octobot_process_operators/octobot_process_ops.py)
- [packages/tentacles/Meta/DSL_operators/octobot_process_operators/tests/test_octobot_process_ops.py](packages/tentacles/Meta/DSL_operators/octobot_process_operators/tests/test_octobot_process_ops.py)
- [packages/tentacles/Meta/DSL_operators/python_std_operators/__init__.py](packages/tentacles/Meta/DSL_operators/python_std_operators/__init__.py)
- [packages/tentacles/Meta/DSL_operators/python_std_operators/base_call_operators.py](packages/tentacles/Meta/DSL_operators/python_std_operators/base_call_operators.py)
- [packages/tentacles/Meta/DSL_operators/python_std_operators/base_resetting_operators.py](packages/tentacles/Meta/DSL_operators/python_std_operators/base_resetting_operators.py)
- [packages/tentacles/Meta/DSL_operators/python_std_operators/tests/test_base_operators.py](packages/tentacles/Meta/DSL_operators/python_std_operators/tests/test_base_operators.py)
- [packages/tentacles/Meta/DSL_operators/python_std_operators/tests/test_base_resetting_operators.py](packages/tentacles/Meta/DSL_operators/python_std_operators/tests/test_base_resetting_operators.py)
- [packages/tentacles/Meta/Keywords/scripting_library/tests/backtesting/test_collect_data_and_run_backtesting.py](packages/tentacles/Meta/Keywords/scripting_library/tests/backtesting/test_collect_data_and_run_backtesting.py)
- [packages/tentacles/Trading/Mode/dsl_trading_mode/dsl_trading.py](packages/tentacles/Trading/Mode/dsl_trading_mode/dsl_trading.py)
- [packages/tentacles/Trading/Mode/dsl_trading_mode/tests/test_dsl_trading_mode.py](packages/tentacles/Trading/Mode/dsl_trading_mode/tests/test_dsl_trading_mode.py)
- [packages/tentacles/Trading/Mode/simple_market_making_trading_mode/advanced_reference_price.py](packages/tentacles/Trading/Mode/simple_market_making_trading_mode/advanced_reference_price.py)
- [packages/tentacles/Trading/Mode/simple_market_making_trading_mode/tests/test_advanced_reference_price.py](packages/tentacles/Trading/Mode/simple_market_making_trading_mode/tests/test_advanced_reference_price.py)
- [packages/tentacles/Trading/Mode/trading_view_signals_trading_mode/tradingview_signal_to_dsl_translator.py](packages/tentacles/Trading/Mode/trading_view_signals_trading_mode/tradingview_signal_to_dsl_translator.py)
- [packages/trading/octobot_trading/blockchain_wallets/blockchain_wallet_factory.py](packages/trading/octobot_trading/blockchain_wallets/blockchain_wallet_factory.py)
- [packages/trading/octobot_trading/exchange_data/exchange_symbol_data.py](packages/trading/octobot_trading/exchange_data/exchange_symbol_data.py)
- [packages/trading/octobot_trading/exchange_data/prices/prices_manager.py](packages/trading/octobot_trading/exchange_data/prices/prices_manager.py)
- [packages/trading/octobot_trading/exchange_data/ticker/ticker_cache.py](packages/trading/octobot_trading/exchange_data/ticker/ticker_cache.py)
- [packages/trading/octobot_trading/personal_data/exchange_personal_data.py](packages/trading/octobot_trading/personal_data/exchange_personal_data.py)

</details>



The DSL (Domain Specific Language) system in OctoBot provides a flexible scripting environment for executing complex trading logic, automations, and signal processing. It leverages a custom interpreter to execute safe, domain-specific commands that bridge the gap between high-level trading requirements and the underlying Python execution engine.

## DSL Architecture & Interpreter

The core of the scripting system is the `Interpreter` class, which parses and executes expressions composed of "Operators" representing atomic actions or computations.

### Key Components

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `Interpreter` | Orchestrates the parsing and execution of DSL scripts using AST. | [packages/commons/octobot_commons/dsl_interpreter/interpreter.py:26-50]() |
| `Operator` | Base class for all DSL functions (e.g., `add`, `max`, `create_order`). | [packages/commons/octobot_commons/dsl_interpreter/operator.py:1-50]() |
| `ReCallableOperatorMixin` | Allows operators to pause execution and resume later (e.g., `wait`). | [packages/commons/octobot_commons/dsl_interpreter/operators/re_callable_operator_mixin.py:81-85]() |
| `DSLExecutor` | Integrates the DSL interpreter into the `octobot_flow` DAG executor. | [packages/flow/octobot_flow/logic/dsl/dsl_executor.py:28-44]() |
| `DSLTradingMode` | Trading mode that executes a user-defined DSL script upon market triggers. | [packages/tentacles/Trading/Mode/dsl_trading_mode/dsl_trading.py:57-66]() |

### Data Flow: Script Execution
The following diagram illustrates how a DSL string is transformed into an executed action within the OctoBot environment.

**DSL Execution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language / Input Space"
        Input["DSL Script String\n'wait(10) + create_order(...)'"]
    end

    subgraph "Interpreter Space (octobot_commons.dsl_interpreter)"
        Parser["Interpreter.prepare()"]
        OpRegistry["Interpreter.extend()"]
        Executor["Interpreter.interprete()"]
    end

    subgraph "Code Entity Space"
        DSLExec["DSLExecutor.execute_action()"]
        FlowActionsExecutor["ActionsExecutor.execute()"]
        TM["DSLTradingMode.interpret_dsl_script()"]
    end

    Input --> DSLExec
    DSLExec --> Parser
    Parser --> OpRegistry
    OpRegistry --> Executor
    Executor --> TM
    TM --> FlowActionsExecutor
```
Sources: [packages/flow/octobot_flow/logic/dsl/dsl_executor.py:124-154](), [packages/commons/octobot_commons/dsl_interpreter/interpreter.py:103-105](), [packages/tentacles/Trading/Mode/dsl_trading_mode/dsl_trading.py:134-135]()

## DSL Operators

Operators are categorized into several libraries, allowing the DSL to perform everything from basic math to complex blockchain interactions.

### 1. Python Standard Operators (`python_std`)
These provide basic programming constructs and mathematical functions:
- **Binary/Unary**: Includes `AddOperator`, `SubOperator`, `MultOperator`, `DivOperator`, `NotOperator`, `AndOperator`, `OrOperator`. [packages/tentacles/Meta/DSL_operators/python_std_operators/__init__.py:18-52]()
- **Math**: `MinOperator`, `MaxOperator`, `SqrtOperator`, `AbsOperator`, `RoundOperator`, `SinOperator`, `CosOperator`, `FloorOperator`, and `CeilOperator`. [packages/tentacles/Meta/DSL_operators/python_std_operators/base_call_operators.py:27-187]()
- **Logic & Control**: `IfExpOperator` (`x if condition else y`), `IfErrorOperator`, and `ValueIfOperator`. [packages/tentacles/Meta/DSL_operators/python_std_operators/base_call_operators.py:269-345]()

### 2. Exchange & Trading Operators
These operators interact with the `ExchangeManager` to perform market actions and retrieve data:
- **OHLCV & Price**: Created via `create_ohlcv_operators` and `create_price_operators`. These handle symbol/timeframe dependencies and can adapt to real-time kline updates. [packages/tentacles/Meta/DSL_operators/exchange_operators/exchange_public_data_operators/ohlcv_operators.py:67-128]()
- **Portfolio**: Created via `create_portfolio_operators` to access balances and assets. [packages/flow/octobot_flow/logic/dsl/dsl_executor.py:72]()
- **Orders**: Includes `create_create_order_operators`, `create_cancel_order_operators`, and `create_fetch_order_operators`. [packages/flow/octobot_flow/logic/dsl/dsl_executor.py:73-79]()
- **Blockchain**: `create_blockchain_wallet_operators` for on-chain interactions. [packages/flow/octobot_flow/logic/dsl/dsl_executor.py:80]()

### 3. Automation & Process Operators
The system includes specialized operators for managing child OctoBot processes and stateful pauses:
- `run_octobot_process(...)`: Spawns and monitors a child OctoBot process with a specific profile. It uses `OctobotProcessState` for recall and `ProcessBotState` for child-to-parent heartbeats. [packages/tentacles/Meta/DSL_operators/octobot_process_operators/octobot_process_ops.py:58-70]()
- `wait(seconds)`: Pauses script execution for a specified duration using the re-calling mechanism. [packages/tentacles/Meta/DSL_operators/python_std_operators/base_resetting_operators.py:32-47]()
- `loop_until(condition, interval)`: Repeatedly evaluates a condition until it returns true. [packages/tentacles/Meta/DSL_operators/python_std_operators/base_resetting_operators.py:95-104]()

Sources: [packages/flow/octobot_flow/logic/dsl/dsl_executor.py:53-95](), [packages/tentacles/Meta/DSL_operators/python_std_operators/__init__.py:98-145](), [packages/tentacles/Meta/DSL_operators/octobot_process_operators/octobot_process_ops.py:910-930]()

## octobot_flow & DAG Execution

OctoBot uses a Directed Acyclic Graph (DAG) to manage sequences of actions. The `DSLExecutor` class acts as the bridge between the DAG flow and the DSL interpreter.

### Action Translation
When a signal (like a TradingView Alert) arrives, it is translated into a DSL-compatible format. The `ActionsDAGParser` is responsible for parsing a list of actions, potentially containing DSL scripts, and resolving dependencies between them.

**ActionsDAGParser Parameters**
The `ActionsDAGParserParams` dataclass defines the parameters that can be used to configure actions within the DAG.

| Parameter | Description | File Reference |
| :--- | :--- | :--- |
| `ACTIONS` | List of action strings to be executed. | [packages/flow/octobot_flow/parsers/actions_dag_parser.py:56]() |
| `AUTOMATION_ID` | Unique identifier for the automation. | [packages/flow/octobot_flow/parsers/actions_dag_parser.py:57]() |
| `EXCHANGE_TO`, `EXCHANGE_FROM` | Target/source exchange for trading actions. | [packages/flow/octobot_flow/parsers/actions_dag_parser.py:58](), [packages/flow/octobot_flow/parsers/actions_dag_parser.py:72]() |
| `ORDER_SIDE`, `ORDER_SYMBOL`, `ORDER_AMOUNT` | Parameters for defining trading orders. | [packages/flow/octobot_flow/parsers/actions_dag_parser.py:62-64]() |
| `BLOCKCHAIN_INIT_FILENAME` | Wallet file for blockchain operations. | [packages/flow/octobot_flow/parsers/actions_dag_parser.py:75]() |
| `LOOP_INTERVAL`, `LOOP_TIMEOUT` | Parameters for controlling loop operators. | [packages/flow/octobot_flow/parsers/actions_dag_parser.py:104-105]() |

The `_resolve_param_dependencies` method handles the resolution of `param_dependency` strings, allowing actions to depend on the output of previous actions using the `::` separator. [packages/flow/octobot_flow/parsers/actions_dag_parser.py:43-47](), [packages/flow/octobot_flow/parsers/actions_dag_parser.py:117]()

### Execution Flow
1. **Parser**: The `ActionsDAG` entities represent the sequence of `DSLScriptActionDetails`. [packages/flow/octobot_flow/entities/actions/action_details.py:119-124]()
2. **Execution Context**: The `@dsl_action_execution` decorator manages the environment for running scripts within the flow, handling various trading-related errors such as `MissingFunds` or `AuthenticationError`. [packages/flow/octobot_flow/logic/dsl/dsl_action_execution_context.py:15-21](), [packages/flow/octobot_flow/logic/dsl/dsl_action_execution_context.py:79-154]()
3. **Operator Signals**: Execution can include `operator_signals` to pass external signal data directly into specific DSL operators. [packages/flow/octobot_flow/logic/dsl/dsl_executor.py:141-149]()

**TradingView Signal to DSL Flow**
```mermaid
graph LR
    subgraph "External"
        TV["TradingView Signal\n(JSON/Webhook)"]
    end

    subgraph "Translation (tentacles.Trading.Mode)"
        TVTranslator["TradingViewSignalToDSLTranslator.translate_signal_to_dsl()"]
        ActionParams["ActionsDAGParserParams"]
    end

    subgraph "Execution (octobot_flow)"
        ActionsExecutor["AutomationJob.run()"]
        DSLExec["DSLExecutor.execute_action()"]
        Interp["Interpreter.interprete()"]
    end

    TV --> TVTranslator
    TVTranslator --> ActionParams
    ActionParams --> ActionsExecutor
    ActionsExecutor --> DSLExec
    DSLExec --> Interp
```
Sources: [packages/flow/octobot_flow/logic/dsl/dsl_executor.py:28-44](), [packages/tentacles/Trading/Mode/trading_view_signals_trading_mode/tradingview_signal_to_dsl_translator.py:22-23](), [packages/flow/octobot_flow/parsers/actions_dag_parser.py:55-107]()

## State Persistence & Re-calling

A unique feature of OctoBot DSL is the ability to handle long-running operations across bot restarts or asynchronous delays using the re-calling mechanism.

### Re-calling Mechanism
Operators implementing `ReCallableOperatorMixin` return a `ReCallingOperatorResult`. This result includes:
- `waiting_time`: Time to wait before the next execution.
- `last_execution_time`: Timestamp of the last run.
- `last_execution_result`: A snapshot of the operator's state.

| Function | Description | File Reference |
| :--- | :--- | :--- |
| `create_re_callable_result` | Builds a re-callable result object with execution metadata. | [packages/commons/octobot_commons/dsl_interpreter/operators/re_callable_operator_mixin.py:117-138]() |
| `get_next_call_time` | Calculates the next execution timestamp based on waiting time. | [packages/commons/octobot_commons/dsl_interpreter/operators/re_callable_operator_mixin.py:47-60]() |
| `re_create_script` | Reconstructs the DSL command string from its current parameters. | [packages/commons/octobot_commons/dsl_interpreter/operators/re_callable_operator_mixin.py:163-172]() |

### OctoBot Process Lifecycle
The `run_octobot_process` operator demonstrates advanced re-calling by managing external processes. It checks for process liveness using `pid_is_running` and verifies state freshness via `_is_state_timestamp_fresh`. If a process dies or the configuration is updated, it triggers a respawn. [packages/tentacles/Meta/DSL_operators/octobot_process_operators/octobot_process_ops.py:107-161](), [packages/tentacles/Meta/DSL_operators/octobot_process_operators/octobot_process_ops.py:174-180]()

Sources: [packages/commons/octobot_commons/dsl_interpreter/operators/re_callable_operator_mixin.py:81-116](), [packages/tentacles/Meta/DSL_operators/octobot_process_operators/octobot_process_ops.py:62-70]()

---

# Page: AI & LLM-Based Evaluators

# AI & LLM-Based Evaluators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/tentacle-manager.md](.claude/agents/tentacle-manager.md)
- [packages/agents/octobot_agents/__init__.py](packages/agents/octobot_agents/__init__.py)
- [packages/agents/octobot_agents/agent/channels/deep_agent.py](packages/agents/octobot_agents/agent/channels/deep_agent.py)
- [packages/agents/octobot_agents/models.py](packages/agents/octobot_agents/models.py)
- [packages/agents/octobot_agents/team/channels/deep_agents_team.py](packages/agents/octobot_agents/team/channels/deep_agents_team.py)
- [packages/agents/octobot_agents/team/manager/channels/manager_agent.py](packages/agents/octobot_agents/team/manager/channels/manager_agent.py)
- [packages/tentacles/Agent/sub_agents/bull_bear_research_agent/bear_research_agent.py](packages/tentacles/Agent/sub_agents/bull_bear_research_agent/bear_research_agent.py)
- [packages/tentacles/Agent/sub_agents/bull_bear_research_agent/bull_research_agent.py](packages/tentacles/Agent/sub_agents/bull_bear_research_agent/bull_research_agent.py)
- [packages/tentacles/Agent/sub_agents/bull_bear_research_agent/models.py](packages/tentacles/Agent/sub_agents/bull_bear_research_agent/models.py)
- [packages/tentacles/Evaluator/TA/ai_evaluator/ai.py](packages/tentacles/Evaluator/TA/ai_evaluator/ai.py)
- [packages/tentacles/Evaluator/TA/ai_evaluator/config/GPTEvaluator.json](packages/tentacles/Evaluator/TA/ai_evaluator/config/GPTEvaluator.json)
- [packages/tentacles/Services/Services_bases/gpt_service/gpt.py](packages/tentacles/Services/Services_bases/gpt_service/gpt.py)
- [packages/tentacles/Services/Services_bases/gpt_service/provider_adapters.py](packages/tentacles/Services/Services_bases/gpt_service/provider_adapters.py)
- [packages/tentacles/Services/Services_bases/gpt_service/rpm_limiter.py](packages/tentacles/Services/Services_bases/gpt_service/rpm_limiter.py)
- [packages/tentacles/Services/Services_bases/gpt_service/tests/__init__.py](packages/tentacles/Services/Services_bases/gpt_service/tests/__init__.py)
- [packages/tentacles/Services/Services_bases/gpt_service/tests/test_provider_adapters.py](packages/tentacles/Services/Services_bases/gpt_service/tests/test_provider_adapters.py)
- [packages/tentacles/Services/Services_bases/gpt_service/tests/test_rpm_limiter.py](packages/tentacles/Services/Services_bases/gpt_service/tests/test_rpm_limiter.py)
- [packages/tentacles/Services/Services_bases/langchain_service/langchain.py](packages/tentacles/Services/Services_bases/langchain_service/langchain.py)
- [packages/tentacles/Trading/Mode/ai_trading_mode/deep_agent_team.py](packages/tentacles/Trading/Mode/ai_trading_mode/deep_agent_team.py)

</details>



OctoBot integrates Large Language Models (LLMs) and specialized AI agents to perform complex market analysis, sentiment tracking, and portfolio distribution. This system moves beyond traditional technical analysis by using natural language processing and agentic workflows to make trading decisions.

## AI Service Integration

The AI infrastructure is built upon a provider-agnostic service layer. OctoBot supports multiple LLM backends through two primary service implementations: `LLMService` (OpenAI-compatible) and `LangChainService`.

### GPT & LLM Service
The `LLMService` provides a direct integration with OpenAI and OpenAI-compatible APIs (like Ollama). It handles token limiting, reasoning effort configuration, and Model Context Protocol (MCP) tool injection.

*   **Key Class**: `LLMService` in [packages/tentacles/Services/Services_bases/gpt_service/gpt.py:73-151]().
*   **Configuration**: Uses `CONFIG_LLM_API_KEY`, `CONFIG_LLM_MODEL`, and `CONFIG_LLM_CUSTOM_BASE_URL` for custom endpoints [packages/tentacles/Services/Services_bases/gpt_service/gpt.py:83-91]().
*   **Reasoning**: Supports "o-series" models with specific reasoning effort levels (`low`, `medium`, `high`) [packages/tentacles/Services/Services_bases/gpt_service/gpt.py:67-70]().
*   **RPM Limiting**: Implements a sliding window rate limiter via `RPMLimiter` to prevent API key exhaustion [packages/tentacles/Services/Services_bases/gpt_service/rpm_limiter.py:28-56]().
*   **MCP Support**: Integrates with Model Context Protocol servers to provide agents with external capabilities [packages/tentacles/Services/Services_bases/gpt_service/gpt.py:111-122]().
*   **Provider Adapters**: Uses `AIProviderAdapter` to auto-configure credentials for specific providers like NVIDIA via `NvidiaAdapter` [packages/tentacles/Services/Services_bases/gpt_service/provider_adapters.py:25-80]().

### LangChain Service
The `LangChainService` extends OctoBot's reach to providers like Anthropic, Google (Gemini), and Amazon Bedrock using the LangChain unified interface.

*   **Key Class**: `LangChainService` in [packages/tentacles/Services/Services_bases/langchain_service/langchain.py:106-163]().
*   **Supported Providers**: OpenAI, Anthropic, Ollama, Google, Microsoft Azure, Amazon, and NVIDIA [packages/tentacles/Services/Services_bases/langchain_service/langchain.py:71-93]().
*   **Message Types**: Utilizes `SystemMessage`, `HumanMessage`, `AIMessage`, and `ToolMessage` for structured interaction [packages/tentacles/Services/Services_bases/langchain_service/langchain.py:45-48]().

### Natural Language to Code Mapping: Services
The following diagram illustrates how high-level AI provider configurations are mapped to internal service classes.

**AI Service Provider Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace(Config)"
        A["'openai' Provider"]
        B["'anthropic' Provider"]
        C["'ollama' Provider"]
        D["'google' Provider"]
        E["'nvidia' Provider"]
    end

    subgraph "CodeEntitySpace(octobot_services)"
        A --> F["LLMService(gpt.py)"]
        B --> G["LangChainService(langchain.py)"]
        C --> F
        C --> G
        D --> G
        E --> H["NvidiaAdapter(provider_adapters.py)"]
        H --> F
    end

    F -- "Uses" --> I["openai.AsyncOpenAI"]
    G -- "Uses" --> J["langchain_core.messages"]
```
Sources: [packages/tentacles/Services/Services_bases/gpt_service/gpt.py:73-151](), [packages/tentacles/Services/Services_bases/langchain_service/langchain.py:66-101](), [packages/tentacles/Services/Services_bases/gpt_service/provider_adapters.py:70-80]()

---

## Deep Agent Teams

OctoBot utilizes "Deep Agents" which are advanced agentic structures built on `langgraph`. These agents use a supervisor pattern to delegate tasks to specialized workers.

### Team Architecture
A Deep Agent Team consists of a manager (supervisor) and several worker agents. The team uses `SubAgentMiddleware` for delegation and `CompositeBackend` for long-term memory.

*   **Team Base**: `AbstractDeepAgentsTeamChannelProducer` [packages/agents/octobot_agents/team/channels/deep_agents_team.py:63-133]().
*   **Memory**: Uses `InMemoryStore` and `MemorySaver` for state persistence and long-term "memories" via `CompositeBackend` [packages/agents/octobot_agents/team/channels/deep_agents_team.py:44-52]().
*   **Execution**: Controlled via `MAX_ITERATIONS` to prevent infinite loops in agent reasoning [packages/agents/octobot_agents/team/channels/deep_agents_team.py:78]().
*   **Analysis Storage**: Decisions are persisted via `history.create_analysis_storage()` [packages/agents/octobot_agents/team/channels/deep_agents_team.py:127-130]().

### Specialized Agents
The AI trading mode relies on a team of specialized agents that collaborate to produce trading signals:

| Agent Name | Responsibility | Code Reference |
| :--- | :--- | :--- |
| **Bull Research** | Analyzes market trends for bullish signals. | `BullResearchAgent` [packages/tentacles/Agent/sub_agents/bull_bear_research_agent/bull_research_agent.py]() |
| **Bear Research** | Analyzes market trends for bearish signals. | `BearResearchAgent` [packages/tentacles/Agent/sub_agents/bull_bear_research_agent/bear_research_agent.py]() |
| **Manager Agent** | Orchestrates the team and delegates tasks. | `ManagerAgentProducer` [packages/agents/octobot_agents/team/manager/channels/manager_agent.py:27-33]() |

### Data Flow: Agent Orchestration
This diagram shows how a task flows through the Deep Agent Team.

**Deep Agent Team Workflow**
```mermaid
sequenceDiagram
    participant P as "Producer(DeepAgentsTeam)"
    participant M as "ManagerAgent(manager_agent.py)"
    participant W as "Worker(e.g.BearResearchAgent)"
    participant S as "Storage(CompositeBackend)"

    P->>M: "invoke(task)"
    M->>S: "load_memory(thread_id)"
    M->>W: "delegate(sub_task)"
    W->>W: "process_skills()"
    W-->>M: "sub_task_result"
    M->>M: "plan_next_step(TodoListMiddleware)"
    M->>P: "final_response"
    P->>S: "save_analysis(agent_name,result)"
```
Sources: [packages/agents/octobot_agents/team/channels/deep_agents_team.py:142-166](), [packages/agents/octobot_agents/agent/channels/deep_agent.py:91-136]()

---

## AI Trading Mode & Strategies

The AI Trading Mode is a top-level trading strategy that orchestrates agent teams to manage a portfolio.

### AI Index Trading Mode
The `AIIndexTradingMode` uses a `DeepAgentsTeam` to analyze a set of symbols and determine their relative weights in an index-style portfolio.

*   **Implementation**: Extends `AbstractTradingMode` to convert agent outputs into `Order` objects via the `Trader`.
*   **Agent Team**: Utilizes `DeepAgentTeam` defined in [packages/tentacles/Trading/Mode/ai_trading_mode/deep_agent_team.py]().

### LLM Strategy Evaluators
Evaluators like `GPTEvaluator` act as bridges between the Evaluator System and the AI Agents. They consume market data and produce a normalized signal.

*   **Key Class**: `GPTEvaluator` in [packages/tentacles/Evaluator/TA/ai_evaluator/ai.py:40-150]().
*   **Confidence**: Returns signals based on a `min_confidence_threshold` [packages/tentacles/Evaluator/TA/ai_evaluator/ai.py:125-129]().
*   **Indicator Pre-processing**: Can apply technical indicators (EMA, SMA, RSI, KAMA) before passing data to the LLM [packages/tentacles/Evaluator/TA/ai_evaluator/ai.py:48-56]().

### Natural Language to Code Mapping: Agent Skills
Agents are equipped with "Skills" (tools) which are Python functions they can call. The mapping from natural language tool requests to code execution is handled by the `DeepAgent` harness.

**Agent Skill Execution Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace(LLM)"
        T1["'Analyze RSI for BTC'"]
        T2["'Check News Sentiment'"]
    end

    subgraph "CodeEntitySpace(Skills/Tools)"
        T1 --> S1["technical_analysis_agent.py"]
        T2 --> S2["sentiment_analysis_agent.py"]
        
        S1 --> F1["get_ta_indicators()"]
        S2 --> F2["get_social_sentiment()"]
    end

    subgraph "OctoBotCore"
        F1 --> C1["EvaluatorMatrix"]
        F2 --> C2["SocialEvaluator"]
    end
```
Sources: [packages/agents/octobot_agents/agent/channels/deep_agent.py:157-195](), [packages/agents/octobot_agents/team/channels/deep_agents_team.py:135-141]()

---

## Technical Implementation Details

### Analysis Storage
Agent decisions and "reasoning" steps are saved to a dedicated storage backend for auditing and debugging.
*   **Function**: `save_analysis(agent_name, result)` in [packages/agents/octobot_agents/team/channels/deep_agents_team.py:142-166]().
*   **Storage Backend**: Uses `history.create_analysis_storage()` to persist results [packages/agents/octobot_agents/team/channels/deep_agents_team.py:127]().

### RPM Limiting
To prevent hitting API rate limits during high-frequency trading or multi-symbol analysis, the `RPMLimiter` provides an asynchronous lock-based sliding window.
*   **Logic**: Tracks timestamps in a `collections.deque` and forces `asyncio.sleep` if the count exceeds the `rpm` cap within a 60-second window [packages/tentacles/Services/Services_bases/gpt_service/rpm_limiter.py:39-51]().

### Streaming Support
Deep agents support streaming responses, allowing the UI to display the agent's "thought process" in real-time.
*   **Toggle**: `ENABLE_STREAMING` [packages/agents/octobot_agents/team/channels/deep_agents_team.py:80]().

### MCP (Model Context Protocol)
The `LLMService` can automatically inject tools from MCP servers, allowing OctoBot agents to interact with external systems using a standardized protocol.
*   **Config**: `CONFIG_LLM_MCP_SERVERS` and `CONFIG_LLM_AUTO_INJECT_MCP_TOOLS` [packages/tentacles/Services/Services_bases/gpt_service/gpt.py:111-122]().

Sources: [packages/agents/octobot_agents/team/channels/deep_agents_team.py](), [packages/agents/octobot_agents/agent/channels/deep_agent.py](), [packages/tentacles/Services/Services_bases/gpt_service/gpt.py](), [packages/tentacles/Evaluator/TA/ai_evaluator/ai.py](), [packages/tentacles/Services/Services_bases/gpt_service/rpm_limiter.py](), [packages/tentacles/Services/Services_bases/langchain_service/langchain.py]()

---

# Page: Backtesting & Strategy Optimization

# Backtesting & Strategy Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [octobot/api/__init__.py](octobot/api/__init__.py)
- [octobot/api/backtesting.py](octobot/api/backtesting.py)
- [octobot/api/strategy_optimizer.py](octobot/api/strategy_optimizer.py)
- [octobot/backtesting/independent_backtesting.py](octobot/backtesting/independent_backtesting.py)
- [octobot/backtesting/octobot_backtesting.py](octobot/backtesting/octobot_backtesting.py)
- [octobot/logger.py](octobot/logger.py)
- [octobot/octobot_backtesting_factory.py](octobot/octobot_backtesting_factory.py)
- [octobot/strategy_optimizer/strategy_design_optimizer.py](octobot/strategy_optimizer/strategy_design_optimizer.py)
- [octobot/strategy_optimizer/strategy_optimizer.py](octobot/strategy_optimizer/strategy_optimizer.py)
- [octobot/strategy_optimizer/test_suite_result.py](octobot/strategy_optimizer/test_suite_result.py)
- [tests/functional_tests/backtesting_tests/backtesting_test.py](tests/functional_tests/backtesting_tests/backtesting_test.py)
- [tests/functional_tests/launch_test/launch_test.py](tests/functional_tests/launch_test/launch_test.py)
- [tests/test_utils/bot_management.py](tests/test_utils/bot_management.py)
- [tests/test_utils/logging.py](tests/test_utils/logging.py)
- [tests/unit_tests/trading_modes_tests/trading_mode_test_toolkit.py](tests/unit_tests/trading_modes_tests/trading_mode_test_toolkit.py)

</details>



OctoBot provides a comprehensive suite for validating trading strategies against historical market data. This system allows users to simulate trading performance, optimize strategy parameters using genetic algorithms, and collect historical data from various exchanges. The backtesting architecture is designed to be isolated from live trading environments to ensure safety and data integrity.

### System Overview

The backtesting and optimization ecosystem is composed of three primary pillars:
1.  **Execution Engine**: Handles the replay of historical data and simulated order execution via a dedicated time-stepped loop.
2.  **Optimization Layer**: Automates the search for profitable configurations using multi-processing and scoring metrics.
3.  **Data Management**: Collects and stores OHLCV (Open, High, Low, Close, Volume) data in specialized SQLite-based storage formats.

### 1. Backtesting Engine
The backtesting engine allows for the execution of OctoBot strategies on historical data files. It uses the `OctoBotBacktesting` class to manage the lifecycle of a backtest, including initializing simulated exchanges, matrix, and evaluators [octobot/backtesting/octobot_backtesting.py:55-104](). For higher-level management, `IndependentBacktesting` provides an interface to run backtests in isolation, handling configuration adaptation and metadata storage [octobot/backtesting/independent_backtesting.py:45-106]().

*   **Isolation**: Backtests use a unique `bot_id` [octobot/backtesting/octobot_backtesting.py:76]() and dedicated run databases to prevent interference with live trading state [octobot/backtesting/octobot_backtesting.py:113-121]().
*   **Metadata**: Every run stores comprehensive results, including profitability, win rate, and draw-down. This is managed by identifying runs through `RunDatabasesIdentifier` [octobot/strategy_optimizer/strategy_design_optimizer.py:105]().
*   **API**: Developers can programmatically start, stop, and query backtests via the backtesting API [octobot/api/backtesting.py:21-56]().

For details, see [Backtesting Engine](#6.1).

**Sources:** [octobot/backtesting/octobot_backtesting.py:55-144](), [octobot/backtesting/independent_backtesting.py:45-106](), [octobot/api/backtesting.py:21-56]().

### 2. Strategy Optimizer
The Strategy Optimizer is a tool for finding the most effective configurations for a given strategy. It can iterate through combinations of technical evaluators, timeframes, and risk levels [octobot/strategy_optimizer/strategy_optimizer.py:87-117]().

*   **Optimization Modes**: OctoBot supports both standard `StrategyOptimizer` and advanced `StrategyDesignOptimizer`. The latter supports multi-processed optimization to utilize multiple CPU cores by distributing runs across a process pool using `multi_processed_optimize` [octobot/strategy_optimizer/strategy_design_optimizer.py:135-162]().
*   **Factory Pattern**: The `StrategyDesignOptimizerFactory` is used to create the most advanced optimizer instances based on the current trading mode [octobot/api/strategy_optimizer.py:26-31]().
*   **Queue Management**: The design optimizer handles complex run scheduling, allowing campaigns to be paused and resumed using `resume_design_strategy_optimizer` [octobot/api/strategy_optimizer.py:53-57]().

For details, see [Strategy Optimizer](#6.2).

**Sources:** [octobot/strategy_optimizer/strategy_optimizer.py:44-138](), [octobot/strategy_optimizer/strategy_design_optimizer.py:63-162](), [octobot/api/strategy_optimizer.py:22-58]().

### 3. Historical Data Collection
To perform backtests, OctoBot requires historical market data. The system includes collectors that fetch data from exchanges and store it in local databases.

*   **Data Formats**: Data is typically stored in SQLite-based OHLCV formats, managed by `backtesting_data` objects which track specific data files [octobot/backtesting/independent_backtesting.py:89-91]().
*   **Exchange Simulation**: During backtesting, the `OctoBotBacktesting` instance initializes simulated exchanges that consume these data files [octobot/backtesting/octobot_backtesting.py:130]().
*   **Resource Management**: The engine ensures data integrity by enforcing database size limits after runs [octobot/backtesting/independent_backtesting.py:59]().

For details, see [Historical Data Collection](#6.3).

**Sources:** [octobot/backtesting/independent_backtesting.py:45-106](), [octobot/backtesting/octobot_backtesting.py:85-90](), [octobot/api/backtesting.py:71-72]().

### Code Entity Space Mapping

The following diagram maps high-level backtesting concepts to their respective code entities and files.

**Backtesting Component Relationships**
```mermaid
graph TD
    subgraph "Execution_Layer"
        IB["IndependentBacktesting (independent_backtesting.py)"]
        OBB["OctoBotBacktesting (octobot_backtesting.py)"]
        OBF["OctoBotBacktestingFactory (octobot_backtesting_factory.py)"]
    end

    subgraph "Optimization_Layer"
        SO["StrategyOptimizer (strategy_optimizer.py)"]
        SDO["StrategyDesignOptimizer (strategy_design_optimizer.py)"]
        SDOF["StrategyDesignOptimizerFactory (strategy_design_optimizer_factory.py)"]
    end

    subgraph "Data_And_Storage"
        DB["RunDatabasesIdentifier (octobot_commons.databases)"]
        BAPI["backtesting_api (octobot_backtesting.api)"]
    end

    OBF -->|"creates"| IB
    IB -->|"initializes"| OBB
    SDOF -->|"creates"| SDO
    SDO -->|"manages_runs_of"| IB
    SO -->|"iterates_configs"| OBB
    OBB -->|"uses"| DB
    OBB -->|"fetches_via"| BAPI
```
**Sources:** [octobot/backtesting/independent_backtesting.py:91-106](), [octobot/strategy_optimizer/strategy_design_optimizer.py:101-105](), [octobot/api/strategy_optimizer.py:26-31]().

### Backtesting Lifecycle

The lifecycle of a backtest run involves several stages, from configuration initialization to the final report generation.

**Backtesting Startup Sequence**
```mermaid
sequenceDiagram
    participant API as "octobot.api.backtesting"
    participant IB as "IndependentBacktesting"
    participant OBB as "OctoBotBacktesting"
    participant DB as "commons_databases"

    API->>IB: "create_independent_backtesting()"
    API->>IB: "initialize_and_run()"
    IB->>IB: "initialize_config()"
    IB->>OBB: "initialize_and_run()"
    OBB->>DB: "init_bot_storage(bot_id, run_identifier)"
    OBB->>OBB: "_init_matrix()"
    OBB->>OBB: "_init_exchanges()"
    OBB->>OBB: "_create_evaluators()"
    OBB->>OBB: "start_backtesting(backtesting_instance)"
```
**Sources:** [octobot/api/backtesting.py:21-41](), [octobot/backtesting/independent_backtesting.py:108-122](), [octobot/backtesting/octobot_backtesting.py:104-144]().

### Summary Table: Key Optimization Classes

| Class | File | Responsibility |
| :--- | :--- | :--- |
| `IndependentBacktesting` | [octobot/backtesting/independent_backtesting.py:45]() | High-level wrapper for running isolated backtests. |
| `OctoBotBacktesting` | [octobot/backtesting/octobot_backtesting.py:55]() | Core engine for replaying data and managing simulated components. |
| `StrategyOptimizer` | [octobot/strategy_optimizer/strategy_optimizer.py:44]() | Tool for finding optimal configurations via simple iteration. |
| `StrategyDesignOptimizer` | [octobot/strategy_optimizer/strategy_design_optimizer.py:63]() | Multi-processed optimization for complex strategy design and genetic evolution. |

**Sources:** [octobot/backtesting/independent_backtesting.py:45-46](), [octobot/backtesting/octobot_backtesting.py:55-56](), [octobot/strategy_optimizer/strategy_optimizer.py:44-45](), [octobot/strategy_optimizer/strategy_design_optimizer.py:63-64]().

---

# Page: Backtesting Engine

# Backtesting Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [octobot/api/__init__.py](octobot/api/__init__.py)
- [octobot/api/backtesting.py](octobot/api/backtesting.py)
- [octobot/api/strategy_optimizer.py](octobot/api/strategy_optimizer.py)
- [octobot/backtesting/abstract_backtesting_test.py](octobot/backtesting/abstract_backtesting_test.py)
- [octobot/backtesting/independent_backtesting.py](octobot/backtesting/independent_backtesting.py)
- [octobot/backtesting/octobot_backtesting.py](octobot/backtesting/octobot_backtesting.py)
- [octobot/logger.py](octobot/logger.py)
- [octobot/octobot_backtesting_factory.py](octobot/octobot_backtesting_factory.py)
- [octobot/storage/trading_metadata.py](octobot/storage/trading_metadata.py)
- [octobot/strategy_optimizer/optimizer_data_files/ExchangeHistoryDataCollector_1711122002.311132.data](octobot/strategy_optimizer/optimizer_data_files/ExchangeHistoryDataCollector_1711122002.311132.data)
- [octobot/strategy_optimizer/strategy_design_optimizer.py](octobot/strategy_optimizer/strategy_design_optimizer.py)
- [octobot/strategy_optimizer/strategy_optimizer.py](octobot/strategy_optimizer/strategy_optimizer.py)
- [octobot/strategy_optimizer/test_suite_result.py](octobot/strategy_optimizer/test_suite_result.py)
- [tests/functional_tests/backtesting_tests/backtesting_test.py](tests/functional_tests/backtesting_tests/backtesting_test.py)
- [tests/functional_tests/launch_test/launch_test.py](tests/functional_tests/launch_test/launch_test.py)
- [tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py](tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py)
- [tests/static/config.json](tests/static/config.json)
- [tests/static/default_tentacles_config.json](tests/static/default_tentacles_config.json)
- [tests/test_utils/bot_management.py](tests/test_utils/bot_management.py)
- [tests/test_utils/config.py](tests/test_utils/config.py)
- [tests/test_utils/logging.py](tests/test_utils/logging.py)
- [tests/test_utils/memory_check_util.py](tests/test_utils/memory_check_util.py)
- [tests/unit_tests/trading_modes_tests/trading_mode_test_toolkit.py](tests/unit_tests/trading_modes_tests/trading_mode_test_toolkit.py)

</details>



The Backtesting Engine is a core subsystem of OctoBot designed to simulate trading strategies using historical market data. It provides a sandboxed environment where the bot's logic—including evaluators, trading modes, and risk management—operates identically to live trading, but with time controlled by a historical data replayer. The engine is architected to ensure complete isolation from live trading states and supports both integrated and independent execution modes.

## Backtesting Architecture

The backtesting system is divided into two primary layers: `IndependentBacktesting`, which handles the high-level setup and configuration adaptation, and `OctoBotBacktesting`, which manages the lifecycle of the simulated bot components.

### Implementation Overview
- **IndependentBacktesting**: Acts as a wrapper that prepares the environment. It adapts the live configuration for backtesting, generates unique run IDs, and initializes the storage layer [octobot/backtesting/independent_backtesting.py:45-106]().
- **OctoBotBacktesting**: The engine that instantiates the simulated components, including the Evaluator Matrix, Exchange Simulators, and Service Feeds [octobot/backtesting/octobot_backtesting.py:54-103]().
- **Isolation**: Each backtest run is assigned a unique `bot_id` (UUID) [octobot/backtesting/octobot_backtesting.py:76](). This ID is used to partition the `RunDatabases`, ensuring that backtesting logs, trades, and portfolio states do not interfere with other runs or live data [octobot/backtesting/octobot_backtesting.py:113-121]().

### Component Interaction Diagram
This diagram illustrates how the backtesting classes bridge the gap between user configuration and the simulated execution environment.

Title: Backtesting Component Orchestration
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConfig["User Configuration (config.json)"]
        BTFiles["Historical Data Files (.data)"]
    end

    subgraph "Code Entity Space: Backtesting Orchestration"
        IB["IndependentBacktesting Class [octobot/backtesting/independent_backtesting.py]"]
        OBB["OctoBotBacktesting Class [octobot/backtesting/octobot_backtesting.py]"]
        BTAPI["octobot.api.backtesting [octobot/api/backtesting.py]"]
        OBBTF["OctoBotBacktestingFactory [octobot/octobot_backtesting_factory.py]"]
    end

    subgraph "Simulated Runtime"
        ExSim["ExchangeSimulator"]
        Matrix["EvaluatorMatrix"]
        TimeUp["TimeUpdater"]
    end

    UserConfig --> OBBTF
    OBBTF --> IB
    IB -->|Initializes| OBB
    OBB -->|Calls| BTAPI
    OBB -->|Creates| Matrix
    OBB -->|Spawns| ExSim
    BTAPI -->|Drives| TimeUp
    TimeUp -->|Updates| ExSim
```
Sources: [octobot/backtesting/independent_backtesting.py:91-106](), [octobot/backtesting/octobot_backtesting.py:122-139](), [octobot/api/backtesting.py:21-56](), [octobot/octobot_backtesting_factory.py:24-56]()

## Data Management and Metadata

Backtesting relies on SQLite-based data files containing OHLCV (Open, High, Low, Close, Volume) or social media data. The engine manages these files and generates detailed run metadata for analysis.

### Backtesting Factory
The `OctoBotBacktestingFactory` is a specialized subclass of the main `OctoBot` class designed to streamline the creation of backtesting instances [octobot/octobot_backtesting_factory.py:24-35](). It initializes the `IndependentBacktesting` instance using data files defined in the configuration [octobot/octobot_backtesting_factory.py:41-49]().

### Run Metadata Storage
Upon completion, the engine stores a comprehensive report of the run. This includes profitability stats, duration, and the specific configuration used [octobot/storage/trading_metadata.py:52-59](). The metadata is stored using a `DBWriter` targeting the specific backtesting metadata identifier [octobot/storage/trading_metadata.py:55-58]().

| Metadata Field | Description | Source |
| :--- | :--- | :--- |
| `profitability` | Average profitability across all simulated exchanges | [octobot/storage/trading_metadata.py:106-109]() |
| `win_rate` | Percentage of winning trades based on buy/sell entries | [octobot/storage/trading_metadata.py:130-134]() |
| `draw_down` | Maximum observed drawdown during the run | [octobot/storage/trading_metadata.py:135-138]() |
| `duration` | Total simulated time elapsed in the backtest | [octobot/storage/trading_metadata.py:141-144]() |

Title: Run Metadata Storage Flow
```mermaid
sequenceDiagram
    participant OBB as OctoBotBacktesting
    participant TMA as trading_metadata.py
    participant DBW as DBWriter
    
    OBB->>TMA: store_backtesting_run_metadata(exchange_managers, start_time, ...)
    TMA->>TMA: _get_trading_metadata()
    Note right of TMA: Aggregates Profitability,<br/>Drawdown, and Win Rate
    TMA->>DBW: database(run_dbs_identifier)
    DBW-->>TMA: writer
    TMA->>DBW: writer.log(DBTables.METADATA, run_metadata)
    TMA->>OBB: Return metadata dict
```
Sources: [octobot/storage/trading_metadata.py:52-87](), [octobot/backtesting/octobot_backtesting.py:161-167]()

## Execution Lifecycle

The backtesting lifecycle is strictly managed to ensure all async tasks are synchronized with the simulated clock.

1.  **Initialization**: `IndependentBacktesting` adapts the configuration, applying limits and registering available data [octobot/backtesting/independent_backtesting.py:108-134]().
2.  **Resource Setup**: `OctoBotBacktesting` initializes the Evaluator Matrix (`_init_matrix`), creates simulated exchange instances (`_init_exchanges`), and sets up service feeds [octobot/backtesting/octobot_backtesting.py:122-135]().
3.  **Time Window Configuration**: The engine determines the common time range across all provided data files via `_configure_backtesting_time_window` [octobot/backtesting/octobot_backtesting.py:126]().
4.  **Execution**: The `backtesting_api.start_backtesting` function is called, which triggers the `TimeUpdater` to begin replaying data [octobot/backtesting/octobot_backtesting.py:139]().
5.  **Teardown**: On completion or manual stop, the engine stores the final portfolio state and history in the run storage before closing database connections and stopping importers [octobot/backtesting/octobot_backtesting.py:144-170]().

### State Isolation Mechanisms
To prevent backtests from affecting the live bot:
- **Database Partitioning**: The `RunDatabasesProvider` uses the unique `bot_id` to create isolated SQLite instances [octobot/backtesting/octobot_backtesting.py:113-121]().
- **Log Redirection**: Backtesting logs can be suppressed. If `enable_logs` is false, the global logger level is set to `logging.ERROR` [octobot/backtesting/independent_backtesting.py:115-116]().
- **Memory Management**: The `stop` method includes optional memory checks and explicit garbage collection triggers to clean up historical datasets [octobot/backtesting/octobot_backtesting.py:171-175]().
- **Community Mocking**: `OctoBotBacktestingFactory` uses a `_BacktestingCommunityAuthenticator` to prevent backtests from attempting to sync with OctoBot Cloud [octobot/octobot_backtesting_factory.py:30, 63-78]().

### Strategy Optimization Integration
The backtesting engine is the foundation for the `StrategyDesignOptimizer`. It allows running thousands of backtests in parallel using a `multiprocessing.Pool` or concurrent futures [octobot/strategy_optimizer/strategy_design_optimizer.py:135-161](). Each process runs an independent backtest with a unique configuration to find optimal strategy parameters.

Title: Strategy Design Optimization Flow
```mermaid
graph LR
    subgraph "Optimization Loop"
        SDO["StrategyDesignOptimizer [octobot/strategy_optimizer/strategy_design_optimizer.py]"]
        Pool["multiprocessing.Pool"]
        Run["Backtesting Run"]
    end
    
    SDO -->|Spawns| Pool
    Pool -->|Executes| Run
    Run -->|Reports| SDO
```
Sources: [octobot/strategy_optimizer/strategy_design_optimizer.py:135-161](), [octobot/strategy_optimizer/strategy_optimizer.py:87-134](), [octobot/backtesting/independent_backtesting.py:108-130](), [octobot/backtesting/octobot_backtesting.py:105-143]()

---

# Page: Strategy Optimizer

# Strategy Optimizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [octobot/api/__init__.py](octobot/api/__init__.py)
- [octobot/api/backtesting.py](octobot/api/backtesting.py)
- [octobot/api/strategy_optimizer.py](octobot/api/strategy_optimizer.py)
- [octobot/backtesting/independent_backtesting.py](octobot/backtesting/independent_backtesting.py)
- [octobot/backtesting/octobot_backtesting.py](octobot/backtesting/octobot_backtesting.py)
- [octobot/logger.py](octobot/logger.py)
- [octobot/octobot_backtesting_factory.py](octobot/octobot_backtesting_factory.py)
- [octobot/strategy_optimizer/strategy_design_optimizer.py](octobot/strategy_optimizer/strategy_design_optimizer.py)
- [octobot/strategy_optimizer/strategy_optimizer.py](octobot/strategy_optimizer/strategy_optimizer.py)
- [octobot/strategy_optimizer/strategy_test_suite.py](octobot/strategy_optimizer/strategy_test_suite.py)
- [octobot/strategy_optimizer/test_suite_result.py](octobot/strategy_optimizer/test_suite_result.py)
- [tests/Dockerfile](tests/Dockerfile)
- [tests/docker-entrypoint.sh](tests/docker-entrypoint.sh)
- [tests/functional_tests/backtesting_tests/backtesting_test.py](tests/functional_tests/backtesting_tests/backtesting_test.py)
- [tests/functional_tests/launch_test/launch_test.py](tests/functional_tests/launch_test/launch_test.py)
- [tests/test_utils/bot_management.py](tests/test_utils/bot_management.py)
- [tests/test_utils/logging.py](tests/test_utils/logging.py)
- [tests/unit_tests/__init__.py](tests/unit_tests/__init__.py)
- [tests/unit_tests/strategy_optimizer/test_strategy_optimizer.py](tests/unit_tests/strategy_optimizer/test_strategy_optimizer.py)
- [tests/unit_tests/strategy_optimizer/test_strategy_test_suite.py](tests/unit_tests/strategy_optimizer/test_strategy_test_suite.py)
- [tests/unit_tests/trading_modes_tests/trading_mode_test_toolkit.py](tests/unit_tests/trading_modes_tests/trading_mode_test_toolkit.py)

</details>



The Strategy Optimizer is a high-performance toolset designed to find the most effective trading configurations by executing large-scale backtesting campaigns. It automates the process of testing various combinations of technical evaluators, timeframes, risk levels, and strategy-specific parameters using genetic algorithms and multi-processed execution.

## Strategy Optimizer Architecture

The optimization system is divided into two primary classes: the `StrategyOptimizer`, which handles standard configuration permutations, and the `StrategyDesignOptimizer`, which focuses on deep parameter tuning and genetic optimization.

### Code Entity Space Bridge

The following diagram maps the high-level optimization concepts to their respective implementations in the codebase.

**Optimization Component Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Optimization_Campaign"]
        B["Parameter_Tuning"]
        C["Market_Scenarios"]
        D["Result_Ranking"]
    end

    subgraph "Code_Entity_Space"
        A1["StrategyDesignOptimizer"]
        A2["optimization_campaign.py"]
        B1["OptimizerSettings"]
        B2["ConfigTypes"]
        C1["StrategyTestSuite"]
        C2["IndependentBacktesting"]
        D1["TestSuiteResult"]
        D2["run_results"]
    end

    A --- A1
    A --- A2
    B --- B1
    B --- B2
    C --- C1
    C --- C2
    D --- D1
    D --- D2
```
**Sources:** [octobot/strategy_optimizer/strategy_design_optimizer.py:52-56](), [octobot/strategy_optimizer/strategy_optimizer.py:44-76](), [octobot/strategy_optimizer/strategy_design_optimizer.py:102-105](), [octobot/strategy_optimizer/strategy_test_suite.py:30-41]()

---

## StrategyOptimizer

The `StrategyOptimizer` class is the entry point for testing combinations of Technical Analysis (TA) evaluators and timeframes for a specific strategy. It is initialized with a strategy class name and validates compatibility with the active trading mode [octobot/strategy_optimizer/strategy_optimizer.py:49-60]().

### Key Functions
- `find_optimal_configuration`: Orchestrates the iteration over configurations. It suppresses standard logging to `logging.ERROR` to improve performance during mass backtests [octobot/strategy_optimizer/strategy_optimizer.py:87-124]().
- `_iterate_on_configs`: A nested loop structure that permutes through risks, technical evaluators, and timeframes [octobot/strategy_optimizer/strategy_optimizer.py:139-170]().
- `_get_activated_element`: Manages the selection of which evaluators or timeframes are enabled for a specific run [octobot/strategy_optimizer/strategy_optimizer.py:172-185]().

**Sources:** [octobot/strategy_optimizer/strategy_optimizer.py:44-138]()

---

## StrategyDesignOptimizer & Genetic Algorithms

The `StrategyDesignOptimizer` provides a more advanced framework for optimizing specific strategy parameters (e.g., RSI periods, Bollinger Band deviations). It supports multi-processing to utilize all available CPU cores and can handle complex nested configuration types [octobot/strategy_optimizer/strategy_design_optimizer.py:52-56]().

### Execution Flow
1.  **Initialization**: Loads the base `config` and `tentacles_setup_config` and identifies the optimization campaign name [octobot/strategy_optimizer/strategy_design_optimizer.py:93-115]().
2.  **Queue Management**: Runs are scheduled in a `multiprocessing.Queue`. The optimizer tracks progress via a `START_QUEUE_KEY` and `DONE_QUEUE_KEY` [octobot/strategy_optimizer/strategy_design_optimizer.py:68-70]().
3.  **Multi-processing**: Uses `multiprocessing.Pool` or manual process management to run `IndependentBacktesting` instances in parallel, utilizing `multiprocessing.cpu_count()` minus idle cores [octobot/strategy_optimizer/strategy_design_optimizer.py:135-161]().

**Optimization Data Flow**
```mermaid
sequenceDiagram
    participant UI as "WebInterface/CLI"
    participant SDO as "StrategyDesignOptimizer"
    participant Q as "multiprocessing.Queue"
    participant W as "Worker_Processes"
    participant IB as "IndependentBacktesting"

    UI->>SDO: "initialize(is_resuming)"
    SDO->>SDO: "generate_and_save_run()"
    SDO->>Q: "Put_run_hash"
    loop "Parallel_Execution"
        W->>Q: "Get_next_run"
        W->>IB: "initialize_and_run()"
        IB->>IB: "octobot_backtesting.initialize_and_run()"
        W->>SDO: "Signal_completion"
    end
    SDO->>UI: "Return_Overall_Progress"
```
**Sources:** [octobot/strategy_optimizer/strategy_design_optimizer.py:116-161](), [octobot/api/strategy_optimizer.py:26-46](), [octobot/backtesting/independent_backtesting.py:45-106](), [octobot/backtesting/independent_backtesting.py:108-121]()

---

## StrategyTestSuite & Market Scenarios

The `StrategyTestSuite` evaluates how a strategy performs across different market conditions. Instead of a single backtest, it runs the strategy against specific scenarios (uptrend, downtrend, flat, etc.) to ensure robustness across varying volatility and price action [octobot/strategy_optimizer/strategy_test_suite.py:30-41]().

### Market Scenarios
The suite executes the following tests to simulate diverse market conditions [octobot/strategy_optimizer/strategy_test_suite.py:53-54]():
- `test_slow_downtrend`
- `test_sharp_downtrend`
- `test_flat_markets`
- `test_slow_uptrend`
- `test_sharp_uptrend`
- `test_up_then_down`

### TestSuiteResult
Each optimization run produces a `TestSuiteResult`. This object aggregates metrics such as:
-   **Profitability Results**: A list of tuples containing strategy profitability vs market average profitability [octobot/strategy_optimizer/strategy_test_suite.py:102-103]().
-   **Trade Counts**: The total number of trades executed during the scenario [octobot/strategy_optimizer/strategy_test_suite.py:110-110]().
-   **Configuration Context**: Includes the risk level, timeframe, and evaluators used [octobot/strategy_optimizer/strategy_test_suite.py:43-49]().

**Sources:** [octobot/strategy_optimizer/strategy_test_suite.py:30-110](), [octobot/strategy_optimizer/test_suite_result.py:1-25]()

---

## Running Optimization Campaigns

Optimization can be triggered via the OctoBot API, which abstracts the complexity of the underlying optimizer classes.

### API Integration
The `octobot/api/strategy_optimizer.py` provides the following key endpoints:

| Function | Description |
| :--- | :--- |
| `create_design_strategy_optimizer` | Factory method to instantiate the optimizer [octobot/api/strategy_optimizer.py:26-31](). |
| `initialize_design_strategy_optimizer` | Prepares the optimizer state and loads queues [octobot/api/strategy_optimizer.py:34-36](). |
| `resume_design_strategy_optimizer` | Continues an interrupted optimization campaign [octobot/api/strategy_optimizer.py:53-58](). |
| `get_optimizer_overall_progress` | Returns completion percentage and current run ID [octobot/api/strategy_optimizer.py:80-81](). |
| `cancel_strategy_optimizer` | Stops the current optimization campaign [octobot/api/strategy_optimizer.py:64-65](). |

### Resource Management
To prevent system instability, the optimizer allows configuring `required_idle_cores`. This ensures that even during intensive optimization, the system remains responsive by leaving some CPU cores free [octobot/strategy_optimizer/strategy_design_optimizer.py:142-143](). The active processes count is calculated as `multiprocessing.cpu_count() - abs(optimizer_settings.required_idle_cores)` [octobot/strategy_optimizer/strategy_design_optimizer.py:142-143]().

### Strategy Optimizer Integration Diagram
This diagram illustrates how the API layer interacts with the core optimizer and backtesting logic.

```mermaid
graph LR
    subgraph "API_Layer"
        API["octobot/api/strategy_optimizer.py"]
    end
    subgraph "Core_Logic"
        SDO["StrategyDesignOptimizer"]
        SO["StrategyOptimizer"]
    end
    subgraph "Execution"
        IB["IndependentBacktesting"]
        OBB["OctoBotBacktesting"]
    end

    API -->|creates| SDO
    API -->|creates| SO
    SDO -->|launches| IB
    SO -->|launches| IB
    IB -->|wraps| OBB
```
**Sources:** [octobot/api/strategy_optimizer.py:22-31](), [octobot/strategy_optimizer/strategy_design_optimizer.py:157-161](), [octobot/backtesting/independent_backtesting.py:91-106]()

**Sources:** [octobot/api/strategy_optimizer.py:1-134](), [octobot/strategy_optimizer/strategy_design_optimizer.py:135-150]()

---

# Page: Historical Data Collection

# Historical Data Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [additional_tests/historical_backend_tests/.env.template](additional_tests/historical_backend_tests/.env.template)
- [additional_tests/historical_backend_tests/__init__.py](additional_tests/historical_backend_tests/__init__.py)
- [additional_tests/historical_backend_tests/test_clickhouse_candles.py](additional_tests/historical_backend_tests/test_clickhouse_candles.py)
- [additional_tests/historical_backend_tests/test_iceberg_candles.py](additional_tests/historical_backend_tests/test_iceberg_candles.py)
- [dev_requirements.txt](dev_requirements.txt)
- [octobot/community/errors_upload/sentry_aiohttp_transport.py](octobot/community/errors_upload/sentry_aiohttp_transport.py)
- [octobot/community/history_backend/__init__.py](octobot/community/history_backend/__init__.py)
- [octobot/community/history_backend/clickhouse_historical_backend_client.py](octobot/community/history_backend/clickhouse_historical_backend_client.py)
- [octobot/community/history_backend/historical_backend_client.py](octobot/community/history_backend/historical_backend_client.py)
- [octobot/community/history_backend/history_backend_factory.py](octobot/community/history_backend/history_backend_factory.py)
- [octobot/community/history_backend/iceberg_historical_backend_client.py](octobot/community/history_backend/iceberg_historical_backend_client.py)
- [octobot/community/history_backend/util.py](octobot/community/history_backend/util.py)
- [setup.cfg](setup.cfg)
- [standard.rc](standard.rc)
- [tests/functional_tests/evaluators_tests/__init__.py](tests/functional_tests/evaluators_tests/__init__.py)
- [tests/functional_tests/evaluators_tests/abstract_TA_test.py](tests/functional_tests/evaluators_tests/abstract_TA_test.py)
- [tests/static/AbstractExchangeHistoryCollector_1586017993.616272.data](tests/static/AbstractExchangeHistoryCollector_1586017993.616272.data)
- [tests/test_utils/data_bank.py](tests/test_utils/data_bank.py)
- [tests/unit_tests/community/errors_upload/test_sentry_aiohttp_transport.py](tests/unit_tests/community/errors_upload/test_sentry_aiohttp_transport.py)

</details>



Historical data collection in OctoBot is the process of gathering, parsing, and storing Market Data (OHLCV) for use in backtesting and strategy optimization. The system supports local storage for standard users and high-performance distributed backends for community or enterprise-scale data management.

## Architecture Overview

The historical data system is built around a provider-consumer model where collectors fetch data from exchange REST APIs, and backend clients manage the persistence layer.

### Data Flow Diagram

The following diagram illustrates the flow from the Exchange to the storage backends.

**Historical Data Flow**
```mermaid
graph TD
    subgraph "Data Acquisition"
        A["Exchange (REST API)"] --> B["ExchangeHistoryCollector"]
    end

    subgraph "Processing & Parsing"
        B --> C["Data Parsers"]
        C --> D["OHLCV Storage Manager"]
    end

    subgraph "Storage Backends"
        D --> E["SQLite (.data files)"]
        D --> F["HistoricalBackendClient (Interface)"]
        F --> G["IcebergHistoricalBackendClient"]
        F --> H["ClickhouseHistoricalBackendClient"]
    end

    subgraph "Consumers"
        E --> I["Backtesting Engine"]
        G --> I["Backtesting Engine"]
        H --> I["Backtesting Engine"]
        E --> J["DataBank (Testing)"]
    end
```
Sources: [octobot/community/history_backend/historical_backend_client.py:20-66](), [octobot/community/history_backend/history_backend_factory.py:24-49](), [tests/test_utils/data_bank.py:40-56]()

## Historical Backend Clients

OctoBot utilizes a factory pattern to instantiate different historical backends. These backends are primarily used for large-scale data synchronization within the OctoBot community infrastructure.

### HistoricalBackendClient Interface
All backend clients must inherit from `HistoricalBackendClient` and implement the following core methods:
- `fetch_candles_history`: Retrieves OHLCV data for a specific symbol and timeframe [octobot/community/history_backend/historical_backend_client.py:29-37]().
- `fetch_extended_candles_history`: Batch retrieval for multiple symbols/timeframes [octobot/community/history_backend/historical_backend_client.py:39-47]().
- `insert_candles_history`: Persists new OHLCV rows into the database [octobot/community/history_backend/historical_backend_client.py:57-58]().
- `fetch_candles_history_range`: Returns the min and max timestamps available for a dataset [octobot/community/history_backend/historical_backend_client.py:49-55]().

Sources: [octobot/community/history_backend/historical_backend_client.py:20-66]()

### ClickHouse Backend
The `ClickhouseHistoricalBackendClient` provides high-performance OLAP storage. It uses the `clickhouse_connect` driver to execute optimized SQL queries for time-series data.

- **Implementation**: Uses `AsyncClient` for non-blocking I/O [octobot/community/history_backend/clickhouse_historical_backend_client.py:49-58]().
- **Data Deduplication**: Implements `history_backend_util.deduplicate` to ensure data integrity when merging overlapping datasets [octobot/community/history_backend/clickhouse_historical_backend_client.py:91-91]().
- **Query Structure**: Fetches data from the `ohlcv_history` table using `toDateTime` conversions for timestamp filtering [octobot/community/history_backend/clickhouse_historical_backend_client.py:76-89]().

Sources: [octobot/community/history_backend/clickhouse_historical_backend_client.py:46-92]()

### Apache Iceberg Backend
The `IcebergHistoricalBackendClient` is designed for massive datasets stored in data lakes (S3/HDFS). 

- **Batching**: Includes an `enable_async_batch_inserts` mode to prevent concurrent write conflicts, which are common in table-format architectures [octobot/community/history_backend/iceberg_historical_backend_client.py:136-140]().
- **Concurrency Control**: Uses `asyncio.Lock` for `_fetching_candles_history_range` and `_inserting_pending_data` to maintain state consistency [octobot/community/history_backend/iceberg_historical_backend_client.py:144-145]().
- **Performance**: Utilizes a `ThreadPoolExecutor` (limited to 4 workers) to handle blocking `pyiceberg` calls without stalling the main event loop [octobot/community/history_backend/iceberg_historical_backend_client.py:114-114](), [octobot/community/history_backend/iceberg_historical_backend_client.py:160-164]().
- **Dependency Management**: Includes fallback mocks for `pyarrow` and `pyiceberg` to allow the bot to run on environments where these heavy libraries are unavailable (e.g., Raspberry Pi) [octobot/community/history_backend/iceberg_historical_backend_client.py:30-41](), [octobot/community/history_backend/iceberg_historical_backend_client.py:43-96]().

Sources: [octobot/community/history_backend/iceberg_historical_backend_client.py:134-164](), [octobot/community/history_backend/iceberg_historical_backend_client.py:114-118]()

## Data Formats and Storage

### SQLite-based Local Storage
For local backtesting and unit testing, OctoBot stores data in SQLite files (often with a `.data` extension). The `ExchangeDataImporter` is used to read these files [tests/test_utils/data_bank.py:46-46]().

| Column | Type | Description |
| :--- | :--- | :--- |
| `timestamp` | REAL | UTC timestamp (PriceIndexes.IND_PRICE_TIME) |
| `open` | REAL | Opening price (PriceIndexes.IND_PRICE_OPEN) |
| `high` | REAL | Highest price (PriceIndexes.IND_PRICE_HIGH) |
| `low` | REAL | Lowest price (PriceIndexes.IND_PRICE_LOW) |
| `close` | REAL | Closing price (PriceIndexes.IND_PRICE_CLOSE) |
| `volume` | REAL | Trading volume (PriceIndexes.IND_PRICE_VOL) |

Sources: [octobot/community/history_backend/clickhouse_historical_backend_client.py:78-79](), [additional_tests/historical_backend_tests/test_iceberg_candles.py:72-80](), [tests/test_utils/data_bank.py:70-74]()

## Implementation Details

### Factory Pattern
The `history_backend_factory.py` provides an asynchronous context manager `history_backend_client` to safely open and close connections to the configured backend.

**Backend Selection Logic**
```python
def _create_client(
    backend_type: octobot.enums.CommunityHistoricalBackendType = octobot.enums.CommunityHistoricalBackendType.DEFAULT,
    **kwargs
):
    if backend_type is octobot.enums.CommunityHistoricalBackendType.Iceberg:
        return iceberg_historical_backend_client.IcebergHistoricalBackendClient(**kwargs)
    if backend_type is octobot.enums.CommunityHistoricalBackendType.Clickhouse:
        return clickhouse_historical_backend_client.ClickhouseHistoricalBackendClient(**kwargs)
```
Sources: [octobot/community/history_backend/history_backend_factory.py:24-49]()

### Mapping Code Entities to System Roles

The following diagram maps specific class implementations to their functional roles within the Historical Data Collection subsystem.

**Code Entity Mapping**
```mermaid
classDiagram
    class HistoricalBackendClient {
        <<Abstract>>
        +open()
        +close()
        +fetch_candles_history()
        +insert_candles_history()
    }

    class IcebergHistoricalBackendClient {
        -catalog: pyiceberg.catalog.Catalog
        -executor: ThreadPoolExecutor
        -enable_async_batch_inserts: bool
        +open()
        +insert_candles_history()
    }

    class ClickhouseHistoricalBackendClient {
        -client: AsyncClient
        +open()
        +fetch_candles_history()
    }

    class DataBank {
        -data_importer: ExchangeDataImporter
        +initialize_impl()
        +get_ohlcv_from_timestamps()
    }

    HistoricalBackendClient <|-- IcebergHistoricalBackendClient
    HistoricalBackendClient <|-- ClickhouseHistoricalBackendClient
    history_backend_factory ..> HistoricalBackendClient : creates
    DataBank ..> ExchangeDataImporter : uses
```
Sources: [octobot/community/history_backend/historical_backend_client.py:20-60](), [octobot/community/history_backend/iceberg_historical_backend_client.py:134-160](), [octobot/community/history_backend/clickhouse_historical_backend_client.py:46-55](), [octobot/community/history_backend/history_backend_factory.py:24-38](), [tests/test_utils/data_bank.py:40-58]()

## Backtesting Data Collector UI
While the backend logic handles storage, the user triggers collection via the Web Interface or CLI. 
- The **ExchangeHistoryCollector** is responsible for chunking requests to exchanges to bypass rate limits and maximum result constraints.
- Data is validated using `history_backend_util.deduplicate` to ensure that overlapping segments from multiple fetch calls do not result in duplicate database entries. This function uses a signature-based approach to preserve order while removing duplicates [octobot/community/history_backend/util.py:12-20]().

### Testing Utilities: DataBank
The `DataBank` class is a crucial component for technical analysis testing. It loads historical data from files and simulates market moves (e.g., `sudden_dump_mode`, `sudden_pump_mode`) to verify evaluator reactions [tests/test_utils/data_bank.py:117-125]().

- **Initialization**: Loads data via `ExchangeDataImporter` [tests/test_utils/data_bank.py:59-69]().
- **Simulation**: Can increment data candle by candle using `increment_data_for_default_symbol` [tests/test_utils/data_bank.py:89-93]().

Sources: [octobot/community/history_backend/util.py:12-20](), [octobot/community/history_backend/clickhouse_historical_backend_client.py:91-91](), [tests/test_utils/data_bank.py:40-125]()

---

# Page: Tentacles System

# Tentacles System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD](BUILD)
- [octobot/__init__.py](octobot/__init__.py)
- [packages/evaluators/tests/conftest.py](packages/evaluators/tests/conftest.py)
- [packages/tentacles_manager/octobot_tentacles_manager/api/creator.py](packages/tentacles_manager/octobot_tentacles_manager/api/creator.py)
- [packages/tentacles_manager/octobot_tentacles_manager/api/inspector.py](packages/tentacles_manager/octobot_tentacles_manager/api/inspector.py)
- [packages/tentacles_manager/octobot_tentacles_manager/api/installer.py](packages/tentacles_manager/octobot_tentacles_manager/api/installer.py)
- [packages/tentacles_manager/octobot_tentacles_manager/cli.py](packages/tentacles_manager/octobot_tentacles_manager/cli.py)
- [packages/tentacles_manager/octobot_tentacles_manager/constants.py](packages/tentacles_manager/octobot_tentacles_manager/constants.py)
- [packages/tentacles_manager/octobot_tentacles_manager/util/__init__.py](packages/tentacles_manager/octobot_tentacles_manager/util/__init__.py)
- [packages/tentacles_manager/octobot_tentacles_manager/util/tentacle_fetching.py](packages/tentacles_manager/octobot_tentacles_manager/util/tentacle_fetching.py)
- [packages/tentacles_manager/tests/api/test_installer.py](packages/tentacles_manager/tests/api/test_installer.py)
- [packages/tentacles_manager/tests/configuration/test_tentacle_configuration.py](packages/tentacles_manager/tests/configuration/test_tentacle_configuration.py)
- [packages/tentacles_manager/tests/conftest.py](packages/tentacles_manager/tests/conftest.py)
- [tests/unit_tests/community/test_community_tentacles_package.py](tests/unit_tests/community/test_community_tentacles_package.py)
- [tests/unit_tests/community/test_tentacles_packages.py](tests/unit_tests/community/test_tentacles_packages.py)
- [tests/unit_tests/test_configuration_manager.py](tests/unit_tests/test_configuration_manager.py)
- [tests/unit_tests/test_octobot_version.py](tests/unit_tests/test_octobot_version.py)
- [tests/unit_tests/updater/test_updater.py](tests/unit_tests/updater/test_updater.py)

</details>



The **Tentacles System** is OctoBot's modular plugin architecture. It allows the core engine to remain lightweight while offloading specific logic—such as exchange connectors, trading strategies, technical indicators, and user interfaces—to independent, versioned packages called "Tentacles." This system enables OctoBot to be highly customizable and easily updatable without modifying the core codebase.

### Architecture Overview

Tentacles are organized into functional categories and managed by a dedicated subsystem that handles their lifecycle, including installation, synchronization with profiles, and version enforcement. In the codebase, these are structured under the `tentacles/` directory [packages/tentacles_manager/octobot_tentacles_manager/constants.py:102](). The `octobot_tentacles_manager` package provides the underlying logic for managing this architecture [packages/tentacles_manager/octobot_tentacles_manager/constants.py:20-40]().

#### System Interaction Diagram
This diagram illustrates how the core OctoBot CLI and API components interact with the `octobot_tentacles_manager` package to maintain the plugin state.

```mermaid
graph TD
    subgraph "CLI & API Space [octobot/cli.py]"
        CLI["cli.py: main"]
        CMD["commands.py: call_tentacles_manager"]
    end

    subgraph "Manager API [octobot_tentacles_manager/]"
        T_CLI["cli.py: handle_tentacles_manager_command"]
        API_INST["api/installer.py: install_all_tentacles"]
        INSP["api/inspector.py: get_installed_tentacles_modules"]
    end

    subgraph "Configuration [octobot_commons/]"
        T_CONF["configuration.py: Configuration"]
    end

    CLI -->|"calls"| CMD
    CMD -->|"calls"| T_CLI
    T_CLI -->|"executes"| API_INST
    API_INST -->|"updates"| T_CONF
    INSP -->|"reads"| T_CONF
```
**Sources:** [BUILD:125-134](), [packages/tentacles_manager/octobot_tentacles_manager/cli.py:40-60](), [packages/tentacles_manager/octobot_tentacles_manager/api/installer.py:41-44](), [packages/tentacles_manager/octobot_tentacles_manager/api/inspector.py:34-35]()

### Tentacle Lifecycle & Management

The lifecycle of a tentacle is managed by the `TentaclesManager`. OctoBot ensures that tentacles are compatible with the current bot version and the active profile.

*   **Installation/Updates:** OctoBot checks for missing or outdated tentacles during startup and can install them from remote URLs (S3, OctoBot Online) or local paths [packages/tentacles_manager/octobot_tentacles_manager/api/installer.py:27-28](). The default tentacles URL is defined in `octobot_tentacles_manager.constants.DEFAULT_TENTACLES_URL` [packages/tentacles_manager/octobot_tentacles_manager/constants.py:25]().
*   **Signature Verification:** To ensure security, tentacles fetched from remote sources are verified against the official Drakkar-Software public key. This is a mandatory step for production environments unless explicitly disabled in test configurations [packages/tentacles_manager/tests/conftest.py:32-44]().
*   **Version Enforcement:** Tentacles are checked against the current OctoBot version (e.g., `3.0.0-beta1`) to prevent runtime errors caused by API mismatches [octobot/__init__.py:19-20](). The `check_tentacle_version` function in `inspector.py` performs this check [packages/tentacles_manager/octobot_tentacles_manager/api/inspector.py:79-94]().
*   **Repair Mechanism:** If the "tentacles architecture" is found to be invalid or out of date, the `repair_installation` function restores the directory structure and missing `__init__.py` files [packages/tentacles_manager/octobot_tentacles_manager/api/installer.py:68-77]().

For a deep dive into the manager and the CLI tools for creating tentacles, see **[Tentacles Manager & Lifecycle](#7.1)**.

### Profiles and Configuration

Tentacles are grouped and configured via **Profiles**. A profile defines which tentacles are active and what their specific parameters are.

*   **Bundling:** Profiles bundle exchange, strategy, and evaluator configurations into a single distributable unit.
*   **Synchronization:** Profiles can be imported and converted into local directory structures [packages/tentacles_manager/octobot_tentacles_manager/constants.py:84-85]().
*   **Tentacle Activation:** The configuration tracks which installed tentacles are currently enabled based on the active profile using keys like `TENTACLE_ACTIVATION_KEY` [packages/tentacles_manager/tests/api/test_installer.py:111-114]().

For details on how profiles manage tentacle sets, see **[Profiles](#7.2)**.

### Tentacle Categories

Tentacles are categorized by their directory structure within the `tentacles/` folder. This categorization allows the `TentaclesManager` to load specific logic for different bot functions [packages/tentacles_manager/octobot_tentacles_manager/constants.py:171-200]():

| Category | Purpose | Path Constant |
| :--- | :--- | :--- |
| **Evaluator** | Signal generation: Technical Analysis (TA), Social analysis, and Strategies. | `TENTACLES_EVALUATOR_PATH` [packages/tentacles_manager/octobot_tentacles_manager/constants.py:107]() |
| **Trading** | Execution logic: Trading Modes, and Exchange connectors. | `TENTACLES_TRADING_PATH` [packages/tentacles_manager/octobot_tentacles_manager/constants.py:115]() |
| **Services** | External integrations: Interfaces (Web/Telegram), and data feeds. | `TENTACLES_SERVICES_PATH` [packages/tentacles_manager/octobot_tentacles_manager/constants.py:112]() |
| **Automation** | Event-driven actions: Triggers, Conditions, and Actions. | `TENTACLES_AUTOMATION_PATH` [packages/tentacles_manager/octobot_tentacles_manager/constants.py:105]() |
| **Agent** | Specialized AI roles: Research sub-agents and LLM teams. | `TENTACLES_AGENTS_PATH` [packages/tentacles_manager/octobot_tentacles_manager/constants.py:104]() |
| **Backtesting** | Historical data handling: Collectors, Converters, and Importers. | `TENTACLES_BACKTESTING_PATH` [packages/tentacles_manager/octobot_tentacles_manager/constants.py:106]() |
| **Meta** | Cross-functional metadata, DSL keywords, and operators. | `TENTACLES_META_PATH` [packages/tentacles_manager/octobot_tentacles_manager/constants.py:108]() |

### Build System & Metadata

Each tentacle contains a `metadata.json` file defining its version and requirements [packages/tentacles_manager/octobot_tentacles_manager/constants.py:36](). The system uses these files to build an internal map of available logic and dependencies.

#### Package Creation Flow
The `TentaclePackageExporter` handles the packaging of tentacles into distributable zip files. This process is often triggered via the CLI `tentacles --install` or `--package` commands [packages/tentacles_manager/octobot_tentacles_manager/cli.py:40-60]().

```mermaid
graph LR
    subgraph "Development [tentacles/]"
        SRC["Source Code [.py / .pxd]"]
        META["metadata.json"]
    end

    subgraph "Packaging [octobot_tentacles_manager/]"
        ZIP["api/creator.py: create_tentacles_package"]
        SIGN["util/signature_verification.py"]
    end

    subgraph "Distribution [S3 / OctoBot Online]"
        PKG["any_platform.zip"]
    end

    SRC --> ZIP
    META --> ZIP
    ZIP --> SIGN
    SIGN --> PKG
```
**Sources:** [packages/tentacles_manager/octobot_tentacles_manager/api/creator.py:1-20](), [packages/tentacles_manager/octobot_tentacles_manager/cli.py:40-60](), [packages/tentacles_manager/octobot_tentacles_manager/constants.py:36-50]()

---

# Page: Tentacles Manager & Lifecycle

# Tentacles Manager & Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD](BUILD)
- [octobot/__init__.py](octobot/__init__.py)
- [packages/commons/octobot_commons/cryptography/__init__.py](packages/commons/octobot_commons/cryptography/__init__.py)
- [packages/commons/octobot_commons/cryptography/signing.py](packages/commons/octobot_commons/cryptography/signing.py)
- [packages/commons/tests/cryptography/test_signing.py](packages/commons/tests/cryptography/test_signing.py)
- [packages/evaluators/tests/conftest.py](packages/evaluators/tests/conftest.py)
- [packages/tentacles_manager/octobot_tentacles_manager/api/creator.py](packages/tentacles_manager/octobot_tentacles_manager/api/creator.py)
- [packages/tentacles_manager/octobot_tentacles_manager/api/inspector.py](packages/tentacles_manager/octobot_tentacles_manager/api/inspector.py)
- [packages/tentacles_manager/octobot_tentacles_manager/api/installer.py](packages/tentacles_manager/octobot_tentacles_manager/api/installer.py)
- [packages/tentacles_manager/octobot_tentacles_manager/cli.py](packages/tentacles_manager/octobot_tentacles_manager/cli.py)
- [packages/tentacles_manager/octobot_tentacles_manager/constants.py](packages/tentacles_manager/octobot_tentacles_manager/constants.py)
- [packages/tentacles_manager/octobot_tentacles_manager/util/__init__.py](packages/tentacles_manager/octobot_tentacles_manager/util/__init__.py)
- [packages/tentacles_manager/octobot_tentacles_manager/util/signature_verification.py](packages/tentacles_manager/octobot_tentacles_manager/util/signature_verification.py)
- [packages/tentacles_manager/octobot_tentacles_manager/util/tentacle_fetching.py](packages/tentacles_manager/octobot_tentacles_manager/util/tentacle_fetching.py)
- [packages/tentacles_manager/tests/api/test_installer.py](packages/tentacles_manager/tests/api/test_installer.py)
- [packages/tentacles_manager/tests/configuration/test_tentacle_configuration.py](packages/tentacles_manager/tests/configuration/test_tentacle_configuration.py)
- [packages/tentacles_manager/tests/conftest.py](packages/tentacles_manager/tests/conftest.py)
- [packages/tentacles_manager/tests/util/test_signature_verification.py](packages/tentacles_manager/tests/util/test_signature_verification.py)
- [tests/unit_tests/community/test_community_tentacles_package.py](tests/unit_tests/community/test_community_tentacles_package.py)
- [tests/unit_tests/community/test_tentacles_packages.py](tests/unit_tests/community/test_tentacles_packages.py)
- [tests/unit_tests/test_configuration_manager.py](tests/unit_tests/test_configuration_manager.py)
- [tests/unit_tests/test_octobot_version.py](tests/unit_tests/test_octobot_version.py)
- [tests/unit_tests/updater/test_updater.py](tests/unit_tests/updater/test_updater.py)

</details>



The **Tentacles Manager** is OctoBot's plugin management system. It handles the complete lifecycle of "Tentacles" (modules providing specific logic for strategies, evaluators, exchanges, etc.), including fetching from remote repositories, verifying package integrity via digital signatures, installation into the local filesystem, and dynamic import infrastructure generation.

## Tentacle Lifecycle Overview

The lifecycle of a tentacle package involves discovery, verification, extraction, and registration. OctoBot ensures that only compatible and verified tentacles are loaded into the runtime.

### Installation and Update Flow

The installation process can target all tentacles, a specific package, or a single tentacle module.

1.  **Fetching**: Packages are typically downloaded as `.zip` archives from S3 or the official OctoBot online repository [packages/tentacles_manager/octobot_tentacles_manager/constants.py:24-25](). The `DEFAULT_TENTACLES_URL` is constructed using the `OCTOBOT_ONLINE` environment variable and a default version [packages/tentacles_manager/octobot_tentacles_manager/constants.py:24-25]().
2.  **Signature Verification**: The manager looks for a `.signature` file alongside the package. If found, it verifies the archive against the official Drakkar-Software public key [packages/tentacles_manager/octobot_tentacles_manager/util/signature_verification.py:113-135]().
3.  **Extraction**: Validated archives are extracted into a temporary directory (`temp_tentacles`) before being merged into the main `tentacles/` folder [packages/tentacles_manager/octobot_tentacles_manager/constants.py:96-102]().
4.  **Infrastructure Generation**: The manager automatically creates `__init__.py` and `__init__.pxd` files to ensure the new modules are discoverable by Python and Cython [packages/tentacles_manager/octobot_tentacles_manager/constants.py:29-32]().

### Lifecycle Sequence Diagram

The following diagram illustrates the data flow from a remote URL to an installed tentacle module.

**Tentacle Installation Sequence**
```mermaid
sequenceDiagram
    participant CLI as "octobot_tentacles_manager.cli"
    participant Installer as "octobot_tentacles_manager.api.installer"
    participant Fetcher as "octobot_tentacles_manager.util.tentacle_fetching"
    participant Verifier as "octobot_tentacles_manager.util.signature_verification"
    participant S3 as "S3 / Remote URL"

    CLI->>Installer: "install_tentacles(names, url)"
    Installer->>Fetcher: "fetch_and_extract_tentacles(url)"
    Fetcher->>S3: "Download package.zip"
    Fetcher->>S3: "Download package.zip.signature"
    Fetcher->>Verifier: "verify_package(zip_data, signature)"
    Note over Verifier: "Uses DRAKKAR_OFFICIAL_PUBLIC_KEY_PEM"
    Verifier-->>Fetcher: "Verified Data"
    Fetcher->>Installer: "Extracted Path"
    Installer->>Installer: "repair_installation()"
    Note over Installer: "Generates __init__.py files"
    Installer-->>CLI: "Success/Failure"
```
Sources: [packages/tentacles_manager/octobot_tentacles_manager/api/installer.py:27-28](), [packages/tentacles_manager/octobot_tentacles_manager/util/tentacle_fetching.py:31-33](), [packages/tentacles_manager/octobot_tentacles_manager/util/signature_verification.py:100-135]()

---

## Signature Verification

To ensure security, OctoBot uses ECDSA signatures (SECP256R1 curve) to sign and verify tentacle packages [packages/commons/octobot_commons/cryptography/signing.py:32-37]().

-   **Verification Logic**: The `verify_package` function checks if `ALLOW_UNSIGNED_TENTACLES` is set. If not, it downloads the signature and uses `verify_package_signature` to compare the package data against the signature using the hardcoded `DRAKKAR_OFFICIAL_PUBLIC_KEY_PEM` [packages/tentacles_manager/octobot_tentacles_manager/util/signature_verification.py:89-135]().
-   **Signature Retrieval**: Signatures are read from local paths or downloaded from the package URL with a `.signature` extension [packages/tentacles_manager/octobot_tentacles_manager/util/signature_verification.py:110-115]().
-   **Signing**: Developers or CI/CD pipelines can use `sign_package_file` to generate signatures using an ECDSA private key [packages/tentacles_manager/octobot_tentacles_manager/util/signature_verification.py:138-149]().

Sources: [packages/tentacles_manager/octobot_tentacles_manager/util/signature_verification.py:89-149](), [packages/commons/octobot_commons/cryptography/signing.py:32-37](), [packages/tentacles_manager/octobot_tentacles_manager/constants.py:93-94]()

---

## Tentacle Manager API & Inspector

The `inspector` module provides an interface to query installed tentacles and their metadata.

| Function | Description |
| :--- | :--- |
| `get_installed_tentacles_modules()` | Returns a set of all loaded tentacle classes [packages/tentacles_manager/octobot_tentacles_manager/api/inspector.py:32-33](). |
| `get_tentacle_version(klass)` | Retrieves the version string from the tentacle's metadata [packages/tentacles_manager/octobot_tentacles_manager/api/inspector.py:40-41](). |
| `get_tentacle_group(klass)` | Returns the group (e.g., Evaluator, Trading) [packages/tentacles_manager/octobot_tentacles_manager/api/inspector.py:36-37](). |
| `check_tentacle_version(...)` | Validates that a tentacle meets the minimum required version for the current bot [packages/tentacles_manager/octobot_tentacles_manager/api/inspector.py:77-88](). |

### Tentacle Architecture Mapping

The system maps natural language categories to specific filesystem paths and base classes via `_load_tentacle_class`.

**Code Entity Mapping: Tentacle Categories**
```mermaid
graph TD
    subgraph "Filesystem Space"
        T_PATH["tentacles/"]
        T_EV["Evaluator/"]
        T_TR["Trading/"]
        T_SRV["Services/"]
        T_AUT["Automation/"]
    end

    subgraph "Code Entity Space (Classes)"
        C_EV["octobot_evaluators.evaluators.StrategyEvaluator"]
        C_TM["octobot_trading.modes.AbstractTradingMode"]
        C_EX["octobot_trading.exchanges.AbstractExchange"]
        C_AU["octobot.automation.Automation"]
    end

    T_PATH --> T_EV
    T_PATH --> T_TR
    T_PATH --> T_SRV
    T_PATH --> T_AUT

    T_EV -- "Strategies/ loads into" --> C_EV
    T_TR -- "Mode/ loads into" --> C_TM
    T_TR -- "Exchange/ loads into" --> C_EX
    T_AUT -- "loads into" --> C_AU
```
Sources: [packages/tentacles_manager/octobot_tentacles_manager/api/inspector.py:95-137](), [packages/tentacles_manager/octobot_tentacles_manager/constants.py:102-115]()

---

## Import Infrastructure Generation

A critical role of the Tentacles Manager is generating the Python import boilerplate. Since tentacles are installed dynamically, OctoBot cannot rely on static `__init__.py` files.

-   **Metadata Management**: Each tentacle folder contains a `metadata.json` describing its version, requirements, and origin package [packages/tentacles_manager/octobot_tentacles_manager/constants.py:36-48]().
-   **Infrastructure Files**: The manager ensures the existence of `__init__.py` and `__init__.pxd` (for Cython) in the `tentacles/` directory tree to allow standard Python imports [packages/tentacles_manager/octobot_tentacles_manager/constants.py:29-32]().
-   **Dynamic Loading**: The `loaders` and `inspector` modules use these generated structures to discover classes at runtime [packages/tentacles_manager/octobot_tentacles_manager/api/inspector.py:32-33]().

---

## Bot Self-Updater

In addition to tentacle management, OctoBot includes a self-update mechanism for the core software.

-   **Updater Factory**: Creates an appropriate updater based on the installation type (Binary, Python/Git, or Docker) [octobot/updater/updater_factory.py:24-33]().
-   **Python/Git Updater**: Uses `git fetch` and `git checkout` for source installations, or `pip install -U` for package installations [octobot/updater/python_updater.py:74-84]().
-   **Binary Updater**: Downloads the latest release from GitHub, grants execution rights, and swaps the old binary with the new one [octobot/updater/binary_updater.py:58-64]().
-   **Lifecycle Sync**: When the bot updates itself, it also triggers a tentacle update to ensure compatibility with the new version [octobot/updater/updater.py:57-59]().
-   **Version Check**: The `should_be_updated()` method in the `Updater` class compares the current `octobot.VERSION` with the latest available version [tests/unit_tests/updater/test_updater.py:38-45]().

Sources: [octobot/updater/updater_factory.py:24-33](), [octobot/updater/python_updater.py:74-84](), [octobot/updater/binary_updater.py:58-64](), [octobot/updater/updater.py:47-59](), [tests/unit_tests/updater/test_updater.py:38-45](), [octobot/__init__.py:19-20]()

---

## Profile & Community Integration

Tentacles are often synchronized based on the user's community account and active profiles.

-   **Package Synchronization**: `has_tentacles_to_install_and_uninstall_tentacles_if_necessary` checks if the current set of installed tentacles matches the user's saved package URLs and the active profile's requirements [octobot/community/tentacles_packages.py:21-36]().
-   **Automated Cleanup**: Tentacles that are no longer accessible to the user (e.g., expired community extensions) are automatically uninstalled [octobot/community/tentacles_packages.py:28-33]().
-   **Environment Overrides**: Additional tentacles can be specified via the `ADDITIONAL_TENTACLES_PACKAGE_URL` environment variable [octobot/community/tentacles_packages.py:107-109]().
-   **Version Adaptation**: The `adapt_url_to_bot_version` function replaces a `VERSION_PLACEHOLDER` in a tentacle package URL with the bot's `LONG_VERSION` to ensure compatibility [tests/unit_tests/community/test_tentacles_packages.py:22-26](). The `CommunityTentaclesPackage.get_latest_compatible_version()` method finds the newest package version that is compatible with the current bot's version [tests/unit_tests/community/test_community_tentacles_package.py:35-49]().

Sources: [octobot/community/tentacles_packages.py:21-36](), [octobot/community/tentacles_packages.py:107-109](), [tests/unit_tests/community/test_tentacles_packages.py:22-26](), [tests/unit_tests/community/test_community_tentacles_package.py:35-49](), [octobot/__init__.py:20]()

---

# Page: Profiles

# Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD](BUILD)
- [octobot/__init__.py](octobot/__init__.py)
- [octobot/config/profile_schema.json](octobot/config/profile_schema.json)
- [packages/commons/octobot_commons/profiles/profile_data_import.py](packages/commons/octobot_commons/profiles/profile_data_import.py)
- [packages/commons/octobot_commons/profiles/profile_storage.py](packages/commons/octobot_commons/profiles/profile_storage.py)
- [packages/commons/octobot_commons/profiles/profile_types/profile.py](packages/commons/octobot_commons/profiles/profile_types/profile.py)
- [packages/commons/tests/profiles/test_profile.py](packages/commons/tests/profiles/test_profile.py)
- [packages/commons/tests/profiles/test_profile_data_import.py](packages/commons/tests/profiles/test_profile_data_import.py)
- [packages/commons/tests/profiles/test_profile_storage.py](packages/commons/tests/profiles/test_profile_storage.py)
- [packages/tentacles/Services/Interfaces/web_interface/templates/profile.html](packages/tentacles/Services/Interfaces/web_interface/templates/profile.html)
- [packages/tentacles/Services/Interfaces/web_interface/templates/profiles_selector.html](packages/tentacles/Services/Interfaces/web_interface/templates/profiles_selector.html)
- [packages/tentacles/profiles/itm_predictions_market/profile.json](packages/tentacles/profiles/itm_predictions_market/profile.json)
- [packages/tentacles_manager/tests/configuration/test_tentacle_configuration.py](packages/tentacles_manager/tests/configuration/test_tentacle_configuration.py)
- [packages/tentacles_manager/tests/conftest.py](packages/tentacles_manager/tests/conftest.py)
- [tests/unit_tests/community/test_community_tentacles_package.py](tests/unit_tests/community/test_community_tentacles_package.py)
- [tests/unit_tests/community/test_tentacles_packages.py](tests/unit_tests/community/test_tentacles_packages.py)
- [tests/unit_tests/test_configuration_manager.py](tests/unit_tests/test_configuration_manager.py)
- [tests/unit_tests/test_octobot_version.py](tests/unit_tests/test_octobot_version.py)
- [tests/unit_tests/updater/test_updater.py](tests/unit_tests/updater/test_updater.py)

</details>



In OctoBot, a **Profile** is a comprehensive bundle of configurations that defines how the bot operates. It encapsulates exchange settings, selected cryptocurrencies, trading mode parameters, and evaluator (strategy) configurations into a single, portable entity. This allows users to switch between different trading behaviors (e.g., Grid Trading, DCA, or AI-based trading) by simply changing the active profile.

## Profile Architecture and Schema

Profiles are structured JSON objects validated against a strict schema [octobot/config/profile_schema.json:1-197](). This ensures consistency across default profiles and user-created ones.

### Data Structures
The system uses several data classes and management classes to represent profile information:
- `ProfileData`: The primary container for a profile's metadata and configuration [packages/commons/octobot_commons/profiles/profile_data.py:21-28]().
- `Profile`: The logic class responsible for reading, saving, validating, and duplicating profile configurations [packages/commons/octobot_commons/profiles/profile_types/profile.py:28-82]().
- `StrategyData`: Represents strategy-specific metadata, including profitability results and risk levels [packages/node/octobot_node/scheduler/user_actions/user_actions_executor/strategy/strategy_profile_validation.py:103-114]().
- `CategoryData`: Groups strategies into categories like "Crypto Basket" or "AI Trading" [packages/node/octobot_node/scheduler/user_actions/user_actions_executor/strategy/strategy_profile_validation.py:37-43]().

### Profile Schema
Profiles are split into two main sections: `profile` (metadata) and `config` (runtime settings).

| Section | Key Fields | Description |
| :--- | :--- | :--- |
| **Profile Metadata** | `id`, `name`, `risk`, `complexity` | Defines the identity and characteristics of the profile [octobot/config/profile_schema.json:7-30](). |
| **Config: Crypto** | `crypto-currencies` | List of enabled pairs and quote currencies [octobot/config/profile_schema.json:52-82](). |
| **Config: Exchanges** | `exchanges` | Map of enabled exchanges and their types (Spot, Future, etc.) [octobot/config/profile_schema.json:83-102](). |
| **Config: Trader** | `trader`, `trader-simulator` | Settings for live trading and paper trading (starting portfolio, fees) [octobot/config/profile_schema.json:103-161](). |
| **Config: Trading** | `reference-market`, `risk` | Global trading parameters [octobot/config/profile_schema.json:162-186](). |

### Entity Mapping: Profile Configuration
The following diagram illustrates how the JSON schema and constants map to the internal management of profile data.

**Profile Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TradingStrategy"]
        B["ExchangeSettings"]
        C["RiskLevel"]
        D["ProfileIdentity"]
    end

    subgraph "CodeEntitySpace"
        A --> E["StrategyData"]
        B --> F["CONFIG_PROFILE"]
        C --> G["ProfileRisk"]
        D --> H["Profile_Class"]
        
        I["ProfileData"]
        
        I --> E
        I --> F
        H --> I
    end
    
    E["StrategyData (packages/node/octobot_node/scheduler/user_actions/user_actions_executor/strategy/strategy_profile_validation.py)"]
    F["CONFIG_PROFILE (packages/commons/octobot_commons/constants.py)"]
    G["ProfileRisk (packages/commons/octobot_commons/enums.py)"]
    H["Profile_Class (packages/commons/octobot_commons/profiles/profile_types/profile.py)"]
    I["ProfileData (packages/commons/octobot_commons/profiles/profile_data.py)"]
```
**Sources:** [packages/node/octobot_node/scheduler/user_actions/user_actions_executor/strategy/strategy_profile_validation.py:93-118](), [packages/commons/octobot_commons/constants.py:87](), [octobot/config/profile_schema.json:1-197](), [packages/commons/octobot_commons/profiles/profile_types/profile.py:28-60]().

## Profile Types and Defaults

OctoBot provides several "distributions" and default profiles to cater to different trading styles.

### Default Profiles
The bot initializes with a `default` profile specified in the main configuration. 
- **ITM Predictions Market:** A specialized profile for buying in-the-money binary options on prediction markets like Polymarket [packages/tentacles/profiles/itm_predictions_market/profile.json:34-38]().
- **Daily Trading / Grid / DCA:** These are bundled as tentacles and loaded via the `Profile` class [packages/commons/octobot_commons/profiles/profile_types/profile.py:34-40]().

### Custom vs. Community Profiles
- **Custom Profiles:** Created by the user. They are often identified by checking if the name starts with the `[Custom]_` prefix [packages/node/octobot_node/scheduler/user_actions/user_actions_executor/strategy/strategy_profile_validation.py:33-146]().
- **Imported Profiles:** Profiles downloaded from OctoBot Cloud. These are marked as `imported` [octobot/config/profile_schema.json:13-15]() and are often `read_only` to prevent accidental modification of verified strategies [octobot/config/profile_schema.json:31-33]().

## Profile Synchronization and Cloud Integration

Profiles can be synchronized with **OctoBot Cloud** (Community) via the backend integration.

### Storage and Retrieval
1. **Local Storage:** Profiles are stored in the `user/profiles` folder [packages/commons/octobot_commons/constants.py:79]().
2. **Cloud Storage:** When authenticated, the bot synchronizes profile preferences with the community backend using URLs provided by the `IdentifiersProvider` [packages/commons/octobot_commons/profiles/backends/sync_profile_backend.py:21-28]().
3. **Public Data:** The bot fetches public strategies and products from the community backend using `CommunityPublicData` [packages/node/octobot_node/scheduler/user_actions/user_actions_executor/strategy/strategy_profile_validation.py:21-46]().
4. **Data Import:** Profiles can be imported from external data sources using `convert_profile_data_to_profile_directory` [packages/commons/octobot_commons/profiles/profile_data_import.py:46-58](), which handles downloading avatars and setting up tentacle configurations [packages/commons/octobot_commons/profiles/profile_data_import.py:89-103]().

### Synchronization Flow
The following diagram describes the flow of profile data between the local instance and the community backend.

**Profile Synchronization Flow**
```mermaid
sequenceDiagram
    participant UI as "Web_Interface (profile.html)"
    participant P as "Profile (profile.py)"
    participant PS as "ProfileStorage"
    participant SPB as "SyncProfileBackend"
    participant SB as "SupabaseBackend"
    
    UI->>P: "read_config()"
    P->>PS: "load_profiles_if_possible_and_necessary()"
    PS->>SPB: "get_profiles_from_cloud()"
    SPB->>SB: "Authenticated Sync Request"
    SB-->>SPB: "Profile Data"
    SPB-->>PS: "Loaded Profiles"
    PS-->>P: "Active Profile"
    P-->>UI: "Display Profile Configuration"
```
**Sources:** [packages/commons/octobot_commons/profiles/backends/sync_profile_backend.py:21-28](), [packages/commons/octobot_commons/profiles/profile_storage.py:59-65](), [packages/tentacles/Services/Interfaces/web_interface/templates/profile.html:41-57]().

## Implementation Details

### Key Constants
The system relies on several constants for profile management defined in `octobot_commons/constants.py`:
- `USER_PROFILES_FOLDER`: `"user/profiles"` [packages/commons/octobot_commons/constants.py:79]().
- `PROFILE_CONFIG_FILE`: `"profile.json"` [packages/commons/octobot_commons/constants.py:86]().
- `PROFILE_FILE_SCHEMA`: Path to the validation schema [packages/commons/octobot_commons/constants.py:106]().
- `PROFILE_REFRESH_HOURS_INTERVAL`: Default sync interval (24 hours) [packages/commons/octobot_commons/constants.py:110]().

### Risk and Performance
Strategies within profiles include metadata for risk assessment and performance tracking:
- `ProfileRisk`: Enum including `LOW`, `MODERATE`, `HIGH` [packages/commons/octobot_commons/enums.py:111-118]().
- `ResultsData`: Tracks profitability and reference market performance to help users choose profiles [packages/node/octobot_node/scheduler/user_actions/user_actions_executor/strategy/strategy_profile_validation.py:64-90]().

### Profile Management Logic
The `Profile` class in `octobot_commons` handles the heavy lifting of profile lifecycle:
- `validate()`: Uses `octobot_commons.json_util.validate` to check the profile against `profile_schema.json` [packages/commons/tests/profiles/test_profile.py:78-82]().
- `save_config()`: Syncs the profile's configuration with the global bot configuration, managing "fully managed" elements like `trader` and `trading` and "partially managed" elements like `exchanges` [packages/commons/tests/profiles/test_profile.py:29-76]().
- `duplicate()`: Allows creating a new profile based on an existing one via `ProfileStorage.duplicate_profile`, which is useful for customizing read-only community profiles [packages/commons/tests/profiles/test_profile.py:104-118]().

### Profile Configuration Lifecycle
The internal management of profile elements involves filtering and syncing between the global configuration and profile-specific files.

**Profile Configuration Lifecycle**
```mermaid
graph LR
    subgraph "Profile_Class_Methods"
        MD["from_dict()"]
        SC["save_config()"]
        SPM["_filter_fill_elements()"]
        VAL["validate()"]
    end

    subgraph "Constants_and_Files"
        FME["FULLY_MANAGED_ELEMENTS"]
        PME["PARTIALLY_MANAGED_ELEMENTS"]
        PFS["PROFILE_FILE_SCHEMA"]
    end

    MD -- "Populates" --> SC
    SC -- "Uses" --> FME
    SC -- "Calls" --> SPM
    SPM -- "Uses" --> PME
    SC -- "Calls" --> VAL
    VAL -- "Validates_against" --> PFS
```
**Sources:** [packages/commons/octobot_commons/profiles/profile_types/profile.py:34-60](), [packages/commons/tests/profiles/test_profile.py:29-82](), [packages/commons/octobot_commons/profiles/profile_types/profile.py:90-138]().

**Sources:** [packages/node/octobot_node/scheduler/user_actions/user_actions_executor/strategy/strategy_profile_validation.py:64-118](), [packages/commons/octobot_commons/constants.py:79-110](), [packages/commons/octobot_commons/profiles/profile_data_import.py:46-121](), [packages/commons/tests/profiles/test_profile.py:29-171]().

---

# Page: Community & Cloud Integration

# Community & Cloud Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [additional_tests/supabase_backend_tests/.env.template](additional_tests/supabase_backend_tests/.env.template)
- [additional_tests/supabase_backend_tests/__init__.py](additional_tests/supabase_backend_tests/__init__.py)
- [additional_tests/supabase_backend_tests/test_bot_elements.py](additional_tests/supabase_backend_tests/test_bot_elements.py)
- [additional_tests/supabase_backend_tests/test_user_elements.py](additional_tests/supabase_backend_tests/test_user_elements.py)
- [octobot/community/__init__.py](octobot/community/__init__.py)
- [octobot/community/authentication.py](octobot/community/authentication.py)
- [octobot/community/errors.py](octobot/community/errors.py)
- [octobot/community/feeds/__init__.py](octobot/community/feeds/__init__.py)
- [octobot/community/feeds/abstract_feed.py](octobot/community/feeds/abstract_feed.py)
- [octobot/community/feeds/community_mqtt_feed.py](octobot/community/feeds/community_mqtt_feed.py)
- [octobot/community/feeds/community_supabase_feed.py](octobot/community/feeds/community_supabase_feed.py)
- [octobot/community/feeds/community_ws_feed.py](octobot/community/feeds/community_ws_feed.py)
- [octobot/community/feeds/feed_factory.py](octobot/community/feeds/feed_factory.py)
- [octobot/community/graphql_requests.py](octobot/community/graphql_requests.py)
- [octobot/community/identifiers_provider.py](octobot/community/identifiers_provider.py)
- [octobot/community/models/__init__.py](octobot/community/models/__init__.py)
- [octobot/community/models/bot_log.py](octobot/community/models/bot_log.py)
- [octobot/community/models/community_public_data.py](octobot/community/models/community_public_data.py)
- [octobot/community/models/community_user_account.py](octobot/community/models/community_user_account.py)
- [octobot/community/models/executed_product_details.py](octobot/community/models/executed_product_details.py)
- [octobot/community/models/formatters.py](octobot/community/models/formatters.py)
- [octobot/community/models/startup_info.py](octobot/community/models/startup_info.py)
- [octobot/community/models/strategy_data.py](octobot/community/models/strategy_data.py)
- [octobot/community/supabase_backend/__init__.py](octobot/community/supabase_backend/__init__.py)
- [octobot/community/supabase_backend/community_supabase_client.py](octobot/community/supabase_backend/community_supabase_client.py)
- [octobot/community/supabase_backend/configuration_storage.py](octobot/community/supabase_backend/configuration_storage.py)
- [octobot/community/supabase_backend/enums.py](octobot/community/supabase_backend/enums.py)
- [octobot/community/supabase_backend/supabase_client.py](octobot/community/supabase_backend/supabase_client.py)
- [octobot/enums.py](octobot/enums.py)
- [tests/unit_tests/community/test_authentication.py](tests/unit_tests/community/test_authentication.py)
- [tests/unit_tests/community/test_community_mqtt_feed.py](tests/unit_tests/community/test_community_mqtt_feed.py)
- [tests/unit_tests/community/test_community_supabase_client.py](tests/unit_tests/community/test_community_supabase_client.py)
- [tests/unit_tests/community/test_community_supabase_feed.py](tests/unit_tests/community/test_community_supabase_feed.py)
- [tests/unit_tests/community/test_community_ws_feed.py](tests/unit_tests/community/test_community_ws_feed.py)

</details>



OctoBot's Community and Cloud integration enables seamless synchronization between the local bot instance and [OctoBot Cloud](https://www.octobot.cloud). This ecosystem provides centralized management for bot deployments, real-time strategy signal feeds, and community-driven performance metrics.

The integration is primarily managed by the `CommunityAuthentication` [octobot/community/authentication.py:100-123]() class, which handles the lifecycle of cloud-connected features, user sessions, and bot identification.

### System Architecture

The following diagram illustrates the relationship between the local OctoBot instance and the Cloud backend services, mapping high-level concepts to their implementing classes and communication protocols.

**OctoBot Cloud Integration Overview**
```mermaid
graph TD
    subgraph "Local OctoBot Instance"
        CA["CommunityAuthentication"] -- "Instantiates" --> CSC["CommunitySupabaseClient"]
        CA -- "Manages" --> CB["CommunityBot"]
        FF["community_feed_factory"] -- "Creates" --> AF["AbstractFeed"]
        ACS["ASyncConfigurationStorage"] -- "Persists Tokens" --> CA
        WB["WalletBackend"] -- "Syncs" --> SC["sync_client"]
    end

    subgraph "OctoBot Cloud Backend"
        SA["Supabase Auth (GoTrue)"]
        PGAPI["PostgREST API"]
        MQB["MQTT Broker (gmqtt)"]
        SRT["Supabase Realtime"]
    end

    CSC -- "sign_in / refresh_session" --> SA
    CSC -- "table().select().execute()" --> PGAPI
    AF -- "Topic: CONFIGURATION/SIGNAL" --> MQB
    AF -- "Topic: DB Changes" --> SRT
```
Sources: [octobot/community/authentication.py:113-139](), [octobot/community/supabase_backend/community_supabase_client.py:126-152](), [octobot/community/feeds/feed_factory.py:25-30](), [octobot/community/authentication.py:50-51]()

---

### Core Integration Components

The cloud integration is divided into four functional pillars:

#### 1. Authentication & Backend Services
OctoBot utilizes **Supabase** as its primary backend infrastructure. The `CommunityAuthentication` [octobot/community/authentication.py:100]() class manages user sessions, identity verification, and secure communication. It leverages `CommunitySupabaseClient` [octobot/community/supabase_backend/community_supabase_client.py:126]() to interact with Supabase Auth (GoTrue) and PostgREST. A key feature is the `expired_session_retrier` [octobot/community/authentication.py:54-75](), which automatically handles JWT expiration by attempting to refresh the session or re-authenticating using saved details. The `ASyncConfigurationStorage` [octobot/community/authentication.py:118]() is used to persist configuration details.

*   **Key Entity**: `CommunitySupabaseClient` [octobot/community/supabase_backend/community_supabase_client.py:126-129]()
*   **Role**: Manages JWT-based authentication and provides an interface for database operations.
*   **For details, see [Authentication & Supabase Backend](#8.1)**.

#### 2. Real-Time Community Feeds
The bot stays synchronized with cloud events (such as remote configuration changes or strategy signals) through real-time feeds. The system supports multiple protocols, including **MQTT** (via `gmqtt`) and **WebSockets**, instantiated through the `community_feed_factory` [octobot/community/feeds/feed_factory.py:25-30](). The `CommunityMQTTFeed` [octobot/community/feeds/community_mqtt_feed.py:59]() handles subscriptions to topics like `CONFIGURATION` [octobot/community/feeds/community_mqtt_feed.py:149]() to receive remote commands such as email confirmation codes [octobot/community/feeds/community_mqtt_feed.py:167-171]().

*   **Key Entity**: `CommunityMQTTFeed` [octobot/community/feeds/community_mqtt_feed.py:59]()
*   **Role**: Subscribes to specific topics to receive low-latency updates from the cloud.
*   **For details, see [Real-Time Feeds (MQTT & WebSocket)](#8.2)**.

#### 3. Bot Deployment & Data Sync
This component handles the representation of the bot on the cloud dashboard. It synchronizes portfolio state, trade history, and operational status using `CommunityBot` [octobot/community/community_bot.py:108](). Data is synchronized via GraphQL-like queries defined in `graphql_requests.py` [octobot/community/graphql_requests.py:1-176]() such as `upsert_bot_trades_query` [octobot/community/graphql_requests.py:143-150]() and `update_bot_portfolio_query` [octobot/community/graphql_requests.py:153-164](). It uses specific enums like `BotDeploymentStatus` [octobot/community/supabase_backend/enums.py:75]() to track deployment states. Data formatters in `octobot/community/models/formatters.py` [octobot/community/models/formatters.py:1-33]() convert local data structures into the format expected by the cloud backend.

*   **Key Entity**: `CommunityBot` [octobot/community/community_bot.py:108]()
*   **Role**: Formats local trading data into cloud-compatible schemas and uploads them periodically.
*   **For details, see [Bot Deployment & Data Synchronization](#8.3)**.

#### 4. Multi-Instance Sync (octobot_sync)
For users running multiple OctoBot instances, the `octobot_sync` package provides a Starfish-based synchronization layer. It allows sharing bot configurations, accounts, and signals across instances, using EVM wallet-based authentication for identity resolution. The `WalletBackend` [octobot/community/authentication.py:136-138]() manages these interactions by storing credentials in `ASyncConfigurationStorage` [octobot/community/authentication.py:118]().

*   **Key Entity**: `WalletBackend` [octobot/community/authentication.py:136]() and `sync_client` [octobot/community/authentication.py:50]()
*   **Role**: Ensures consistency across distributed OctoBot deployments.
*   **For details, see [Multi-Instance Sync (octobot_sync)](#8.4)**.

---

### Data Mapping: Local to Cloud

The integration relies on strict formatting of local entities into cloud-ready JSON structures using the `formatters.py` module [octobot/community/models/formatters.py:1-33]().

| OctoBot Entity | Cloud Table/Key | Formatter Function |
| :--- | :--- | :--- |
| `Trade` | `trades` | `format_trades` [octobot/community/models/formatters.py:35]() |
| `Order` | `orders` | `format_orders` [octobot/community/models/formatters.py:112]() |
| `Portfolio` | `portfolio` | `format_portfolio` [octobot/community/models/formatters.py:141]() |
| `Position` | `positions` | `format_positions` [octobot/community/models/formatters.py:71]() |

Sources: [octobot/community/models/formatters.py:35](), [octobot/community/models/formatters.py:112](), [octobot/community/models/formatters.py:141](), [octobot/community/models/formatters.py:71]()

### Operational Flow

The cloud interaction flow includes robust error handling for network issues and session expiration via the `retried_failed_supabase_request` decorator [octobot/community/supabase_backend/community_supabase_client.py:74-123]().

**Cloud Data Synchronization Flow**
```mermaid
sequenceDiagram
    participant CB as "CommunityBot"
    participant CA as "CommunityAuthentication"
    participant SB as "CommunitySupabaseClient"
    participant PG as "PostgREST API"

    CB->>CA: update_bot_trades(trades)
    Note over CA: Wrapped by @expired_session_retrier
    CA->>SB: table("trades").upsert(formatted_trades)
    Note over SB: Wrapped by @retried_failed_supabase_request
    SB->>SB: check_session_expiry()
    alt Session Expired
        SB->>SB: refresh_session()
    end
    SB->>PG: POST /rest/v1/trades (PostgREST)
    PG-->>SB: 201 Created
    SB-->>CA: Success
```
Sources: [octobot/community/authentication.py:54-75](), [octobot/community/supabase_backend/community_supabase_client.py:74-123](), [octobot/community/graphql_requests.py:143-150]()

---

# Page: Authentication & Supabase Backend

# Authentication & Supabase Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [additional_tests/supabase_backend_tests/.env.template](additional_tests/supabase_backend_tests/.env.template)
- [additional_tests/supabase_backend_tests/__init__.py](additional_tests/supabase_backend_tests/__init__.py)
- [additional_tests/supabase_backend_tests/test_bot_elements.py](additional_tests/supabase_backend_tests/test_bot_elements.py)
- [additional_tests/supabase_backend_tests/test_user_elements.py](additional_tests/supabase_backend_tests/test_user_elements.py)
- [octobot/community/__init__.py](octobot/community/__init__.py)
- [octobot/community/authentication.py](octobot/community/authentication.py)
- [octobot/community/community_analysis.py](octobot/community/community_analysis.py)
- [octobot/community/errors.py](octobot/community/errors.py)
- [octobot/community/feeds/__init__.py](octobot/community/feeds/__init__.py)
- [octobot/community/feeds/abstract_feed.py](octobot/community/feeds/abstract_feed.py)
- [octobot/community/feeds/community_mqtt_feed.py](octobot/community/feeds/community_mqtt_feed.py)
- [octobot/community/feeds/community_supabase_feed.py](octobot/community/feeds/community_supabase_feed.py)
- [octobot/community/feeds/community_ws_feed.py](octobot/community/feeds/community_ws_feed.py)
- [octobot/community/feeds/feed_factory.py](octobot/community/feeds/feed_factory.py)
- [octobot/community/graphql_requests.py](octobot/community/graphql_requests.py)
- [octobot/community/identifiers_provider.py](octobot/community/identifiers_provider.py)
- [octobot/community/models/__init__.py](octobot/community/models/__init__.py)
- [octobot/community/models/bot_log.py](octobot/community/models/bot_log.py)
- [octobot/community/models/community_public_data.py](octobot/community/models/community_public_data.py)
- [octobot/community/models/community_user_account.py](octobot/community/models/community_user_account.py)
- [octobot/community/models/executed_product_details.py](octobot/community/models/executed_product_details.py)
- [octobot/community/models/formatters.py](octobot/community/models/formatters.py)
- [octobot/community/models/startup_info.py](octobot/community/models/startup_info.py)
- [octobot/community/models/strategy_data.py](octobot/community/models/strategy_data.py)
- [octobot/community/supabase_backend/__init__.py](octobot/community/supabase_backend/__init__.py)
- [octobot/community/supabase_backend/community_supabase_client.py](octobot/community/supabase_backend/community_supabase_client.py)
- [octobot/community/supabase_backend/configuration_storage.py](octobot/community/supabase_backend/configuration_storage.py)
- [octobot/community/supabase_backend/enums.py](octobot/community/supabase_backend/enums.py)
- [octobot/community/supabase_backend/supabase_client.py](octobot/community/supabase_backend/supabase_client.py)
- [octobot/enums.py](octobot/enums.py)
- [tests/unit_tests/community/__init__.py](tests/unit_tests/community/__init__.py)
- [tests/unit_tests/community/test_authentication.py](tests/unit_tests/community/test_authentication.py)
- [tests/unit_tests/community/test_community_data.py](tests/unit_tests/community/test_community_data.py)
- [tests/unit_tests/community/test_community_mqtt_feed.py](tests/unit_tests/community/test_community_mqtt_feed.py)
- [tests/unit_tests/community/test_community_supabase_client.py](tests/unit_tests/community/test_community_supabase_client.py)
- [tests/unit_tests/community/test_community_supabase_feed.py](tests/unit_tests/community/test_community_supabase_feed.py)
- [tests/unit_tests/community/test_community_ws_feed.py](tests/unit_tests/community/test_community_ws_feed.py)

</details>



The Authentication and Supabase Backend system provides the infrastructure for OctoBot to interact with OctoBot Cloud (octobot.cloud). This system manages user identity, session persistence, and data synchronization between the local bot instance and the centralized Supabase backend.

## Community Authentication Architecture

The `CommunityAuthentication` class serves as the central manager for user identity and backend communication. It extends the base `Authenticator` and integrates with Supabase Auth (GoTrue) for session management and PostgREST for database operations [octobot/community/authentication.py:100-111]().

### Authentication Flow and Session Management
Authentication is handled via `CommunitySupabaseClient`, which wraps the Supabase Python SDK. It supports standard email/password login and OTP-based authentication [octobot/community/supabase_backend/community_supabase_client.py:153-165]().

Key features include:
- **Token Refresh**: The `expired_session_retrier` decorator automatically catches JWT expiration errors and attempts to refresh the session using `refresh_session()`. If the refresh token fails, it attempts `auto_reauthenticate` before forcing a logout [octobot/community/authentication.py:54-75]().
- **Persistence**: Authentication details and tokens are stored via `ASyncConfigurationStorage`, which integrates with OctoBot's configuration system [octobot/community/authentication.py:118]().
- **Bot Selection**: Users can manage multiple bots; the system tracks selected bot data in `CommunityUserAccount` to contextually sync trades and portfolios [octobot/community/authentication.py:120-122]().
- **Wallet Integration**: The system includes a `WalletBackend` for managing sync storage related to decentralized identities and EVM-based authentication [octobot/community/authentication.py:136-139]().

### Authentication Component Relationship
The following diagram illustrates how authentication entities interact to provide a secure session.

**Diagram: Authentication and Session Data Flow**
```mermaid
graph TD
    subgraph "Local Bot Entity Space"
        CA["CommunityAuthentication [octobot/community/authentication.py]"]
        CSC["CommunitySupabaseClient [octobot/community/supabase_backend/community_supabase_client.py]"]
        ACS["ASyncConfigurationStorage [octobot/community/supabase_backend/configuration_storage.py]"]
        CUA["CommunityUserAccount [octobot/community/models/community_user_account.py]"]
        WB["WalletBackend [octobot/community/wallet_backend.py]"]
    end

    subgraph "Supabase Backend (Cloud)"
        SAuth["Supabase Auth (GoTrue)"]
        PostgREST["PostgREST (API)"]
    end

    CA -->|Initializes| CSC
    CA -->|Stores Tokens| ACS
    CA -->|Populates| CUA
    CA -->|Manages| WB
    CSC -->|sign_in_with_password()| SAuth
    CSC -->|JWT Bearer Token| PostgREST
    
    style CA stroke-width:2px
    style CSC stroke-width:2px
```
Sources: [octobot/community/authentication.py:113-139](), [octobot/community/supabase_backend/community_supabase_client.py:126-152](), [octobot/community/models/community_user_account.py]()

## Supabase Backend Client

The `CommunitySupabaseClient` is a specialized asynchronous client designed to handle the specific table structures and error conditions of the OctoBot Cloud ecosystem. It inherits from `AuthenticatedAsyncSupabaseClient` [octobot/community/supabase_backend/community_supabase_client.py:126]().

### Key Capabilities
- **Error Translation**: Converts Supabase/PostgREST error codes into OctoBot-specific exceptions (e.g., `EmailValidationRequiredError`) using `error_translator.translate_error_code` [octobot/community/supabase_backend/community_supabase_client.py:160-164]().
- **Request Retries**: The `retried_failed_supabase_request` decorator handles transient network failures (Cloudflare 502/500/409 errors) with a configurable retry limit and delay [octobot/community/supabase_backend/community_supabase_client.py:74-123]().
- **Data Formatting**: Integrates with `formatters.py` to ensure local trading data (trades, positions, portfolios) matches the backend schema before transmission [octobot/community/models/formatters.py:35-68]().

### Database Table Operations
The client interacts with several core tables defined in `backend_enums.py`:

| Table / Entity | Enum Reference | Description |
| :--- | :--- | :--- |
| **Bots** | `BotKeys` | Stores bot metadata, configuration IDs, and status [octobot/community/supabase_backend/enums.py:20-32](). |
| **Deployments** | `BotDeploymentKeys` | Manages the hosting state (self-hosted vs. cloud) [octobot/community/supabase_backend/enums.py:41-60](). |
| **Trades** | `TradeKeys` | Records executed trades for synchronization and analysis [octobot/community/supabase_backend/enums.py:195-208](). |
| **Positions** | `PositionKeys` | Tracks open futures positions [octobot/community/supabase_backend/enums.py:226-240](). |
| **Products** | `ProductKeys` | Stores strategy/product metadata and visibility [octobot/community/supabase_backend/enums.py:176-193](). |

Sources: [octobot/community/supabase_backend/community_supabase_client.py:126-152](), [octobot/community/supabase_backend/enums.py:1-240]()

## Data Synchronization Flow

OctoBot synchronizes operational data to the backend to enable features like the Cloud Dashboard and performance tracking.

**Diagram: Local to Cloud Synchronization**
```mermaid
graph TD
    subgraph "Trading Engine"
        TM["Trader"]
        PM["Portfolio"]
    end

    subgraph "Community Layer"
        CB["CommunityBot [octobot/community/community_bot.py]"]
        FMT["formatters.py [octobot/community/models/formatters.py]"]
        CSC["CommunitySupabaseClient [octobot/community/supabase_backend/community_supabase_client.py]"]
        GQL["graphql_requests.py [octobot/community/graphql_requests.py]"]
    end

    TM -->|New Trade Data| CB
    PM -->|Portfolio Snapshot| CB
    CB -->|Calls format_trades()| FMT
    FMT -->|Formatted Trade/Portfolio Data (dict)| CSC
    CSC -->|Calls upsert_bot_trades_query() or upsert_historical_bot_portfolio_query()| GQL
    GQL -->|GraphQL Mutation| SupabaseDB["Supabase Database"]

    style CB stroke-width:2px
    style FMT stroke-width:2px
    style GQL stroke-width:2px
```
Sources: [octobot/community/models/formatters.py:35-110](), [octobot/community/authentication.py:120-122](), [octobot/community/graphql_requests.py:130-175]()

### Implementation Details
- **Trade Sync**: Uses `format_trades` to prepare data before uploading. It maps local exchange IDs and timestamps to the Supabase `TradeKeys` schema [octobot/community/models/formatters.py:35-68]().
- **Portfolio Sync**: Sends snapshots including `current_value`, `initial_value`, and historical equity curves via `upsert_historical_bot_portfolio_query` [octobot/community/graphql_requests.py:167-175]().
- **Configuration Storage**: The `ASyncConfigurationStorage` class ensures session persistence across restarts by storing the `supabase.auth.token` in the local configuration storage [octobot/community/authentication.py:118]().
- **Realtime Subscriptions**: The system utilizes `CommunityMQTTFeed` to receive remote configuration actions (like email confirmation codes) from the backend via specific configuration topics [octobot/community/feeds/community_mqtt_feed.py:156-175]().

Sources: [octobot/community/models/formatters.py:35-68](), [octobot/community/graphql_requests.py:167-175](), [octobot/community/authentication.py:118](), [octobot/community/feeds/community_mqtt_feed.py:156-175]()

## Community Analysis & Metrics

The system tracks aggregate data to provide insights into the OctoBot ecosystem.

- **Startup Info**: Fetches subscribed products and forced profile URLs during initialization via `select_startup_info_query` [octobot/community/graphql_requests.py:50-62]().
- **Profitability Tracking**: Profitability data is formatted and pushed to the backend to populate global leaderboards using `update_bot_config_and_stats_query` [octobot/community/graphql_requests.py:117-128]().
- **Strategy Metadata**: The `StrategyData` class manages the presentation of cloud-synced strategies, including risk levels, author info, and logo URLs [octobot/community/models/strategy_data.py:38-92]().
- **Category Data**: Categories for strategies are managed via `CategoryData`, which handles translations and auto-update flags for specific slugs like `coingecko-index` [octobot/community/models/strategy_data.py:38-62]().

Sources: [octobot/community/authentication.py:120-122](), [octobot/community/models/strategy_data.py:38-92](), [octobot/community/graphql_requests.py:18-47]()

---

# Page: Real-Time Feeds (MQTT & WebSocket)

# Real-Time Feeds (MQTT & WebSocket)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [octobot/community/__init__.py](octobot/community/__init__.py)
- [octobot/community/authentication.py](octobot/community/authentication.py)
- [octobot/community/errors.py](octobot/community/errors.py)
- [octobot/community/feeds/__init__.py](octobot/community/feeds/__init__.py)
- [octobot/community/feeds/abstract_feed.py](octobot/community/feeds/abstract_feed.py)
- [octobot/community/feeds/community_mqtt_feed.py](octobot/community/feeds/community_mqtt_feed.py)
- [octobot/community/feeds/community_supabase_feed.py](octobot/community/feeds/community_supabase_feed.py)
- [octobot/community/feeds/community_ws_feed.py](octobot/community/feeds/community_ws_feed.py)
- [octobot/community/feeds/feed_factory.py](octobot/community/feeds/feed_factory.py)
- [octobot/community/graphql_requests.py](octobot/community/graphql_requests.py)
- [octobot/enums.py](octobot/enums.py)
- [tests/unit_tests/community/test_authentication.py](tests/unit_tests/community/test_authentication.py)
- [tests/unit_tests/community/test_community_mqtt_feed.py](tests/unit_tests/community/test_community_mqtt_feed.py)
- [tests/unit_tests/community/test_community_supabase_feed.py](tests/unit_tests/community/test_community_supabase_feed.py)
- [tests/unit_tests/community/test_community_ws_feed.py](tests/unit_tests/community/test_community_ws_feed.py)

</details>



The Real-Time Feeds system in OctoBot provides the communication infrastructure between the bot and the OctoBot Cloud (octobot.cloud). This system is responsible for receiving external signals (e.g., TradingView alerts, strategy updates) and managing remote configuration commands. It abstracts the underlying transport layer, allowing OctoBot to switch between MQTT, WebSockets, or Supabase Realtime based on availability and configuration.

## Feed Architecture

The feed system is built on a provider-consumer model where the `CommunityAuthentication` class acts as the manager for real-time connectivity [octobot/community/authentication.py:122-125](). The actual communication logic is encapsulated in "Feed" classes that inherit from a common base.

### Feed Factory and Initialization
The `community_feed_factory` is responsible for instantiating the appropriate feed implementation based on the `CommunityFeedType` enum [octobot/community/feeds/feed_factory.py:23-31]().

- **MQTT Feed (`CommunityMQTTFeed`)**: High-performance feed using the `gmqtt` library [octobot/community/feeds/community_mqtt_feed.py:59]().
- **WebSocket Feed (`CommunityWSFeed`)**: Standard WebSocket connection using the `websockets` library [octobot/community/feeds/community_ws_feed.py:45]().
- **Supabase Feed (`CommunitySupabaseFeed`)**: Leverages Supabase Realtime for database-level event subscriptions [octobot/community/feeds/community_supabase_feed.py:31]().
- **Abstract Feed (`AbstractFeed`)**: Defines the interface for all feed types, including methods for starting, stopping, and registering callbacks [octobot/community/feeds/abstract_feed.py:23-66]().

### Data Flow Diagram
The following diagram illustrates how external messages flow from the Cloud infrastructure into the OctoBot internal logic.

**Feed Message Processing Flow**
```mermaid
graph TD
    subgraph "Cloud_Infrastructure"
        Broker["MQTT_Broker_/_WS_Server"]
        DB["Supabase_Realtime_DB"]
    end

    subgraph "OctoBot_Community_Layer"
        Feed["CommunityMQTTFeed_/_CommunityWSFeed_/_CommunitySupabaseFeed"]
        Auth["CommunityAuthentication"]
        Factory["community_feed_factory"]
    end

    subgraph "OctoBot_Core"
        Signals["Signal_Receiver"]
        Config["Configuration_Action_Handler"]
    end

    Broker -- "Encrypted_Message" --> Feed
    DB -- "INSERT_Event" --> Feed
    Feed -- "_on_message()_/_consume()_/_process_message()" --> Feed
    Feed -- "JSON_Parsing_&_Version_Check" --> Feed
    Feed -- "Dispatch_to_Callbacks" --> Signals
    Feed -- "Dispatch_to_Callbacks" --> Config
    
    Auth -- "Initialize" --> Factory
    Factory -- "Create_Instance" --> Feed
```
Sources: [octobot/community/feeds/community_mqtt_feed.py:156-200](), [octobot/community/feeds/community_ws_feed.py:112-123](), [octobot/community/feeds/community_supabase_feed.py:66-80](), [octobot/community/feeds/feed_factory.py:23-31]()

---

## MQTT Feed Implementation

The `CommunityMQTTFeed` uses the `gmqtt` library to handle asynchronous MQTT v3.1.1 communications [octobot/community/feeds/community_mqtt_feed.py:59-60]().

### Topic Structure
Topics are structured using a hierarchy to ensure messages reach the correct bot instance.
- **Configuration Channel**: Subscribes to topics built using the device UUID [octobot/community/feeds/community_mqtt_feed.py:145-154]().
- **Signal Channel**: Subscribes to signal topics [octobot/community/feeds/community_mqtt_feed.py:214-222]().

### Reconnection Strategy
The MQTT client implements robust reconnection logic:
1. **Initial Connection**: Uses the bot's device UUID as the username for authentication [octobot/community/feeds/community_mqtt_feed.py:246-248]().
2. **Reconnection Delay**: If a connection fails, the bot uses `RECONNECT_DELAY` (15s) and `RECONNECT_ENSURE_DELAY` (1s) [octobot/community/feeds/community_mqtt_feed.py:62-63]().
3. **Session Management**: Tracks `_connected_at_least_once` to manage subscription states during reconnection [octobot/community/feeds/community_mqtt_feed.py:93]().

Sources: [octobot/community/feeds/community_mqtt_feed.py:59-96](), [octobot/community/feeds/community_mqtt_feed.py:139-155]()

---

## WebSocket & Supabase Feeds

### WebSocket Feed (`CommunityWSFeed`)
The WebSocket implementation manages a persistent connection to the community URL.
- **Connection Watcher**: Monitors for stale connections by checking `_last_ping_time` against `STALE_CONNECTION_TIMEOUT` (30s) [octobot/community/feeds/community_ws_feed.py:103-110]().
- **Command Structure**: Uses `COMMANDS.SUBSCRIBE` and `COMMANDS.MESSAGE` for protocol negotiation [octobot/community/feeds/community_ws_feed.py:36-39]().

### Supabase Feed (`CommunitySupabaseFeed`)
This feed monitors specific database tables for changes.
- **Table Subscriptions**: Listens for `INSERT` events on the `signals` table [octobot/community/feeds/community_supabase_feed.py:32-34]().
- **Message Deduplication**: Maintains a cache of `_processed_messages` using unique message IDs to prevent duplicate processing [octobot/community/feeds/community_supabase_feed.py:49-60]().

Sources: [octobot/community/feeds/community_ws_feed.py:45-110](), [octobot/community/feeds/community_supabase_feed.py:31-61]()

---

## Message Versioning & Security

To maintain compatibility between the Cloud and various OctoBot versions, the feed system implements message versioning validation.

### Version Validation
Every message received via any feed contains a version attribute. The handlers compare this version against `constants.COMMUNITY_FEED_CURRENT_MINIMUM_VERSION`.
- In MQTT: Checked in `_on_message` [octobot/community/feeds/community_mqtt_feed.py:180-184]().
- In WebSocket: Checked in `_ensure_supported` [octobot/community/feeds/community_ws_feed.py:124-129]().
- In Supabase: Checked in `_ensure_supported` [octobot/community/feeds/community_supabase_feed.py:42-47]().

### Standard Message Attributes
| Attribute | Code Symbol | Description |
| :--- | :--- | :--- |
| Version | `CommunityFeedAttrs.VERSION` | Protocol version check |
| Channel Type | `CommunityFeedAttrs.CHANNEL_TYPE` | Identifies signal vs config |
| Value | `CommunityFeedAttrs.VALUE` | The actual payload |
| ID | `CommunityFeedAttrs.ID` | Unique identifier for deduplication |

Sources: [octobot/community/feeds/community_mqtt_feed.py:156-175](), [tests/unit_tests/community/test_community_mqtt_feed.py:34-40](), [octobot/community/feeds/community_supabase_feed.py:141-150]()

---

## Code Entity Mapping

This diagram bridges the conceptual "Feed" system to the actual classes and functions within the `octobot/community/feeds` directory.

**Entity Association Diagram**
```mermaid
classDiagram
    class AbstractFeed {
        <<abstract>>
        +feed_url: str
        +feed_callbacks: dict
        +start()
        +stop()
        +register_feed_callback()
    }
    class CommunityMQTTFeed {
        -_mqtt_client: gmqtt.Client
        -_on_message()
        -_config_feed_callback()
    }
    class CommunityWSFeed {
        -websocket_connection: ClientConnection
        +start_consumer()
        +connection_watcher()
    }
    class CommunitySupabaseFeed {
        -_realtime_client: RealtimeClient
        -_process_message()
        +_subscribe_to_table()
    }
    class community_feed_factory {
        +community_feed_factory(authenticator, feed_type)
    }

    AbstractFeed <|-- CommunityMQTTFeed
    AbstractFeed <|-- CommunityWSFeed
    AbstractFeed <|-- CommunitySupabaseFeed
    community_feed_factory ..> AbstractFeed : creates
```
Sources: [octobot/community/feeds/abstract_feed.py:23-66](), [octobot/community/feeds/community_mqtt_feed.py:59-86](), [octobot/community/feeds/community_ws_feed.py:45-56](), [octobot/community/feeds/community_supabase_feed.py:31-40](), [octobot/community/feeds/feed_factory.py:23-31]()

---

## Role of Signal Receivers & Emitters

The feed system tracks the operational role of the bot instance regarding community signals:
- **Signal Receiver**: Bots that register a callback for the `SIGNAL` channel set `is_signal_receiver = True` [octobot/community/feeds/community_supabase_feed.py:91]().
- **Signal Emitter**: When a bot sends a message (e.g., publishing a signal or trade update), it sets `is_signal_emitter = True` [octobot/community/feeds/community_supabase_feed.py:130]().

This tracking allows OctoBot to optimize its connection lifecycle and provide visibility into community interaction status.

Sources: [octobot/community/feeds/abstract_feed.py:34-35](), [octobot/community/feeds/community_supabase_feed.py:90-130]()

---

# Page: Bot Deployment & Data Synchronization

# Bot Deployment & Data Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [additional_tests/supabase_backend_tests/.env.template](additional_tests/supabase_backend_tests/.env.template)
- [additional_tests/supabase_backend_tests/__init__.py](additional_tests/supabase_backend_tests/__init__.py)
- [additional_tests/supabase_backend_tests/test_bot_elements.py](additional_tests/supabase_backend_tests/test_bot_elements.py)
- [additional_tests/supabase_backend_tests/test_user_elements.py](additional_tests/supabase_backend_tests/test_user_elements.py)
- [dev_requirements.txt](dev_requirements.txt)
- [octobot/community/activity_analysis/__init__.py](octobot/community/activity_analysis/__init__.py)
- [octobot/community/activity_analysis/activity_metrics.py](octobot/community/activity_analysis/activity_metrics.py)
- [octobot/community/activity_analysis/bot_id_resolver.py](octobot/community/activity_analysis/bot_id_resolver.py)
- [octobot/community/activity_analysis/config_path_binding.py](octobot/community/activity_analysis/config_path_binding.py)
- [octobot/community/community_bot.py](octobot/community/community_bot.py)
- [octobot/community/errors_upload/__init__.py](octobot/community/errors_upload/__init__.py)
- [octobot/community/errors_upload/sentry_aiohttp_transport.py](octobot/community/errors_upload/sentry_aiohttp_transport.py)
- [octobot/community/errors_upload/sentry_tracker.py](octobot/community/errors_upload/sentry_tracker.py)
- [octobot/community/identifiers_provider.py](octobot/community/identifiers_provider.py)
- [octobot/community/models/__init__.py](octobot/community/models/__init__.py)
- [octobot/community/models/bot_log.py](octobot/community/models/bot_log.py)
- [octobot/community/models/community_public_data.py](octobot/community/models/community_public_data.py)
- [octobot/community/models/community_user_account.py](octobot/community/models/community_user_account.py)
- [octobot/community/models/executed_product_details.py](octobot/community/models/executed_product_details.py)
- [octobot/community/models/formatters.py](octobot/community/models/formatters.py)
- [octobot/community/models/startup_info.py](octobot/community/models/startup_info.py)
- [octobot/community/models/strategy_data.py](octobot/community/models/strategy_data.py)
- [octobot/community/supabase_backend/__init__.py](octobot/community/supabase_backend/__init__.py)
- [octobot/community/supabase_backend/community_supabase_client.py](octobot/community/supabase_backend/community_supabase_client.py)
- [octobot/community/supabase_backend/configuration_storage.py](octobot/community/supabase_backend/configuration_storage.py)
- [octobot/community/supabase_backend/enums.py](octobot/community/supabase_backend/enums.py)
- [octobot/community/supabase_backend/supabase_client.py](octobot/community/supabase_backend/supabase_client.py)
- [packages/commons/octobot_commons/cache_util.py](packages/commons/octobot_commons/cache_util.py)
- [packages/commons/tests/test_cache_util.py](packages/commons/tests/test_cache_util.py)
- [packages/tentacles/Automation/actions/stop_strategies_and_pause_trader_action/stop_strategies_and_pause_trader.py](packages/tentacles/Automation/actions/stop_strategies_and_pause_trader_action/stop_strategies_and_pause_trader.py)
- [packages/trading/octobot_trading/api/__init__.py](packages/trading/octobot_trading/api/__init__.py)
- [packages/trading/octobot_trading/api/trader.py](packages/trading/octobot_trading/api/trader.py)
- [setup.cfg](setup.cfg)
- [tests/functional_tests/evaluators_tests/__init__.py](tests/functional_tests/evaluators_tests/__init__.py)
- [tests/functional_tests/evaluators_tests/abstract_TA_test.py](tests/functional_tests/evaluators_tests/abstract_TA_test.py)
- [tests/static/AbstractExchangeHistoryCollector_1586017993.616272.data](tests/static/AbstractExchangeHistoryCollector_1586017993.616272.data)
- [tests/test_utils/data_bank.py](tests/test_utils/data_bank.py)
- [tests/unit_tests/community/errors_upload/test_sentry_aiohttp_transport.py](tests/unit_tests/community/errors_upload/test_sentry_aiohttp_transport.py)
- [tests/unit_tests/community/test_community_bot.py](tests/unit_tests/community/test_community_bot.py)
- [tests/unit_tests/community/test_community_supabase_client.py](tests/unit_tests/community/test_community_supabase_client.py)

</details>



This page documents the mechanisms OctoBot uses to synchronize its operational state, trading data, and health metrics with the OctoBot Cloud backend. It covers the lifecycle of a bot deployment, the formatting and transmission of trade/portfolio data, and the integrated error reporting and community metrics systems.

## Community Manager & Bot Lifecycle

The `CommunityManager` is the central orchestrator for community-related tasks. It handles the registration of the bot session and periodic updates of uptime, profitability, and traded volumes to the metrics endpoint [octobot/community/community_manager.py:41-47]().

### Deployment Flow
When a bot starts, it checks if it is running in a cloud environment (`IS_CLOUD_ENV`) or if metrics are enabled in the configuration [octobot/community/community_manager.py:47]().

1.  **Registration**: The bot waits for a safety timer (`TIMER_BEFORE_METRICS_REGISTRATION_SECONDS`) to ensure it isn't just a configuration test before registering the session [octobot/community/community_manager.py:70-73]().
2.  **Authentication**: If the user is logged in, the `CommunitySupabaseClient` is used to link the bot instance to a specific cloud deployment and update stats [octobot/community/supabase_backend/community_supabase_client.py:153-165]().
3.  **Keepalive**: A background task sends periodic updates (uptime and stats) to the backend [octobot/community/community_manager.py:77-83]().

### Deployment Status Management
The `CommunityUserAccount` class manages the specific relationship between the running code and its representation in the Supabase backend [octobot/community/models/community_user_account.py:24-37](). It tracks:
*   **Deployment Status**: Retrieves the current and desired status of a bot deployment (e.g., `RUNNING`, `STOPPED`, `ARCHIVED`) from the `BotDeploymentKeys` [octobot/community/models/community_user_account.py:79-95]().
*   **Error States**: Identifies deployment-blocking errors such as `INVALID_EXCHANGE_CREDENTIALS` or `MISSING_MINIMAL_FUNDS` [octobot/community/models/community_user_account.py:87-89](). These are defined in the `BotDeploymentErrorsStatuses` enum [octobot/community/supabase_backend/enums.py:92-104]().

**Bot Deployment & Backend Interaction**
```mermaid
graph TD
    subgraph "OctoBot_Runtime"
        A["CommunityManager"] -- "periodically_calls" --> B["_update_authenticated_bot"]
        B -- "uses" --> C["CommunitySupabaseClient"]
        D["Trader"] -- "provides_stats_to" --> A
    end

    subgraph "OctoBot_Cloud_Supabase"
        E[("BotDeployment Table")]
        F[("BotLog Table")]
        G[("ProductsSubscriptions Table")]
    end

    C -- "update_bot_config_and_stats" --> E
    C -- "insert_bot_log" --> F
    C -- "fetch_subscriptions" --> G
    C -- "JWT_Auth" --> E
```
Sources: [octobot/community/community_manager.py:41-89](), [octobot/community/models/community_user_account.py:87-98](), [octobot/community/supabase_backend/enums.py:75-104](), [octobot/community/supabase_backend/community_supabase_client.py:153-165]()

## Data Synchronization & Formatters

OctoBot synchronizes internal trading states to the cloud using specialized formatters. This ensures that complex Python objects (like Decimals or Enums) are converted into a format compatible with the REST/Supabase backend.

### Key Data Synchronized
*   **Profitability**: Calculated by the `CommunityManager` using the reference market [octobot/community/community_manager.py:133]().
*   **Traded Volumes**: Aggregated volume data across all managed exchanges [octobot/community/community_manager.py:135]().
*   **Trades**: Formatted by `format_trades` which converts internal trading objects into backend-compatible dictionaries including price, quantity, and metadata [octobot/community/models/formatters.py:35-68]().
*   **Positions**: Formatted by `format_positions`, capturing entry price, leverage, and unrealized PnL [octobot/community/models/formatters.py:71-110]().
*   **Orders**: Formatted by `format_orders`, converting internal order objects into backend-compatible dictionaries [octobot/community/models/formatters.py:159-190]().
*   **Portfolio**: Formatted by `format_portfolio`, which converts the bot's portfolio state and historical data into a format suitable for the backend [octobot/community/models/formatters.py:200-220]().

### Implementation Logic
The `CommunitySupabaseClient` provides the transport layer for this data, utilizing a retry decorator `retried_failed_supabase_request` to handle transient network or Cloudflare errors (500, 502, 409) [octobot/community/supabase_backend/community_supabase_client.py:74-123]().

**Data Synchronization Flow**
```mermaid
graph TD
    subgraph "OctoBot_Core"
        A["octobot_trading.api.trader.Trader"] --> B{{"Trading Data (Trades, Positions, Orders, Portfolio)"}}
    end

    subgraph "OctoBot_Community_Layer"
        B --> C["format_trades()"]
        B --> D["format_positions()"]
        B --> E["format_orders()"]
        B --> F["format_portfolio()"]
        C --> G["Formatted_Trades"]
        D --> H["Formatted_Positions"]
        E --> I["Formatted_Orders"]
        F --> J["Formatted_Portfolio"]
        G & H & I & J --> K["CommunitySupabaseClient.upload_data()"]
    end

    subgraph "Supabase_Backend"
        K --> L[("Supabase Tables")]
    end
```
Sources: [octobot/community/community_manager.py:129-137](), [octobot/community/models/formatters.py:35-220](), [octobot/community/supabase_backend/community_supabase_client.py:74-123]()

## Error Uploading (Sentry)

OctoBot uses a custom Sentry transport layer for diagnostics, specifically designed to operate within an asynchronous environment.

### SentryAiohttpTransport
OctoBot implements `SentryAiohttpTransport` to integrate with the bot's `asyncio` event loop, replacing the default synchronous worker [octobot/community/errors_upload/sentry_aiohttp_transport.py:28-37]().
*   **AiohttpWorker**: Manages an `aiohttp.ClientSession` to post envelopes to the Sentry/Glitchtip DSN [octobot/community/errors_upload/sentry_aiohttp_transport.py:172-180]().
*   **Rate Limiting**: Respects `429 Too Many Requests` responses and updates rate limits to avoid flooding the tracker [octobot/community/errors_upload/sentry_aiohttp_transport.py:66-74]().
*   **Queue Management**: Uses an internal queue to submit events, dropping them if the queue overflows to prevent blocking the main bot logic [octobot/community/errors_upload/sentry_aiohttp_transport.py:164-168]().

**Error Reporting Data Flow**
```mermaid
graph LR
    subgraph "OctoBot_Runtime"
        A["octobot_commons.logging"] --> B["sentry_sdk"]
    end

    subgraph "Upload_Layer"
        B --> E["SentryAiohttpTransport"]
        E --> F["AiohttpWorker"]
    end

    subgraph "External_Endpoints"
        F --> G["Glitchtip_Sentry_DSN"]
    end
```
Sources: [octobot/community/errors_upload/sentry_aiohttp_transport.py:28-88](), [octobot/community/errors_upload/sentry_aiohttp_transport.py:172-200]()

## Community Analysis & Metrics

The `CommunityAnalysis` module provides functions to retrieve aggregated data from the community to provide social signals and popularity metrics.

### Metrics Retrieval
*   **Global Stats**: Fetches the total number of active bots from the community API using the `IdentifiersProvider` [octobot/community/community_analysis.py:27-29]().
*   **Top Elements**: Fetches "top" lists (exchanges, pairs) for both real and simulated trading, allowing users to see popular configurations [octobot/community/community_analysis.py:75-85]().
*   **Privacy**: The `can_read_metrics` check ensures metrics are only accessed if explicitly enabled in the config or running in the Cloud environment [octobot/community/community_analysis.py:88-89]().

### Metrics Schema
The following table describes key metrics tracked by the system:

| Metric Key | Description | Implementation Source |
| :--- | :--- | :--- |
| `up_time` | Current session duration in seconds | `CommunityManager._update_session` |
| `profitability` | Current session ROI relative to market | `CommunityManager._get_profitability` |
| `deployment_status` | Operational state of the bot instance | `BotDeploymentStatus` |
| `error_status` | Specific reason for bot failure | `BotDeploymentErrorsStatuses` |

Sources: [octobot/community/community_analysis.py:27-100](), [octobot/community/community_manager.py:129-136](), [octobot/community/supabase_backend/enums.py:75-104]()

---

# Page: Multi-Instance Sync (octobot_sync)

# Multi-Instance Sync (octobot_sync)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.toml](Cargo.toml)
- [octobot/community/local_authenticator.py](octobot/community/local_authenticator.py)
- [octobot/community/wallet_backend/errors.py](octobot/community/wallet_backend/errors.py)
- [octobot/community/wallet_backend/wallet_storage.py](octobot/community/wallet_backend/wallet_storage.py)
- [packages/README.md](packages/README.md)
- [packages/flow/octobot_flow/entities/community/__init__.py](packages/flow/octobot_flow/entities/community/__init__.py)
- [packages/flow/octobot_flow/entities/community/user_authentication.py](packages/flow/octobot_flow/entities/community/user_authentication.py)
- [packages/flow/octobot_flow/repositories/community/authenticator_factory.py](packages/flow/octobot_flow/repositories/community/authenticator_factory.py)
- [packages/flow/octobot_flow/repositories/community/community_repository.py](packages/flow/octobot_flow/repositories/community/community_repository.py)
- [packages/flow/octobot_flow/repositories/community/trading_signals_repository.py](packages/flow/octobot_flow/repositories/community/trading_signals_repository.py)
- [packages/flow/tests/repositories/community/test_community_repository.py](packages/flow/tests/repositories/community/test_community_repository.py)
- [packages/flow/tests/repositories/community/test_trading_signals_channel.py](packages/flow/tests/repositories/community/test_trading_signals_channel.py)
- [packages/node/octobot_node/protocol/accounts.py](packages/node/octobot_node/protocol/accounts.py)
- [packages/node/octobot_node/protocol/automations.py](packages/node/octobot_node/protocol/automations.py)
- [packages/node/octobot_node/scheduler/internal_trading_signals.py](packages/node/octobot_node/scheduler/internal_trading_signals.py)
- [packages/node/tests/functional_tests/test_emit_and_copy_grid_automation_signals.py](packages/node/tests/functional_tests/test_emit_and_copy_grid_automation_signals.py)
- [packages/node/tests/functional_tests/test_start_check_and_stop_grid_workflow.py](packages/node/tests/functional_tests/test_start_check_and_stop_grid_workflow.py)
- [packages/node/tests/scheduler/test_internal_trading_signals.py](packages/node/tests/scheduler/test_internal_trading_signals.py)
- [packages/services/octobot_services/enums.py](packages/services/octobot_services/enums.py)
- [packages/sync/full_requirements.txt](packages/sync/full_requirements.txt)
- [packages/sync/octobot_sync/app.py](packages/sync/octobot_sync/app.py)
- [packages/sync/octobot_sync/auth/__init__.py](packages/sync/octobot_sync/auth/__init__.py)
- [packages/sync/octobot_sync/auth/provider.py](packages/sync/octobot_sync/auth/provider.py)
- [packages/sync/octobot_sync/client.py](packages/sync/octobot_sync/client.py)
- [packages/sync/octobot_sync/constants.py](packages/sync/octobot_sync/constants.py)
- [packages/sync/octobot_sync/crypto.py](packages/sync/octobot_sync/crypto.py)
- [packages/sync/octobot_sync/errors.py](packages/sync/octobot_sync/errors.py)
- [packages/sync/octobot_sync/server.py](packages/sync/octobot_sync/server.py)
- [packages/sync/octobot_sync/sync/collection_backend/base_local_collection_provider.py](packages/sync/octobot_sync/sync/collection_backend/base_local_collection_provider.py)
- [packages/sync/octobot_sync/sync/collection_backend/base_local_collection_storage.py](packages/sync/octobot_sync/sync/collection_backend/base_local_collection_storage.py)
- [packages/sync/octobot_sync/sync/collection_backend/tolerant_state_loading.py](packages/sync/octobot_sync/sync/collection_backend/tolerant_state_loading.py)
- [packages/sync/octobot_sync/sync/collection_providers/user_strategy_provider.py](packages/sync/octobot_sync/sync/collection_providers/user_strategy_provider.py)
- [packages/sync/octobot_sync/sync/collections.py](packages/sync/octobot_sync/sync/collections.py)
- [packages/sync/requirements.txt](packages/sync/requirements.txt)
- [packages/sync/tests/conftest.py](packages/sync/tests/conftest.py)
- [packages/sync/tests/e2e/test_error_sharing_e2e.py](packages/sync/tests/e2e/test_error_sharing_e2e.py)
- [packages/sync/tests/sync/collection_backend/test_abstract_local_collection_provider.py](packages/sync/tests/sync/collection_backend/test_abstract_local_collection_provider.py)
- [packages/sync/tests/sync/collection_backend/test_base_local_collection_provider.py](packages/sync/tests/sync/collection_backend/test_base_local_collection_provider.py)
- [packages/sync/tests/sync/collection_backend/test_single_item_local_collection_provider.py](packages/sync/tests/sync/collection_backend/test_single_item_local_collection_provider.py)
- [packages/sync/tests/sync/collection_backend/test_tolerant_state_loading.py](packages/sync/tests/sync/collection_backend/test_tolerant_state_loading.py)
- [packages/sync/tests/sync/collection_providers/test_account_backend.py](packages/sync/tests/sync/collection_providers/test_account_backend.py)
- [packages/sync/tests/sync/collection_providers/test_account_trading_backend.py](packages/sync/tests/sync/collection_providers/test_account_trading_backend.py)
- [packages/sync/tests/sync/collection_providers/test_strategy_backend.py](packages/sync/tests/sync/collection_providers/test_strategy_backend.py)
- [packages/sync/tests/test_auth_provider.py](packages/sync/tests/test_auth_provider.py)
- [packages/sync/tests/test_crypto.py](packages/sync/tests/test_crypto.py)
- [packages/sync/tests/test_integration_cap_sync.py](packages/sync/tests/test_integration_cap_sync.py)
- [packages/sync/tests/test_integration_product_signals_server.py](packages/sync/tests/test_integration_product_signals_server.py)
- [packages/sync/tests/test_server.py](packages/sync/tests/test_server.py)
- [packages/sync/tests/test_sync_collections.py](packages/sync/tests/test_sync_collections.py)
- [pants-plugins/python_plugins/__init__.py](pants-plugins/python_plugins/__init__.py)
- [pants.toml](pants.toml)

</details>



The `octobot_sync` package provides a robust synchronization layer for OctoBot instances, enabling the sharing of configurations, accounts, strategies, and trading signals. It is built upon the **Starfish** protocol (v3), utilizing EVM-compatible wallet authentication to secure data transport and storage. This system allows a "Master" bot to emit signals that "Replica" bots can consume and act upon in real-time, or for a single user to sync their bot state across multiple deployments.

## System Architecture

The sync system follows a client-server architecture where the server (Starfish-based) manages collections of data and the client (OctoBot instances) pushes or pulls updates.

### Core Components
*   **Sync Server**: A FastAPI application that manages data storage and enforces access control via capability-based security (cap-certs) [packages/sync/octobot_sync/app.py:132-156]().
*   **Sync Client**: A wrapper around `StarfishClient` and `SyncManager` that handles payload transmission, end-to-end encryption, and optimistic concurrency [packages/sync/octobot_sync/client.py:30-51]().
*   **Collection Manager**: Defines the structure, storage paths, and permissions for data types like `user-data`, `user-accounts`, and `user-actions` [packages/sync/octobot_sync/sync/collections.py:36-144]().
*   **Wallet Backend**: Manages the EVM private keys used for both authentication (signing requests) and encryption (deriving AES-GCM keys) [packages/sync/octobot_sync/server.py:78-89]().

### Data Flow: Signal Synchronization
The following diagram illustrates how a trading signal moves from a Master instance to a Replica instance through the sync server using the Starfish protocol.

**Signal Propagation Diagram**
```mermaid
sequenceDiagram
    participant Master as "OctoBot Master"
    participant Server as "Sync Server (FastAPI)"
    participant Replica as "OctoBot Replica"

    Note over Master: Signal generated in<br/>internal_trading_signals
    Master->>Master: WalletCapProvider signs request
    Master->>Server: push_payload(path="products/.../signals")
    
    Note over Server: SignedPathMiddleware<br/>Normalize path for Cap Resolver
    Server->>Server: verify_signature(cap_cert)
    Server->>Server: Store in ObjectStore (S3/Filesystem)

    Replica->>Server: pull_payload(path="products/.../signals")
    Server-->>Replica: Return StoredDocument (v, data, hash)
    Note over Replica: Apply signal to<br/>Local Trading Engine
```
Sources: [packages/sync/octobot_sync/client.py:70-95](), [packages/sync/octobot_sync/app.py:38-66](), [packages/sync/octobot_sync/server.py:176-180](), [packages/node/tests/functional_tests/test_emit_and_copy_grid_automation_signals.py:82-111]()

## Authentication and Security

Authentication is decentralized, using **EVM wallet** signatures to derive Starfish (Ed25519/X25519) identities.

### Identity Derivation
The system uses a fixed bootstrap challenge, `octobot:sync-bootstrap`, which the EVM wallet signs via EIP-191 `personal_sign`. This signature is used to derive the Starfish `user_id`, ensuring the storage identity is OctoBot-specific [packages/sync/octobot_sync/constants.py:35-40]().

### Role Resolution
The server uses a `cap_cert_role_resolver`. This resolver verifies that the caller has a valid capability certificate signed by a trusted issuer.
*   **Allowlist**: The server can be configured with a `userId` allowlist, derived from the node's own wallet keys, to gate access at the service level [packages/sync/octobot_sync/app.py:101-129]().
*   **Path Scoping**: Capability scoping ensures that a user with identity `0x123...` can only read/write to paths containing their identity, such as `users/{identity}/*` [packages/sync/octobot_sync/sync/collections.py:44-96]().

Sources: [packages/sync/octobot_sync/app.py:101-129](), [packages/sync/octobot_sync/constants.py:35-40](), [packages/sync/octobot_sync/auth/provider.py:1-40]()

## Collection Definitions

Data is organized into "Collections," each with specific storage paths and access roles.

| Collection Name | Storage Path | Read Roles | Write Roles | Encryption |
| :--- | :--- | :--- | :--- | :--- |
| `user-data` | `users/{identity}/data` | `self` | `self` | `delegated` |
| `user-accounts` | `users/{identity}/accounts` | `self` | `self` | `delegated` |
| `user-accounts-auth` | `users/{identity}/accounts/auth` | `self` | `self` | `delegated` |
| `user-accounts-trading` | `users/{identity}/accounts/{account_id}/trading` | `self` | `self` | `delegated` |
| `user-accounts-history` | `users/{identity}/accounts/{account_id}/history` | `self` | `self` | `delegated` |
| `user-settings` | `users/{identity}/settings` | `self` | `self` | `delegated` |
| `user-actions` | `users/{identity}/actions` | `self` | `self` | `delegated` |
| `debug` | `users/{identity}/debug` | `self` | `self` | `delegated` |
| `user-strategies` | `users/{identity}/strategies` | `self` | `self` | `delegated` |
| `product-signals`| `products/{product_id}/{version}/signals` | `device:root` | `device:root` | `none` |

*   **`delegated` Encryption**: Data is encrypted using keys derived from the user's wallet. The server stores encrypted blobs and does not have access to the plaintext [packages/sync/octobot_sync/sync/collections.py:47-55]().
*   **Append-Only**: Collections like `user-actions` and `product-signals` use `by_timestamp` append-only logic, allowing instances to pull only new items since a specific checkpoint [packages/sync/octobot_sync/sync/collections.py:97-101](), [packages/sync/octobot_sync/sync/collections.py:126-129]().

Sources: [packages/sync/octobot_sync/sync/collections.py:36-144](), [packages/sync/octobot_sync/constants.py:17-19]()

## Server Implementation

The server is built with FastAPI and integrates with Starfish storage backends (S3 or Filesystem).

### Middleware and Routing
*   **`SignedPathMiddleware`**: Normalizes inbound paths by stripping server-specific prefixes (like `/sync`) so the Starfish cap resolver can verify signatures against the exact path the client signed [packages/sync/octobot_sync/app.py:38-66]().
*   **`HostNormalizeMiddleware`**: Rewrites the inbound `Host` header to a configured external host, ensuring that the host used for signature verification matches what the client signed, especially when behind a reverse proxy [packages/sync/octobot_sync/app.py:69-98]().
*   **Server Plugins**: The server supports plugins like `user_actions_plugin`, which executes logic (e.g., triggering a trade) immediately after a specific collection is updated [packages/sync/octobot_sync/server.py:133-158]().

**Code Entity Mapping: Server Startup**
```mermaid
graph TD
    subgraph "octobot_sync/app.py"
        A["create_app()"] --> B["SignedPathMiddleware"]
        A --> C["HostNormalizeMiddleware"]
        A --> D["create_sync_router()"]
    end

    subgraph "octobot_sync/server.py"
        E["get_data()"] -- "Pull Path" --> F["_wrap_as_stored_document()"]
        G["put_data()"] -- "Push Path" --> H["_unwrap_stored_document_data()"]
        I["user_actions_plugin"] -- "Post-Write" --> J["execute_user_action()"]
    end

    subgraph "starfish_server"
        D --> K["SyncRouterOptions"]
        K --> L["AbstractObjectStore"]
    end

    J -- "calls" --> M["octobot_node/protocol/user_actions.py"]
```
Sources: [packages/sync/octobot_sync/app.py:132-156](), [packages/sync/octobot_sync/server.py:96-158](), [packages/sync/octobot_sync/server.py:176-230]()

## Client Implementation

The client uses `StarfishClient` for low-level communication and `SyncManager` for high-level state synchronization.

### Key Operations
*   **`push_payload`**: Pushes a dictionary to the server. It handles encryption using a `SecretEncryptor` and manages conflicts via a `ConflictResolver` (defaulting to remote-wins deep merge) [packages/sync/octobot_sync/client.py:70-95]().
*   **`pull_payload`**: Retrieves data from the server and decrypts it locally [packages/sync/octobot_sync/client.py:108-131]().
*   **`append_payload`**: Used for append-only collections like signals or logs [packages/sync/octobot_sync/client.py:98-105]().

### Cryptography
Encryption uses AES-GCM-256. The `SecretEncryptor` derives keys using HKDF with the wallet's secret and a salt [packages/sync/octobot_sync/client.py:59-67](), [packages/sync/octobot_sync/constants.py:21-27]().

Sources: [packages/sync/octobot_sync/client.py:30-131](), [packages/sync/octobot_sync/constants.py:21-33]()

## Integration with OctoBot Node

In distributed deployments, `octobot_sync` is the backbone for coordinating master and consumer nodes.

1.  **Wallet Setup**: Nodes utilize an EVM wallet for all sync operations, ensuring that identities are consistent across the cluster [packages/node/tests/functional_tests/test_start_check_and_stop_grid_workflow.py:87-92]().
2.  **Signal Mirroring**: A Master node running an automation pushes its state to a shared collection. Consumer nodes pull this state and mirror the trading behavior [packages/node/tests/functional_tests/test_emit_and_copy_grid_automation_signals.py:82-111]().
3.  **User Actions**: When a `UserAction` is pushed to the `user-actions` collection, the sync server's post-write plugin detects this and triggers execution on the relevant bot instance via `execute_user_action` [packages/sync/octobot_sync/server.py:133-158]().

Sources: [packages/node/tests/functional_tests/test_start_check_and_stop_grid_workflow.py:87-142](), [packages/node/tests/functional_tests/test_emit_and_copy_grid_automation_signals.py:82-111](), [packages/sync/octobot_sync/server.py:47-53]()

---

# Page: Web & Telegram Interfaces

# Web & Telegram Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/tentacles/Services/Interfaces/node_web_interface/src/components/Common/InsecureContextNotice.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/components/Common/InsecureContextNotice.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/__tests__/secure-context.test.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/__tests__/secure-context.test.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/__tests__/setup-guard.test.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/__tests__/setup-guard.test.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/secure-context.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/secure-context.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/setup-guard.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/setup-guard.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/main.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/main.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/routes/setup.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/routes/setup.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/routes/setup/index.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/routes/setup/index.tsx)
- [packages/tentacles/Services/Interfaces/web_interface/controllers/community_authentication.py](packages/tentacles/Services/Interfaces/web_interface/controllers/community_authentication.py)
- [packages/tentacles/Services/Interfaces/web_interface/controllers/configuration.py](packages/tentacles/Services/Interfaces/web_interface/controllers/configuration.py)
- [packages/tentacles/Services/Interfaces/web_interface/controllers/distributions/market_making/configuration.py](packages/tentacles/Services/Interfaces/web_interface/controllers/distributions/market_making/configuration.py)
- [packages/tentacles/Services/Interfaces/web_interface/controllers/distributions/prediction_market/configuration.py](packages/tentacles/Services/Interfaces/web_interface/controllers/distributions/prediction_market/configuration.py)
- [packages/tentacles/Services/Interfaces/web_interface/controllers/octobot_authentication.py](packages/tentacles/Services/Interfaces/web_interface/controllers/octobot_authentication.py)
- [packages/tentacles/Services/Interfaces/web_interface/controllers/reboot.py](packages/tentacles/Services/Interfaces/web_interface/controllers/reboot.py)
- [packages/tentacles/Services/Interfaces/web_interface/controllers/terms.py](packages/tentacles/Services/Interfaces/web_interface/controllers/terms.py)
- [packages/tentacles/Services/Interfaces/web_interface/security.py](packages/tentacles/Services/Interfaces/web_interface/security.py)
- [packages/tentacles/Services/Interfaces/web_interface/tests/test_security.py](packages/tentacles/Services/Interfaces/web_interface/tests/test_security.py)

</details>



OctoBot provides multiple user-facing interfaces to manage trading strategies, monitor portfolios, and receive real-time notifications. These interfaces are implemented as **Tentacles** within the `Services/Interfaces` category, allowing them to be enabled, disabled, or updated independently of the core trading engine.

The system currently supports three primary interaction methods:
1.  **Flask Web Interface**: The classic local dashboard for configuration and backtesting.
2.  **Telegram Bot**: A messaging-based interface for remote command execution and alerts.
3.  **Node Web Interface & API**: A modern React/FastAPI-based interface designed for distributed and node-based deployments.

## Interface Architecture Overview

Interfaces in OctoBot act as **Consumers** of internal data channels (like `OHLCV`, `MATRIX`, and `PORTFOLIO`) and **Producers** of commands that modify the bot's state or configuration. They inherit from the `AbstractInterface` base class [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py:67]().

### Interface-to-Code Mapping

The following diagram bridges the high-level interface concepts to the specific code entities that implement them.

```mermaid
graph TD
    subgraph "User Interface Space"
        UI_REACT["Node Web UI (React)"]
        UI_TELEGRAM["Telegram App"]
        UI_FLASK["Flask Web UI (Jinja2)"]
    end

    subgraph "Code Entity Space"
        NODE_API_IFACE["NodeApiInterface"]
        TELEGRAM_IFACE["TelegramInterface"]
        WEB_IFACE["WebInterface"]
        
        FASTAPI_UVICORN["FastAPI / Uvicorn"]
        FLASK_SOCKETIO["Flask App / Flask-SocketIO"]
        PYTHON_TELEGRAM_BOT["python-telegram-bot"]
    end

    UI_REACT --> NODE_API_IFACE
    NODE_API_IFACE --> FASTAPI_UVICORN
    UI_TELEGRAM --> TELEGRAM_IFACE
    TELEGRAM_IFACE --> PYTHON_TELEGRAM_BOT
    UI_FLASK --> WEB_IFACE
    WEB_IFACE --> FLASK_SOCKETIO

    FASTAPI_UVICORN -.-> "OctoBot Core / Node Scheduler"
    FLASK_SOCKETIO -.-> "OctoBot Core / Node Scheduler"
    PYTHON_TELEGRAM_BOT -.-> "OctoBot Core / Node Scheduler"
```
**Sources:** [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py:67-120](), `packages/tentacles/Services/Interfaces/`

---

## Flask Web Interface

The **Flask Web Interface** is the standard UI provided with OctoBot. It serves as a local web server that allows users to configure their bot, view real-time trading charts, and run backtests through a browser.

-   **Architecture**: Built using the Flask framework with Jinja2 templates and `flask-socketio` for real-time data streaming.
-   **Security**: Implements strict security headers including `X-Frame-Options: SAMEORIGIN` and `X-Content-Type-Options: nosniff` [packages/tentacles/Services/Interfaces/web_interface/security.py:53-64](). It validates all redirects via `is_safe_redirect_url` to prevent open-redirect vulnerabilities [packages/tentacles/Services/Interfaces/web_interface/security.py:84-106]().
-   **Configuration Management**: Routes like `/configuration` handle distribution-specific logic (e.g., `MARKET_MAKING` or `PREDICTION_MARKET`) by loading the appropriate schemas and documentation [packages/tentacles/Services/Interfaces/web_interface/controllers/distributions/market_making/configuration.py:32-69]().
-   **Data Persistence**: The `interface_config` endpoint processes global configuration updates and can trigger a bot restart via `models.schedule_delayed_command(models.restart_bot)` [packages/tentacles/Services/Interfaces/web_interface/controllers/distributions/market_making/configuration.py:97-133]().

For details, see [Flask Web Interface](#9.1).

**Sources:** [packages/tentacles/Services/Interfaces/web_interface/security.py:53-106](), [packages/tentacles/Services/Interfaces/web_interface/controllers/distributions/market_making/configuration.py:32-151](), [packages/tentacles/Services/Interfaces/web_interface/controllers/distributions/prediction_market/configuration.py:33-112]()

---

## Node Web Interface & API

The **Node Web Interface** is the modern React-based UI designed for OctoBot Node deployments. It interacts with the backend via a FastAPI-driven REST API.

-   **Frontend Tech Stack**: A React SPA built with Vite and TanStack Router [packages/tentacles/Services/Interfaces/node_web_interface/src/main.tsx:1-13](). It uses `@tanstack/react-query` for data fetching and state synchronization [packages/tentacles/Services/Interfaces/node_web_interface/src/main.tsx:50-67]().
-   **Secure Context**: The UI requires a `Secure Context` (HTTPS or localhost) to access `window.crypto.subtle` for cryptographic operations [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/secure-context.ts:1-7](). If accessed over an insecure LAN IP, it displays an `InsecureContextNotice` [packages/tentacles/Services/Interfaces/node_web_interface/src/components/Common/InsecureContextNotice.tsx:3-44]().
-   **Setup & Wallet Flow**: Features a dedicated setup wizard for wallet generation and import [packages/tentacles/Services/Interfaces/node_web_interface/src/routes/setup/index.tsx:71-142](). Access to these routes is protected by a `getSetupRedirect` guard to ensure users don't re-run setup once configured [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/setup-guard.ts:18-33]().
-   **Authentication**: Uses Basic Auth via `OpenAPI.USERNAME` (wallet address) and `OpenAPI.PASSWORD` (passphrase) [packages/tentacles/Services/Interfaces/node_web_interface/src/main.tsx:18-23](). A response interceptor handles `401 Unauthorized` by clearing local credentials and redirecting to `/login` [packages/tentacles/Services/Interfaces/node_web_interface/src/main.tsx:34-48]().

For details, see [Node Web Interface & API](#9.3).

**Sources:** [packages/tentacles/Services/Interfaces/node_web_interface/src/main.tsx:1-76](), [packages/tentacles/Services/Interfaces/node_web_interface/src/routes/setup/index.tsx:71-142](), [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/setup-guard.ts:13-33](), [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/secure-context.ts:1-21]()

---

## Telegram Interface

The **Telegram Interface** allows users to interact with OctoBot via the Telegram messaging app. This interface is often preferred for mobile monitoring and receiving instant alerts.

-   **Configuration**: Configured via `services` settings using keys like `token`, `chat-id`, and `usernames-whitelist` [packages/services/octobot_services/constants.py:31-39]().
-   **Command Execution**: Users can start/stop the bot, check portfolio status, and receive real-time notifications.
-   **Notification Channels**: Supports broadcasting to specific channels or groups via `telegram-channels` [packages/services/octobot_services/constants.py:33]().

For details, see [Telegram Interface](#9.2).

**Sources:** [packages/services/octobot_services/constants.py:31-51]()

---

## Interface Data Flow

The following diagram illustrates how the Node Interface specifically interacts with the **OctoBot Node Scheduler** and internal signal channels.

```mermaid
sequenceDiagram
    participant UI as "Node Web UI (React Frontend)"
    participant API as "NodeApiInterface (FastAPI Backend)"
    participant NODE_API_SERVICE as "NodeApiService"
    participant SCHEDULER as "octobot_node.scheduler"
    participant INTERNAL_TRADING_SIGNALS as "internal_trading_signals"

    UI->>API: "GET /api/v1/nodes/config"
    API->>NODE_API_SERVICE: "get_node_external_host()"
    NODE_API_SERVICE-->>API: "external_host_value"
    API-->>UI: "Node Configuration"

    UI->>API: "PATCH /api/v1/nodes/config"
    API->>NODE_API_SERVICE: "set_node_external_host(new_host)"
    NODE_API_SERVICE-->>API: "Success"
    API-->>UI: "Updated Node Configuration"

    API->>SCHEDULER: "is_initialized()"
    SCHEDULER-->>API: "False (if not yet)"
    API->>SCHEDULER: "initialize_scheduler()"
    SCHEDULER->>INTERNAL_TRADING_SIGNALS: "subscribe_internal_trading_signal_consumer()"
    INTERNAL_TRADING_SIGNALS-->>SCHEDULER: "Subscription Confirmed"
    SCHEDULER-->>API: "Scheduler Initialized"
```

**Sources:** [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py:90-104](), [packages/tentacles/Services/Services_bases/node_api_service/node_api.py:126-128](), [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/nodes.py:103-104]()

### Interface Constants & Configuration
| Category | Key / Constant | Code Reference |
| :--- | :--- | :--- |
| **Web** | `CONFIG_INTERFACES_WEB` | [packages/services/octobot_services/constants.py:24]() |
| **Node API** | `CONFIG_NODE_API_PORT` | [packages/services/octobot_services/constants.py:73]() |
| **Telegram** | `CONFIG_TELEGRAM_CHANNEL` | [packages/services/octobot_services/constants.py:33]() |
| **Sync** | `octobot_sync.server` | [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py:36]() |

**Sources:** [packages/services/octobot_services/constants.py:24-73](), [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py:36](), [packages/tentacles/Services/Services_bases/node_api_service/node_api.py:62]()

---

# Page: Flask Web Interface

# Flask Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/commons/octobot_commons/network.py](packages/commons/octobot_commons/network.py)
- [packages/commons/tests/test_network.py](packages/commons/tests/test_network.py)
- [packages/flow/tests/conftest.py](packages/flow/tests/conftest.py)
- [packages/node/tests/conftest.py](packages/node/tests/conftest.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/core/network.py](packages/tentacles/Services/Interfaces/node_api_interface/core/network.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/tests/core/test_network.py](packages/tentacles/Services/Interfaces/node_api_interface/tests/core/test_network.py)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/components/Common/ConfirmWalletSecretCopyDialog.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/components/Common/ConfirmWalletSecretCopyDialog.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/components/Common/CreateGenericProcessBotDialog.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/components/Common/CreateGenericProcessBotDialog.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/components/Setup/NodeConnectAddressTabs.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/components/Setup/NodeConnectAddressTabs.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/components/Setup/SetupNodeAddressPanel.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/components/Setup/SetupNodeAddressPanel.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/components/Setup/StartAutomationDialog.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/components/Setup/StartAutomationDialog.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/hooks/useVpnNetworkHostname.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/hooks/useVpnNetworkHostname.ts)
- [packages/tentacles/Services/Interfaces/web_interface/advanced_templates/advanced_layout.html](packages/tentacles/Services/Interfaces/web_interface/advanced_templates/advanced_layout.html)
- [packages/tentacles/Services/Interfaces/web_interface/controllers/community_authentication.py](packages/tentacles/Services/Interfaces/web_interface/controllers/community_authentication.py)
- [packages/tentacles/Services/Interfaces/web_interface/controllers/configuration.py](packages/tentacles/Services/Interfaces/web_interface/controllers/configuration.py)
- [packages/tentacles/Services/Interfaces/web_interface/controllers/distributions/market_making/configuration.py](packages/tentacles/Services/Interfaces/web_interface/controllers/distributions/market_making/configuration.py)
- [packages/tentacles/Services/Interfaces/web_interface/controllers/distributions/node/__init__.py](packages/tentacles/Services/Interfaces/web_interface/controllers/distributions/node/__init__.py)
- [packages/tentacles/Services/Interfaces/web_interface/controllers/distributions/node/dashboard.py](packages/tentacles/Services/Interfaces/web_interface/controllers/distributions/node/dashboard.py)
- [packages/tentacles/Services/Interfaces/web_interface/controllers/distributions/prediction_market/configuration.py](packages/tentacles/Services/Interfaces/web_interface/controllers/distributions/prediction_market/configuration.py)
- [packages/tentacles/Services/Interfaces/web_interface/controllers/octobot_authentication.py](packages/tentacles/Services/Interfaces/web_interface/controllers/octobot_authentication.py)
- [packages/tentacles/Services/Interfaces/web_interface/controllers/reboot.py](packages/tentacles/Services/Interfaces/web_interface/controllers/reboot.py)
- [packages/tentacles/Services/Interfaces/web_interface/controllers/terms.py](packages/tentacles/Services/Interfaces/web_interface/controllers/terms.py)
- [packages/tentacles/Services/Interfaces/web_interface/flask_util/context_processor.py](packages/tentacles/Services/Interfaces/web_interface/flask_util/context_processor.py)
- [packages/tentacles/Services/Interfaces/web_interface/models/__init__.py](packages/tentacles/Services/Interfaces/web_interface/models/__init__.py)
- [packages/tentacles/Services/Interfaces/web_interface/models/distributions/__init__.py](packages/tentacles/Services/Interfaces/web_interface/models/distributions/__init__.py)
- [packages/tentacles/Services/Interfaces/web_interface/models/distributions/node/__init__.py](packages/tentacles/Services/Interfaces/web_interface/models/distributions/node/__init__.py)
- [packages/tentacles/Services/Interfaces/web_interface/models/distributions/node/configuration.py](packages/tentacles/Services/Interfaces/web_interface/models/distributions/node/configuration.py)
- [packages/tentacles/Services/Interfaces/web_interface/security.py](packages/tentacles/Services/Interfaces/web_interface/security.py)
- [packages/tentacles/Services/Interfaces/web_interface/templates/distributions/node/dashboard.html](packages/tentacles/Services/Interfaces/web_interface/templates/distributions/node/dashboard.html)
- [packages/tentacles/Services/Interfaces/web_interface/templates/distributions/node/navbar.html](packages/tentacles/Services/Interfaces/web_interface/templates/distributions/node/navbar.html)
- [packages/tentacles/Services/Interfaces/web_interface/templates/distributions/prediction_market/navbar.html](packages/tentacles/Services/Interfaces/web_interface/templates/distributions/prediction_market/navbar.html)
- [packages/tentacles/Services/Interfaces/web_interface/templates/layout.html](packages/tentacles/Services/Interfaces/web_interface/templates/layout.html)
- [packages/tentacles/Services/Interfaces/web_interface/tests/distributions/test_node.py](packages/tentacles/Services/Interfaces/web_interface/tests/distributions/test_node.py)
- [packages/tentacles/Services/Interfaces/web_interface/tests/test_node_configuration_models.py](packages/tentacles/Services/Interfaces/web_interface/tests/test_node_configuration_models.py)
- [packages/tentacles/Services/Interfaces/web_interface/tests/test_profiles_models.py](packages/tentacles/Services/Interfaces/web_interface/tests/test_profiles_models.py)
- [packages/tentacles/Services/Interfaces/web_interface/tests/test_security.py](packages/tentacles/Services/Interfaces/web_interface/tests/test_security.py)
- [packages/tentacles/Services/Interfaces/web_interface/web.py](packages/tentacles/Services/Interfaces/web_interface/web.py)

</details>



The Flask Web Interface is the primary user-facing management console for OctoBot instances. It is implemented as a service tentacle under the `Services/Interfaces` category and provides a comprehensive suite of tools for bot configuration, real-time monitoring, and trading management.

## Architecture & Distribution Model

The web interface utilizes a "Distribution" model, where different UI components and controllers are loaded based on the operational mode of the bot (e.g., standard, market making, or node distribution). This allows the interface to adapt its routes and templates dynamically.

### Core Components and Data Flow

The interface is built on Flask and utilizes `flask-socketio` for real-time bidirectional communication.

1.  **Controllers**: Located in `packages/tentacles/Services/Interfaces/web_interface/controllers/`, these handle HTTP requests and define routes.
2.  **Models**: Handle data processing for the UI, providing a clean API for controllers to interact with the bot core [packages/tentacles/Services/Interfaces/web_interface/models/__init__.py:18-34]().
3.  **Templates**: Jinja2 templates located in `packages/tentacles/Services/Interfaces/web_interface/templates/`.
4.  **Security**: Implements login management, safe redirects, and security headers [packages/tentacles/Services/Interfaces/web_interface/security.py:1-20]().

### System Entity Mapping

The following diagram illustrates how high-level web interface components map to specific code entities.

**Web Interface Entity Map**
```mermaid
graph TD
    subgraph "Web Interface Core"
        WebInterface["WebInterface (Service Tentacle)"]
        Flask["Flask Application Instance"]
        SocketIO["flask-socketio (Real-time)"]
    end

    subgraph "Controllers & Routing"
        ConfigCtrl["configuration.py"]
        AuthCtrl["octobot_authentication.py"]
        RebootCtrl["reboot.py"]
        TermsCtrl["terms.py"]
        NodeCtrl["distributions/node/dashboard.py"]
    end

    subgraph "Logic & Security"
        WebConfigModel["models/configuration.py"]
        NodeModel["models/distributions/node/configuration.py"]
        SecurityLib["security.py"]
    end

    WebInterface --> Flask
    Flask --> ConfigCtrl
    Flask --> AuthCtrl
    Flask --> RebootCtrl
    Flask --> NodeCtrl
    ConfigCtrl --> WebConfigModel
    NodeCtrl --> NodeModel
    AuthCtrl --> SecurityLib
```
Sources: [packages/tentacles/Services/Interfaces/web_interface/controllers/configuration.py:1-10](), [packages/tentacles/Services/Interfaces/web_interface/security.py:1-20](), [packages/tentacles/Services/Interfaces/web_interface/models/configuration.py:111-191](), [packages/tentacles/Services/Interfaces/web_interface/controllers/distributions/node/dashboard.py:22-35]()

## Security Implementation

Security is managed through a combination of Flask middleware, custom redirect validation, and specific HTTP headers.

### Login & Authentication
The interface supports multiple authentication modes:
*   **OctoBot Authentication**: Local password protection for the web instance.
*   **Community Authentication**: Integration with OctoBot Cloud via Supabase [packages/tentacles/Services/Interfaces/web_interface/controllers/community_authentication.py]().
*   **Login Required Decorator**: Routes are protected using decorators like `login.login_required_when_activated` [packages/tentacles/Services/Interfaces/web_interface/controllers/distributions/node/dashboard.py:25]().

### Security Headers and Safe Redirects
OctoBot enforces strict security headers to prevent common web vulnerabilities.
*   **Headers**: Includes `X-Frame-Options: SAMEORIGIN`, `X-Content-Type-Options: nosniff`, and `X-XSS-Protection: 1; mode=block` [packages/tentacles/Services/Interfaces/web_interface/security.py:53-63]().
*   **Safe Redirects**: The `is_safe_redirect_url` function ensures that redirects stay within the same host and scheme, preventing open-redirect attacks by validating against `flask.request.host_url` [packages/tentacles/Services/Interfaces/web_interface/security.py:84-105]().

**Redirect Validation Logic**
| Function | Purpose | Logic |
| :--- | :--- | :--- |
| `is_safe_redirect_url` | Validates target URL | Checks for same host/scheme and rejects C0 controls [packages/tentacles/Services/Interfaces/web_interface/security.py:84-105]() |
| `redirect_target_or` | Safe redirect helper | Returns target if safe, otherwise returns a default path [packages/tentacles/Services/Interfaces/web_interface/security.py:108-117]() |
| `register_responses_extra_header` | Header middleware | Injects security and no-cache headers into every response [packages/tentacles/Services/Interfaces/web_interface/security.py:26-43]() |

Sources: [packages/tentacles/Services/Interfaces/web_interface/security.py:26-117](), [packages/tentacles/Services/Interfaces/web_interface/tests/test_security.py:34-105]()

## Real-Time Communication (WebSocket)

The interface uses `flask-socketio` to provide live updates without page refreshes. This is critical for:
*   **Trading State**: Live updates on portfolio balance and open orders.
*   **Logs**: Streaming bot logs directly to the dashboard.
*   **Price Feeds**: Real-time ticker data visualization.

Client-side integration is handled in `layout.html` [packages/tentacles/Services/Interfaces/web_interface/templates/layout.html:69](), while server-side events are typically emitted from the service layer when core events occur.

## Distribution Specifics: OctoBot Node

When OctoBot runs in `NODE` distribution mode, the web interface shifts its focus toward connectivity with OctoBot Cloud.

### Node Controllers and Models
*   **Dashboard**: The `home` route in `dashboard.py` renders a specialized node dashboard [packages/tentacles/Services/Interfaces/web_interface/controllers/distributions/node/dashboard.py:26-35]().
*   **Endpoint Resolution**: The `get_node_local_endpoint` function determines the IP and port for cloud registration. It uses `octobot_commons.network.get_local_network_ip()` to find the local network IP [packages/tentacles/Services/Interfaces/node_api_interface/core/network.py:32-33](), and `get_vpn_network_ip()` to detect Tailscale VPN IPs [packages/tentacles/Services/Interfaces/node_api_interface/core/network.py:23-30]().
*   **Node Admin Link**: If the `NodeApiService` is enabled, the UI provides a link to the local Node Admin interface [packages/tentacles/Services/Interfaces/web_interface/models/distributions/node/configuration.py:24-28]().

### Network IP Resolution for Node
The `octobot_commons.network` module provides utilities for network interface discovery.

**Network IP Resolution Flow**
```mermaid
graph TD
    subgraph "Node Web Interface"
        A[get_node_local_endpoint()] --> B{Is Node API Service Enabled?}
        B -- Yes --> C[Get Node API Bind Port]
        B -- No --> D[Default Port]
        C --> E[Get Local Network IP]
        D --> E
    end

    subgraph "octobot_commons.network"
        E --> F[get_local_network_ip()]
        F --> G{UDP Route Probe?}
        G -- Success --> H[UDP Candidate IP]
        G -- Fail --> I[Hostname Candidates]
        I --> J[Pick Preferred Private IPv4]
        H --> J
        J --> K[Return Local IP]
    end

    subgraph "node_api_interface.core.network"
        E --> L[get_vpn_network_ip()]
        L --> M[get_interface_ipv4_by_name_substring("tailscale")]
        M -- Found Tailscale IP --> N[Return Tailscale IP]
        M -- Not Found / Not Tailscale IP --> O[get_interface_ipv4_by_prefix("100.")]
        O -- Found Tailscale IP --> N
        O -- Not Found --> P[Return None]
    end

    K --> Q[Return (IP, Port)]
    N --> Q
    P --> Q
```
Sources: [packages/tentacles/Services/Interfaces/web_interface/models/distributions/node/configuration.py:31-42](), [packages/tentacles/Services/Interfaces/node_api_interface/core/network.py:23-33](), [packages/commons/octobot_commons/network.py:120-127](), [packages/commons/octobot_commons/network.py:91-104](), [packages/commons/octobot_commons/network.py:107-118](), [packages/commons/tests/test_network.py:39-102](), [packages/tentacles/Services/Interfaces/node_api_interface/tests/core/test_network.py:28-75]()

### UI Components
The Node distribution uses specialized navigation:
*   **Navbar**: A simplified navbar showing "OctoBot Node" status and providing quick access to logs [packages/tentacles/Services/Interfaces/web_interface/templates/distributions/node/navbar.html:2-37]().
*   **Theme Switching**: Supports light and dark modes via the `get_color_mode()` helper, which updates the UI and logo [packages/tentacles/Services/Interfaces/web_interface/templates/distributions/node/navbar.html:13,31]().

Sources: [packages/tentacles/Services/Interfaces/web_interface/controllers/distributions/node/dashboard.py:22-40](), [packages/tentacles/Services/Interfaces/web_interface/models/distributions/node/configuration.py:24-42](), [packages/tentacles/Services/Interfaces/web_interface/templates/distributions/node/dashboard.html:1-43](), [packages/tentacles/Services/Interfaces/web_interface/tests/test_node_configuration_models.py:23-73]()

---

# Page: Telegram Interface

# Telegram Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/tentacles/Services/Services_bases/telegram_api_service/telegram_api.py](packages/tentacles/Services/Services_bases/telegram_api_service/telegram_api.py)
- [packages/tentacles/Services/Services_feeds/exchange_service_feed/exchange_feed.py](packages/tentacles/Services/Services_feeds/exchange_service_feed/exchange_feed.py)
- [packages/tentacles/Trading/Blockchain_wallet/evm/__init__.py](packages/tentacles/Trading/Blockchain_wallet/evm/__init__.py)
- [packages/tentacles/Trading/Blockchain_wallet/evm/evm_blockchain_wallet.py](packages/tentacles/Trading/Blockchain_wallet/evm/evm_blockchain_wallet.py)
- [packages/tentacles/Trading/Blockchain_wallet/evm/metadata.json](packages/tentacles/Trading/Blockchain_wallet/evm/metadata.json)
- [packages/tentacles/Trading/Blockchain_wallet/evm/tests/test_evm_blockchain_wallet.py](packages/tentacles/Trading/Blockchain_wallet/evm/tests/test_evm_blockchain_wallet.py)
- [packages/tentacles/Trading/Exchange/polymarket/ccxt/polymarket_pro.py](packages/tentacles/Trading/Exchange/polymarket/ccxt/polymarket_pro.py)
- [packages/tentacles/Trading/Exchange/polymarket/polymarket_exchange.py](packages/tentacles/Trading/Exchange/polymarket/polymarket_exchange.py)
- [packages/tentacles/Trading/Mode/profile_copy_trading_mode/profile_copy_trading.py](packages/tentacles/Trading/Mode/profile_copy_trading_mode/profile_copy_trading.py)
- [packages/tentacles/Trading/Mode/profile_copy_trading_mode/profile_distribution.py](packages/tentacles/Trading/Mode/profile_copy_trading_mode/profile_distribution.py)
- [packages/tentacles/Trading/Mode/profile_copy_trading_mode/resources/ProfileCopyTradingMode.md](packages/tentacles/Trading/Mode/profile_copy_trading_mode/resources/ProfileCopyTradingMode.md)
- [packages/tentacles/Trading/Mode/profile_copy_trading_mode/tests/test_profile_distribution.py](packages/tentacles/Trading/Mode/profile_copy_trading_mode/tests/test_profile_distribution.py)

</details>



The Telegram Interface in OctoBot provides a remote management and notification system, allowing users to monitor their bot's performance, receive real-time alerts, and execute commands directly through a Telegram bot. This interface integrates deeply with the OctoBot services layer to handle secure communication and asynchronous event delivery.

## Architecture & Integration

The Telegram interface is implemented as a specialized service within the `octobot_services` ecosystem. It acts as an `InterfaceProducer`, bridging the gap between the Telegram API and OctoBot's internal channels.

### Key Components

*   **TelegramApiService**: The core class responsible for managing the connection to the Telegram servers using the `telethon` library [packages/tentacles/Services/Services_bases/telegram_api_service/telegram_api.py:36-46]().
*   **Command Handlers**: These components process incoming messages from users and map them to internal OctoBot actions (e.g., `/start`, `/stop`, `/portfolio`).
*   **Notification System**: Leverages the service layer to push updates (trades, price alerts, errors) from OctoBot to the user's Telegram chat.
*   **Service Integration**: Integrates with the `ExchangeServiceFeed` to monitor external data, such as trader profiles for copy trading, and relay updates to the user [packages/tentacles/Services/Services_feeds/exchange_service_feed/exchange_feed.py:76-84]().

### Data Flow Diagram

The following diagram illustrates how a user command flows from the Telegram App through the service layer into the OctoBot core.

**Telegram Interface Data Flow**
```mermaid
graph TD
    User["User (Telegram App)"] -- "Sends /portfolio" --> TelegramAPI["Telegram Servers"]
    TelegramAPI -- "MTProto" --> TClient["telethon.TelegramClient"]
    
    subgraph ServiceLayer ["TelegramApiService"]
        TClient -- "NewMessage Event" --> Handler["Command Handler"]
        Handler -- "get_user_balance()" --> PConnector["PolymarketConnector"]
    end

    subgraph Core ["OctoBot Core"]
        PConnector -- "Query" --> EM["ExchangeManager"]
        EM -- "API Call" --> Ex["Exchange (e.g., Polymarket)"]
    end

    Ex -- "Data" --> EM
    EM -- "Balance" --> PConnector
    PConnector -- "Formatted Msg" --> TClient
    TClient -- "Send Message" --> User
```
Sources: [packages/tentacles/Services/Services_bases/telegram_api_service/telegram_api.py:36-48](), [packages/tentacles/Trading/Exchange/polymarket/polymarket_exchange.py:74-96](), [packages/tentacles/Services/Services_feeds/exchange_service_feed/exchange_feed.py:110-134]()

## Implementation Details

### TelegramApiService Class
The `TelegramApiService` manages the lifecycle of the Telegram connection. It requires an API ID and API Hash obtained from the Telegram developer portal [packages/tentacles/Services/Services_bases/telegram_api_service/telegram_api.py:70-71]().

*   **Initialization**: Loads configuration and sets up the `telethon.TelegramClient` [packages/tentacles/Services/Services_bases/telegram_api_service/telegram_api.py:92-113]().
*   **Event Handling**: Supports adding custom event handlers to the client to react to specific Telegram events via `add_event_handler` [packages/tentacles/Services/Services_bases/telegram_api_service/telegram_api.py:66-69]().
*   **Authentication**: Uses a phone-number based login flow, persisting session data in the `user/telegram-api` directory [packages/tentacles/Services/Services_bases/telegram_api_service/telegram_api.py:95-108]().

### Integration with Trading Modes
Trading modes, such as the `ProfileCopyTradingMode`, often interact with services to fetch external data or notify users. For instance, the `PolymarketConnector` utilizes the `EVMBlockchainWallet` to fetch user balances on-chain when queried via the interface [packages/tentacles/Trading/Exchange/polymarket/polymarket_exchange.py:74-96]().

**Interface to Code Entity Mapping**
```mermaid
classDiagram
    class TelegramApiService {
        +telegram_client: TelegramClient
        +prepare()
        +send_message_as_user()
        +add_event_handler()
    }
    class PolymarketConnector {
        +get_user_balance()
        +get_user_positions()
    }
    class EVMBlockchainWallet {
        +open()
        +get_balance()
    }
    class ExchangeServiceFeed {
        +exchange_profiles: dict
        +_fetch_exchange_profile()
    }

    TelegramApiService ..> PolymarketConnector : "Triggers Queries"
    PolymarketConnector ..> EVMBlockchainWallet : "Uses for Balance"
    ExchangeServiceFeed ..> TelegramApiService : "Notifies via Interface"
```
Sources: [packages/tentacles/Services/Services_bases/telegram_api_service/telegram_api.py:36-46](), [packages/tentacles/Trading/Exchange/polymarket/polymarket_exchange.py:57-74](), [packages/tentacles/Trading/Blockchain_wallet/evm/evm_blockchain_wallet.py:154-180](), [packages/tentacles/Services/Services_feeds/exchange_service_feed/exchange_feed.py:76-84]()

## Configuration

The Telegram interface configuration is stored within the `services` category of the OctoBot configuration file.

| Key | Description | Required |
| :--- | :--- | :--- |
| `api-key` | Telegram App API Key [packages/tentacles/Services/Services_bases/telegram_api_service/telegram_api.py:54]() | Yes |
| `api-hash` | Telegram App API Hash [packages/tentacles/Services/Services_bases/telegram_api_service/telegram_api.py:55]() | Yes |
| `telegram-phone` | User phone number (with country code) [packages/tentacles/Services/Services_bases/telegram_api_service/telegram_api.py:56]() | Yes |

The service validates the setup by checking for the presence of the Telegram API configuration in the services category [packages/tentacles/Services/Services_bases/telegram_api_service/telegram_api.py:87-91]().

## Notification System

Notifications are pushed through the `send_message_as_user` method, which supports Markdown formatting for rich text alerts using `telegram.parsemode.ParseMode.MARKDOWN` [packages/tentacles/Services/Services_bases/telegram_api_service/telegram_api.py:146-157]().

Common notification triggers include:
1.  **Order Execution**: When a trade is filled or cancelled.
2.  **Service Feed Updates**: When a tracked profile in `ProfileCopyTradingMode` opens a new position, the `ExchangeServiceFeed` notifies consumers after fetching the profile [packages/tentacles/Services/Services_feeds/exchange_service_feed/exchange_feed.py:136-149]().
3.  **System Alerts**: Critical errors or bot startup/shutdown events.
4.  **Portfolio Rebalancing**: Notifications when the `ProfileCopyTradingMode` re-calculates the `global_distribution` based on followed profiles using `update_global_distribution` [packages/tentacles/Trading/Mode/profile_copy_trading_mode/profile_distribution.py:107-124]().

Sources: [packages/tentacles/Services/Services_bases/telegram_api_service/telegram_api.py:52-64](), [packages/tentacles/Services/Services_bases/telegram_api_service/telegram_api.py:146-157](), [packages/tentacles/Services/Services_feeds/exchange_service_feed/exchange_feed.py:136-149](), [packages/tentacles/Trading/Mode/profile_copy_trading_mode/profile_distribution.py:107-124]()

---

# Page: Node Web Interface & API

# Node Web Interface & API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [octobot/community/wallet_backend/__init__.py](octobot/community/wallet_backend/__init__.py)
- [octobot/community/wallet_backend/community_wallet.py](octobot/community/wallet_backend/community_wallet.py)
- [packages/node/octobot_node/config.py](packages/node/octobot_node/config.py)
- [packages/node/octobot_node/models.py](packages/node/octobot_node/models.py)
- [packages/node/octobot_node/scheduler/api.py](packages/node/octobot_node/scheduler/api.py)
- [packages/node/octobot_node/scheduler/encryption/README.md](packages/node/octobot_node/scheduler/encryption/README.md)
- [packages/node/octobot_node/scheduler/encryption/task_inputs.py](packages/node/octobot_node/scheduler/encryption/task_inputs.py)
- [packages/node/octobot_node/scheduler/task_context.py](packages/node/octobot_node/scheduler/task_context.py)
- [packages/node/tests/scheduler/test_api.py](packages/node/tests/scheduler/test_api.py)
- [packages/node/tests/scheduler/test_task_context.py](packages/node/tests/scheduler/test_task_context.py)
- [packages/protocol/.openapi-generator/FILES](packages/protocol/.openapi-generator/FILES)
- [packages/protocol/docs/ExchangeAccount.md](packages/protocol/docs/ExchangeAccount.md)
- [packages/protocol/docs/Order.md](packages/protocol/docs/Order.md)
- [packages/protocol/docs/TradingType.md](packages/protocol/docs/TradingType.md)
- [packages/protocol/octobot_protocol/models/__init__.py](packages/protocol/octobot_protocol/models/__init__.py)
- [packages/protocol/octobot_protocol/models/exchange_account.py](packages/protocol/octobot_protocol/models/exchange_account.py)
- [packages/protocol/octobot_protocol/models/order.py](packages/protocol/octobot_protocol/models/order.py)
- [packages/protocol/octobot_protocol/models/trading_type.py](packages/protocol/octobot_protocol/models/trading_type.py)
- [packages/protocol/octobot_protocol_ts/models/ActionConfigurationType.ts](packages/protocol/octobot_protocol_ts/models/ActionConfigurationType.ts)
- [packages/protocol/octobot_protocol_ts/models/EvaluatorConfiguration.ts](packages/protocol/octobot_protocol_ts/models/EvaluatorConfiguration.ts)
- [packages/protocol/octobot_protocol_ts/models/StrategyConfiguration.ts](packages/protocol/octobot_protocol_ts/models/StrategyConfiguration.ts)
- [packages/protocol/octobot_protocol_ts/models/StrategyEvaluatorConfiguration.ts](packages/protocol/octobot_protocol_ts/models/StrategyEvaluatorConfiguration.ts)
- [packages/protocol/octobot_protocol_ts/models/index.ts](packages/protocol/octobot_protocol_ts/models/index.ts)
- [packages/protocol/octobot_protocol_ts/package.json](packages/protocol/octobot_protocol_ts/package.json)
- [packages/protocol/openapi.json](packages/protocol/openapi.json)
- [packages/protocol/test/test_order.py](packages/protocol/test/test_order.py)
- [packages/services/octobot_services/constants.py](packages/services/octobot_services/constants.py)
- [packages/sync/octobot_sync/chain/__init__.py](packages/sync/octobot_sync/chain/__init__.py)
- [packages/sync/octobot_sync/chain/evm.py](packages/sync/octobot_sync/chain/evm.py)
- [packages/sync/tests/test_app_helpers.py](packages/sync/tests/test_app_helpers.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/api/deps.py](packages/tentacles/Services/Interfaces/node_api_interface/api/deps.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/config.py](packages/tentacles/Services/Interfaces/node_api_interface/api/routes/config.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/login.py](packages/tentacles/Services/Interfaces/node_api_interface/api/routes/login.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/logs.py](packages/tentacles/Services/Interfaces/node_api_interface/api/routes/logs.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/nodes.py](packages/tentacles/Services/Interfaces/node_api_interface/api/routes/nodes.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/setup.py](packages/tentacles/Services/Interfaces/node_api_interface/api/routes/setup.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/tasks.py](packages/tentacles/Services/Interfaces/node_api_interface/api/routes/tasks.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/users.py](packages/tentacles/Services/Interfaces/node_api_interface/api/routes/users.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/wallets.py](packages/tentacles/Services/Interfaces/node_api_interface/api/routes/wallets.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py](packages/tentacles/Services/Interfaces/node_api_interface/node_api.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/tests/test_routes_config.py](packages/tentacles/Services/Interfaces/node_api_interface/tests/test_routes_config.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/tests/test_routes_nodes.py](packages/tentacles/Services/Interfaces/node_api_interface/tests/test_routes_nodes.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/tests/test_routes_setup.py](packages/tentacles/Services/Interfaces/node_api_interface/tests/test_routes_setup.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/tests/test_routes_wallets.py](packages/tentacles/Services/Interfaces/node_api_interface/tests/test_routes_wallets.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/tests/test_security.py](packages/tentacles/Services/Interfaces/node_api_interface/tests/test_security.py)
- [packages/tentacles/Services/Interfaces/node_web_interface/biome.json](packages/tentacles/Services/Interfaces/node_web_interface/biome.json)
- [packages/tentacles/Services/Interfaces/node_web_interface/index.html](packages/tentacles/Services/Interfaces/node_web_interface/index.html)
- [packages/tentacles/Services/Interfaces/node_web_interface/package-lock.json](packages/tentacles/Services/Interfaces/node_web_interface/package-lock.json)
- [packages/tentacles/Services/Interfaces/node_web_interface/package.json](packages/tentacles/Services/Interfaces/node_web_interface/package.json)
- [packages/tentacles/Services/Interfaces/node_web_interface/public/export-template-examples/portfolio_summary.json](packages/tentacles/Services/Interfaces/node_web_interface/public/export-template-examples/portfolio_summary.json)
- [packages/tentacles/Services/Interfaces/node_web_interface/public/export-template-examples/trade_with_fees.json](packages/tentacles/Services/Interfaces/node_web_interface/public/export-template-examples/trade_with_fees.json)
- [packages/tentacles/Services/Interfaces/node_web_interface/public/export-template-examples/transfer_detailed.json](packages/tentacles/Services/Interfaces/node_web_interface/public/export-template-examples/transfer_detailed.json)
- [packages/tentacles/Services/Interfaces/node_web_interface/public/meta-template-examples/cancel_then_trade.json](packages/tentacles/Services/Interfaces/node_web_interface/public/meta-template-examples/cancel_then_trade.json)
- [packages/tentacles/Services/Interfaces/node_web_interface/public/meta-template-examples/deposit_then_trade.json](packages/tentacles/Services/Interfaces/node_web_interface/public/meta-template-examples/deposit_then_trade.json)
- [packages/tentacles/Services/Interfaces/node_web_interface/public/meta-template-examples/wait_trade_kraken.json](packages/tentacles/Services/Interfaces/node_web_interface/public/meta-template-examples/wait_trade_kraken.json)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/components/Common/AuthLayout.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/components/Common/AuthLayout.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/components/Common/InsecureContextNotice.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/components/Common/InsecureContextNotice.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/components/Common/Logo.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/components/Common/Logo.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/components/Common/UserMenu.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/components/Common/UserMenu.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/components/OctoBots/BotAvatar.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/components/OctoBots/BotAvatar.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/components/OctoBots/BotCard.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/components/OctoBots/BotCard.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/components/OctoBots/BotGrid.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/components/OctoBots/BotGrid.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/components/OctoBots/BotsFilterBar.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/components/OctoBots/BotsFilterBar.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/components/OctoBots/SelectionToolbar.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/components/OctoBots/SelectionToolbar.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/components/OctoBots/StopAutomationDialog.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/components/OctoBots/StopAutomationDialog.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/components/Settings/WalletManagement/AddWalletDialog.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/components/Settings/WalletManagement/AddWalletDialog.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/components/Tasks/ImportSteps/ColumnMappingStep.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/components/Tasks/ImportSteps/ColumnMappingStep.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/components/Tasks/ImportSteps/EncryptStep.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/components/Tasks/ImportSteps/EncryptStep.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/components/Tasks/ImportSteps/ReviewStep.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/components/Tasks/ImportSteps/ReviewStep.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/components/ui/input.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/components/ui/input.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/hooks/useAuth.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/hooks/useAuth.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/__tests__/action-templates.test.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/__tests__/action-templates.test.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/__tests__/device-key.test.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/__tests__/device-key.test.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/__tests__/export-templates.test.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/__tests__/export-templates.test.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/__tests__/meta-templates.test.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/__tests__/meta-templates.test.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/__tests__/octochat-identity.test.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/__tests__/octochat-identity.test.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/__tests__/secure-context.test.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/__tests__/secure-context.test.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/__tests__/setup-guard.test.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/__tests__/setup-guard.test.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/action-templates.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/action-templates.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/column-detector.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/column-detector.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/export-templates.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/export-templates.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/json-path.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/json-path.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/meta-templates.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/meta-templates.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/octobots/__tests__/stop-automation.test.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/octobots/__tests__/stop-automation.test.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/octobots/stop-automation.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/octobots/stop-automation.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/octochat-identity.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/octochat-identity.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/secure-context.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/secure-context.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/setup-guard.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/setup-guard.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/main.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/main.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/routes/_layout/octobots/index.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/routes/_layout/octobots/index.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/routes/_layout/settings.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/routes/_layout/settings.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/routes/login.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/routes/login.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/routes/setup.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/routes/setup.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/routes/setup/index.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/routes/setup/index.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/utils.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/utils.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/utils/executions.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/utils/executions.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/utils/task-format.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/utils/task-format.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/utils/task-status.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/utils/task-status.ts)
- [packages/tentacles/Services/Services_bases/node_api_service/node_api.py](packages/tentacles/Services/Services_bases/node_api_service/node_api.py)
- [packages/tentacles/Services/Services_bases/node_api_service/tests/test_node_external_host.py](packages/tentacles/Services/Services_bases/node_api_service/tests/test_node_external_host.py)
- [pants-plugins/python_plugins/register.py](pants-plugins/python_plugins/register.py)
- [tests/unit_tests/community/test_wallet_backend.py](tests/unit_tests/community/test_wallet_backend.py)

</details>



The OctoBot Node Web Interface and API provide a modern, distributed management layer for OctoBot instances. Unlike the standard Flask-based web interface, the Node interface is built on a decoupled architecture using **React/Vite** for the frontend and **FastAPI** for the backend [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py:21-24](). It serves as the primary control plane for OctoBot's distributed mode, leveraging a **DBOS-based scheduler** for reliable task execution and workflow management [packages/node/octobot_node/scheduler/api.py:21-22]().

## System Architecture

The Node infrastructure is divided into a high-performance API service and a persistent task scheduler. It supports both local SQLite storage and production-grade PostgreSQL backends [packages/node/octobot_node/config.py:82-83]().

### Node Interface Components
| Component | Technology | Role |
| :--- | :--- | :--- |
| **Frontend** | React + Vite | User dashboard, bot monitoring, and configuration [packages/tentacles/Services/Interfaces/node_web_interface/package.json:1-30](). |
| **Backend API** | FastAPI | RESTful endpoints, OpenAPI generation, and Static file serving [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py:170-205](). |
| **Scheduler** | DBOS | Durable execution of bot workflows and periodic tasks [packages/node/octobot_node/scheduler/api.py:21-22](). |
| **Sync Server** | `octobot_sync` | Sharing bot configs and signals across instances via EVM wallet auth [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py:173-176](). |

### Data Flow: Interface to Execution
The following diagram illustrates how a user request flows from the React Web Interface through the FastAPI layer and into the DBOS scheduler.

**Node Request Execution Flow**
```mermaid
graph TD
    subgraph "Frontend Space (React/Vite)"
        UI["BotGrid.tsx"]
        ST["SettingsLayout.tsx"]
        OpenAPI_BASE["OpenAPI.BASE (main.tsx)"]
        OpenAPI_USERNAME["OpenAPI.USERNAME (main.tsx)"]
        OpenAPI_PASSWORD["OpenAPI.PASSWORD (main.tsx)"]
    end

    subgraph "API Space (FastAPI)"
        NodeApiInterface_create_app["NodeApiInterface.create_app()"]
        APIRouter_tasks["APIRouter(tags=['tasks'])"]
        APIRouter_nodes["APIRouter(tags=['nodes'])"]
        APIRouter_config["APIRouter(tags=['config'])"]
        CORSMiddleware["CORSMiddleware"]
        UvicornServer["uvicorn.Server"]
    end

    subgraph "Scheduler Space (DBOS)"
        SCHEDULER_INSTANCE["octobot_node.scheduler.SCHEDULER.INSTANCE"]
        initialize_scheduler["initialize_scheduler()"]
        internal_trading_signals["internal_trading_signals"]
        get_node_status["get_node_status()"]
        get_task_metrics["get_task_metrics()"]
        trigger_task["trigger_task()"]
    end

    UI -- "GET /tasks" --> APIRouter_tasks
    UI -- "POST /tasks" --> APIRouter_tasks
    ST -- "GET /nodes/status" --> APIRouter_nodes
    ST -- "GET /config/octochat" --> APIRouter_config
    OpenAPI_BASE -- "Configures API base URL" --> NodeApiInterface_create_app
    OpenAPI_USERNAME -- "Provides username for Basic Auth" --> APIRouter_tasks
    OpenAPI_PASSWORD -- "Provides password for Basic Auth" --> APIRouter_tasks
    NodeApiInterface_create_app -- "Mounts API routes" --> APIRouter_tasks
    NodeApiInterface_create_app -- "Mounts API routes" --> APIRouter_nodes
    NodeApiInterface_create_app -- "Mounts API routes" --> APIRouter_config
    NodeApiInterface_create_app -- "Adds CORS middleware" --> CORSMiddleware
    NodeApiInterface_create_app -- "Passed to" --> UvicornServer
    UvicornServer -- "Serves HTTP requests" --> NodeApiInterface_create_app
    NodeApiInterface_create_app -- "Lifespan event: initializes" --> initialize_scheduler
    initialize_scheduler -- "Subscribes consumer" --> internal_trading_signals
    APIRouter_nodes -- "Calls" --> get_node_status
    APIRouter_tasks -- "Calls" --> get_task_metrics
    APIRouter_tasks -- "Calls" --> trigger_task
    get_node_status -- "Reads" --> SCHEDULER_INSTANCE
    get_task_metrics -- "Reads" --> SCHEDULER_INSTANCE
    trigger_task -- "Interacts with" --> SCHEDULER_INSTANCE
```
Sources: [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py:87-120](), [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py:170-205](), [packages/tentacles/Services/Interfaces/node_web_interface/src/routes/_layout/octobots/index.tsx:18-95](), [packages/tentacles/Services/Interfaces/node_web_interface/src/routes/_layout/settings.tsx:7-9](), [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/tasks.py:42-58](), [packages/node/octobot_node/scheduler/api.py:34-61](), [packages/node/octobot_node/scheduler/api.py:75-117]()

## Node API Service

The `NodeApiInterface` is a dedicated OctoBot interface that initializes the Node environment. It manages configuration synchronization and serves the Single Page Application (SPA) [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py:65-82]().

### Key Functions
- **`_async_run()`**: Configures the host and port from `NodeApiService`, sets up DBOS database paths (SQLite or Postgres), and starts the Uvicorn server [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py:87-132](). It also handles CORS configuration based on `NodeApiService` settings [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py:108-120]().
- **`create_app()`**: Constructs the FastAPI application with a custom unique ID generator for OpenAPI (`custom_generate_unique_id`), includes the main API router, and mounts the `octobot_sync` server [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py:170-176]().
- **Static File Mounting**: Serves the React `dist` directory. It mounts `/app/assets` for static resources and provides a catch-all for `/app/{path:path}` to support client-side routing via `FileResponse` [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py:182-205]().

Sources: [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py:58-205](), [packages/tentacles/Services/Services_bases/node_api_service/node_api.py:105-129]()

## DBOS-Based Scheduler & API

The scheduler provides reliable, stateful workflows. The API allows managing these workflows and their associated logs.

### Task and Bot Management
The Node API provides comprehensive management of "OctoBots" (tasks/workflows):
- **Workflow Status**: Tasks transition through states: `pending`, `scheduled`, `periodic`, `running`, `completed`, or `failed` [packages/node/octobot_node/models.py:37-44]().
- **User Actions**: Operations like creating or stopping automations are handled via `UserAction` payloads [packages/node/octobot_node/scheduler/api.py:71-72]().
- **Task Metrics**: The `get_task_metrics` function provides counts of pending, scheduled, and completed tasks, optionally filtered by `user_id` [packages/node/octobot_node/scheduler/api.py:75-117]().
- **Task Creation**: The `/tasks` endpoint allows creating new tasks, which are then triggered by `octobot_node.scheduler.tasks.trigger_task` [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/tasks.py:42-58]().
- **Task Listing**: The `/tasks` GET endpoint retrieves a paginated list of tasks, filtering by `user_id` if the current user is not a superuser [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/tasks.py:80-92]().
- **Task Deletion**: The `/tasks` DELETE endpoint allows deleting tasks, with ownership checks for non-superuser accounts [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/tasks.py:113-135]().
- **Task Cancellation**: The `/tasks/cancel` endpoint allows cancelling tasks, also with ownership checks [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/tasks.py:141-159]().
- **Action Templates**: The UI uses templates to define schemas for actions like `trade`, `loop`, or `transfer`, including fuzzy aliases for CSV auto-mapping [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/action-templates.ts:234-276]().

Sources: [packages/node/octobot_node/models.py:37-44](), [packages/node/octobot_node/scheduler/api.py:71-117](), [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/tasks.py:42-159](), [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/action-templates.ts:1-276]()

## Security & Authentication

The Node interface uses a wallet-centric security model. Authentication is required for all management endpoints.

### Authentication Protocol
- **User ID Mapping**: The `evm_to_user_id` function maps an EVM address (used as username) to a user ID for internal scheduler operations [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/tasks.py:52-52]().
- **Encryption**: The Node supports server-side encryption of task content using RSA and ECDSA keys [packages/node/octobot_node/config.py:90-93](). The `/server-public-keys` endpoint provides the public components for client-side encryption [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/tasks.py:61-72]().
- **Export Decryption**: The `/export-results` endpoint allows batch-decryption of completed task results using the server's private keys [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/tasks.py:105-111]().

Sources: [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/tasks.py:52-111](), [packages/node/octobot_node/config.py:90-107]()

## Code Entity Mapping

The following diagram bridges the gap between high-level Node concepts and the specific classes/functions implementing them.

**Code Entity Map**
```mermaid
classDiagram
    class NodeApiInterface {
        +create_app()
        +_async_run()
    }
    class NodeApiService {
        +prepare()
        +get_is_enabled()
        +get_bind_host()
        +get_bind_port()
        +get_node_sqlite_file()
        +get_node_postgres_url()
        +get_backend_cors_origins()
    }
    class Settings {
        +SCHEDULER_POSTGRES_URL
        +SCHEDULER_SQLITE_FILE
        +IS_MASTER_MODE
        +CONSUMER_ONLY
        +TASKS_SERVER_RSA_PRIVATE_KEY
        +is_node_side_encryption_enabled
    }
    class NodeApiRouterTasks {
        +create_tasks()
        +get_server_public_keys()
        +get_metrics()
        +get_tasks()
        +export_results()
        +delete_tasks()
        +cancel_tasks()
    }
    class NodeSchedulerApi {
        +get_node_status()
        +get_task_metrics()
        +get_automation_states()
        +list_user_actions()
    }
    class ReactFrontendRoutes {
        +BotsIndex
        +SettingsLayout
        +BotCard
    }
    class OctoBotNodeModels {
        +Task
        +Execution
        +Node
        +TaskStatus
    }

    NodeApiInterface "1" -- "1" NodeApiService : uses config from
    NodeApiInterface "1" -- "1" Settings : reads
    NodeApiInterface "1" -- "1" NodeApiRouterTasks : mounts
    NodeApiRouterTasks "1" -- "1" NodeSchedulerApi : calls
    NodeApiRouterTasks "1" -- "1" Settings : reads encryption keys
    NodeSchedulerApi "1" -- "1" Settings : reads node mode
    NodeSchedulerApi "1" -- "1" OctoBotNodeModels : returns
    ReactFrontendRoutes "1" -- "1" NodeApiRouterTasks : fetches data from
    OctoBotNodeModels "1" -- "1" NodeSchedulerApi : defines data structures
```
Sources: [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py:170-176](), [packages/tentacles/Services/Services_bases/node_api_service/node_api.py:32-40](), [packages/node/octobot_node/config.py:60-107](), [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/tasks.py:36-160](), [packages/node/octobot_node/scheduler/api.py:34-117](), [packages/tentacles/Services/Interfaces/node_web_interface/src/routes/_layout/octobots/index.tsx:97-118](), [packages/node/octobot_node/models.py:26-91]()

---

# Page: Automation System

# Automation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [octobot/automation/__init__.py](octobot/automation/__init__.py)
- [octobot/automation/automation.py](octobot/automation/automation.py)
- [packages/flow/octobot_flow/entities/__init__.py](packages/flow/octobot_flow/entities/__init__.py)
- [packages/flow/octobot_flow/entities/automations/__init__.py](packages/flow/octobot_flow/entities/automations/__init__.py)
- [packages/flow/octobot_flow/entities/automations/automation_details.py](packages/flow/octobot_flow/entities/automations/automation_details.py)
- [packages/flow/octobot_flow/entities/automations/octobot_process_state.py](packages/flow/octobot_flow/entities/automations/octobot_process_state.py)
- [packages/flow/octobot_flow/entities/community/trading_signal.py](packages/flow/octobot_flow/entities/community/trading_signal.py)
- [packages/flow/octobot_flow/repositories/community/__init__.py](packages/flow/octobot_flow/repositories/community/__init__.py)
- [packages/flow/octobot_flow/repositories/community/trading_signals_channel.py](packages/flow/octobot_flow/repositories/community/trading_signals_channel.py)
- [packages/protocol/docs/AutomationConfiguration.md](packages/protocol/docs/AutomationConfiguration.md)
- [packages/protocol/octobot_protocol/models/automation_configuration.py](packages/protocol/octobot_protocol/models/automation_configuration.py)

</details>



The OctoBot Automation System is a flexible engine designed to execute specific tasks based on market events or bot states. It allows users and developers to define "If-This-Then-That" logic within the trading environment, enabling automated responses such as stopping trading when a loss threshold is hit, sending notifications based on price movements, or mirroring accounts.

The system is built on a modular architecture where each automation consists of a **Trigger**, optional **Conditions**, and one or more **Actions**. These components are implemented as tentacles, allowing for easy extension of the automation capabilities.

### Automation Engine Overview

The core of the system is the `Automation` class [octobot/automation/automation.py:48-55](), which manages the lifecycle of all configured automations. It is responsible for loading configurations, initializing the necessary tentacle instances, and managing the asynchronous tasks that monitor for trigger events.

In advanced or distributed deployments (such as the OctoBot Node), the execution logic is orchestrated by the `AutomationDetails` entity [packages/flow/octobot_flow/entities/automations/automation_details.py:25-34](), which bundles an `ActionsDAG` [packages/flow/octobot_flow/entities/actions/actions_dag.py:1-20]() defining the workflow, along with account elements and execution state. The system can also respond to internal community events via the `TradingSignal` model [packages/flow/octobot_flow/entities/community/trading_signal.py:7-11]().

#### System Flow Diagram
The following diagram illustrates how the `Automation` class orchestrates the interaction between triggers, conditions, and actions, and how it maps to the underlying `octobot_flow` execution logic used in distributed modes.

**Automation Execution Flow**
```mermaid
graph TD
    subgraph "OctoBot Core Loop (Standard Mode)"
        A["[Automation]._run_automation()"] --> B["[AbstractTriggerEvent].wait_for_event()"]
        B --> C{"Event Triggered?"}
        C -- "Yes" --> D["[AbstractCondition].check_condition()"]
        D -- "All Conditions Met" --> E["[AbstractAction].execute()"]
        E --> B
        D -- "Condition Failed" --> B
    end

    subgraph "Flow Execution Engine (Node Mode)"
        F["[AutomationDetails]"] --> G["[ActionsDAG]"]
        G --> H["[octobot_flow] Execution"]
        H -- "Re-Schedule" --> F
    end

    subgraph "Data Entities Mapping"
        direction LR
        AE["Automation Class"] --- A
        ATE["AbstractTriggerEvent"] --- B
        AC["AbstractCondition"] --- D
        AA["AbstractAction"] --- E
        AD["AutomationDetails"] --- F
        DAG["ActionsDAG"] --- G
    end
```
Sources: [octobot/automation/automation.py:107-112](), [octobot/automation/automation.py:228-251](), [packages/flow/octobot_flow/entities/automations/automation_details.py:25-42](), [packages/flow/octobot_flow/entities/actions/actions_dag.py:1-20]()

---

### Key Components

The automation engine utilizes a structured data model to represent and execute logic:

| Component | Class / Base Class | Role |
| :--- | :--- | :--- |
| **Automation Manager** | `Automation` | Manages lifecycle (`start`, `stop`, `restart`) of tasks in standard mode [octobot/automation/automation.py:48](). |
| **Automation Logic** | `AutomationDetails` | Groups a trigger, conditions, and an `ActionsDAG` [octobot/automation/automation.py:36-40]() [packages/flow/octobot_flow/entities/automations/automation_details.py:25-42](). |
| **Trigger Event** | `AbstractTriggerEvent` | Defines the event that starts the automation (e.g., price change, timer) [octobot/automation/bases/abstract_trigger_event.py:1-10](). |
| **Condition** | `AbstractCondition` | Optional check performed after a trigger [octobot/automation/bases/abstract_condition.py:1-10](). |
| **Action** | `AbstractAction` | Task executed when trigger and conditions are met [octobot/automation/bases/abstract_action.py:1-10](). |
| **Configuration** | `AutomationConfiguration` | Protocol model for defining automation metadata and account references [packages/protocol/octobot_protocol/models/automation_configuration.py:29-40](). |

For a deep dive into the class hierarchy and the task execution loop, see **[Automation Architecture](#10.1)**.

---

### Configuration and Tentacles

Automations are configured via the OctoBot interface and stored in the bot's configuration. Each step of an automation (Trigger, Condition, Action) is a specific type of tentacle.

- **Loading:** The `Automation` class uses `tentacles_management` to discover available steps [octobot/automation/automation.py:141-150]().
- **User Inputs:** Each automation step can define its own required parameters which are gathered via `init_user_inputs` [octobot/automation/automation.py:174-180]().
- **Persistence:** Configurations are managed through the `tentacles_manager_api` to ensure they persist across bot restarts [octobot/automation/automation.py:124-132]().
- **Execution State:** The `AutomationState` entity tracks the current progress and state of a flow-based automation [packages/flow/octobot_flow/entities/automations/automation_state.py:1-15]().
- **Process Management:** In distributed environments, `OctobotProcessState` is used to track the status of child processes managed by automations [packages/flow/octobot_flow/entities/automations/octobot_process_state.py:10-26]().

#### Configuration Mapping
The following diagram maps the high-level automation concepts to their implementation in the tentacles system and the protocol layer.

**Automation Entity Mapping**
```mermaid
classDiagram
    class "AbstractTentacle" {
        <<Interface>>
    }
    class "Automation" {
        +automation_tasks: list
        +automation_details: list
        +start()
        +stop()
    }
    class "AutomationStep" {
        +get_name()
        +get_description()
    }
    class "AutomationConfiguration" {
        +id: str
        +strategy: StrategyReference
        +accounts: list
    }
    class "AutomationDetails" {
        +metadata: AutomationMetadata
        +actions_dag: ActionsDAG
        +exchange_account_elements: ExchangeAccountElements
    }

    "AbstractTentacle" <|-- "Automation"
    "AutomationStep" <|-- "AbstractTriggerEvent"
    "AutomationStep" <|-- "AbstractCondition"
    "AutomationStep" <|-- "AbstractAction"
    "Automation" ..> "AutomationStep" : manages
    "AutomationConfiguration" ..> "AutomationDetails" : configures
```
Sources: [octobot/automation/automation.py:48-55](), [octobot/automation/automation.py:151-164](), [packages/protocol/octobot_protocol/models/automation_configuration.py:29-40](), [packages/flow/octobot_flow/entities/automations/automation_details.py:25-42]()

---

### Built-in Capabilities

OctoBot comes with several pre-defined automation components and sophisticated communication mechanisms:

- **Triggers:** Periodic checks (time-based), price threshold crossings, and profitability changes.
- **Actions:** Notification dispatch (Telegram/Web), order cancellation, and stopping the trading engine.
- **Internal Signaling:** The `TradingSignalsChannel` allows the automation system to produce or consume internal signals [packages/flow/octobot_flow/repositories/community/trading_signals_channel.py:22-26]().
- **Community Integration:** Automations can be linked to `CommunityRepository` for authentication and custom community actions [packages/flow/octobot_flow/repositories/community/community_repository.py:1-15]().
- **Process Control:** The `is_run_octobot_process_dsl_action` utility identifies actions that manage independent OctoBot process lifecycles [packages/flow/octobot_flow/entities/automations/octobot_process_state.py:42-49]().

For a complete list of available triggers and actions and their configuration parameters, see **[Built-in Triggers, Conditions & Actions](#10.2)**.

---
**Sources:**
- [octobot/automation/automation.py:1-251]()
- [octobot/automation/__init__.py:1-41]()
- [packages/flow/octobot_flow/entities/automations/automation_details.py:1-57]()
- [packages/flow/octobot_flow/entities/automations/octobot_process_state.py:1-64]()
- [packages/protocol/octobot_protocol/models/automation_configuration.py:1-112]()
- [packages/flow/octobot_flow/repositories/community/trading_signals_channel.py:1-58]()

---

# Page: Automation Architecture

# Automation Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [octobot/automation/__init__.py](octobot/automation/__init__.py)
- [octobot/automation/automation.py](octobot/automation/automation.py)
- [packages/copy/octobot_copy/constants.py](packages/copy/octobot_copy/constants.py)
- [packages/flow/octobot_flow/entities/__init__.py](packages/flow/octobot_flow/entities/__init__.py)
- [packages/flow/octobot_flow/entities/actions/action_details.py](packages/flow/octobot_flow/entities/actions/action_details.py)
- [packages/flow/octobot_flow/entities/automations/__init__.py](packages/flow/octobot_flow/entities/automations/__init__.py)
- [packages/flow/octobot_flow/entities/automations/automation_details.py](packages/flow/octobot_flow/entities/automations/automation_details.py)
- [packages/flow/octobot_flow/entities/automations/octobot_process_state.py](packages/flow/octobot_flow/entities/automations/octobot_process_state.py)
- [packages/flow/octobot_flow/entities/community/trading_signal.py](packages/flow/octobot_flow/entities/community/trading_signal.py)
- [packages/flow/octobot_flow/enums.py](packages/flow/octobot_flow/enums.py)
- [packages/flow/octobot_flow/jobs/automation_runner_job.py](packages/flow/octobot_flow/jobs/automation_runner_job.py)
- [packages/flow/octobot_flow/logic/actions/actions_executor.py](packages/flow/octobot_flow/logic/actions/actions_executor.py)
- [packages/flow/octobot_flow/logic/configuration/automation_configuration_updater.py](packages/flow/octobot_flow/logic/configuration/automation_configuration_updater.py)
- [packages/flow/octobot_flow/parsers/actions_dag_parser.py](packages/flow/octobot_flow/parsers/actions_dag_parser.py)
- [packages/flow/octobot_flow/repositories/community/__init__.py](packages/flow/octobot_flow/repositories/community/__init__.py)
- [packages/flow/octobot_flow/repositories/community/trading_signals_channel.py](packages/flow/octobot_flow/repositories/community/trading_signals_channel.py)
- [packages/flow/octobot_flow/repositories/exchange/exchange_context_mixin.py](packages/flow/octobot_flow/repositories/exchange/exchange_context_mixin.py)
- [packages/flow/tests/functionnal_tests/__init__.py](packages/flow/tests/functionnal_tests/__init__.py)
- [packages/flow/tests/functionnal_tests/actions_reset/test_exchange_actions_reset.py](packages/flow/tests/functionnal_tests/actions_reset/test_exchange_actions_reset.py)
- [packages/flow/tests/functionnal_tests/blockchains_actions/test_no_exchange_action.py](packages/flow/tests/functionnal_tests/blockchains_actions/test_no_exchange_action.py)
- [packages/flow/tests/functionnal_tests/blockchains_actions/test_simulator_blockchain_actions.py](packages/flow/tests/functionnal_tests/blockchains_actions/test_simulator_blockchain_actions.py)
- [packages/flow/tests/functionnal_tests/exchanges_actions/test_authenticated_exchange_actions.py](packages/flow/tests/functionnal_tests/exchanges_actions/test_authenticated_exchange_actions.py)
- [packages/flow/tests/functionnal_tests/exchanges_actions/test_simulated_exchange_actions.py](packages/flow/tests/functionnal_tests/exchanges_actions/test_simulated_exchange_actions.py)
- [packages/flow/tests/functionnal_tests/state_initialization/test_start_with_empty_state.py](packages/flow/tests/functionnal_tests/state_initialization/test_start_with_empty_state.py)
- [packages/flow/tests/functionnal_tests/trading_modes_actions/authenticated/test_authenticated_grid_trading_mode_action.py](packages/flow/tests/functionnal_tests/trading_modes_actions/authenticated/test_authenticated_grid_trading_mode_action.py)
- [packages/flow/tests/functionnal_tests/trading_modes_actions/simulator/test_index_trading_mode_action.py](packages/flow/tests/functionnal_tests/trading_modes_actions/simulator/test_index_trading_mode_action.py)
- [packages/flow/tests/parsers/test_actions_dag_parser.py](packages/flow/tests/parsers/test_actions_dag_parser.py)
- [packages/protocol/docs/AutomationConfiguration.md](packages/protocol/docs/AutomationConfiguration.md)
- [packages/protocol/octobot_protocol/models/automation_configuration.py](packages/protocol/octobot_protocol/models/automation_configuration.py)
- [packages/tentacles/Meta/DSL_operators/exchange_operators/exchange_personal_data_operators/copy_exchange_account_operators.py](packages/tentacles/Meta/DSL_operators/exchange_operators/exchange_personal_data_operators/copy_exchange_account_operators.py)
- [packages/trading/octobot_trading/modes/mode_dsl_factory.py](packages/trading/octobot_trading/modes/mode_dsl_factory.py)
- [packages/trading/tests/modes/test_mode_dsl_factory.py](packages/trading/tests/modes/test_mode_dsl_factory.py)

</details>



The OctoBot Automation system provides a flexible framework for executing specific actions based on market events or bot states. It follows a "Trigger-Condition-Action" pattern and has been expanded to support complex, Directed Acyclic Graph (DAG) based execution via the `octobot_flow` package.

## Core Components

The architecture is built around the `Automation` class, which manages multiple automation tasks. Each task is defined by an `AutomationDetails` object.

### Automation Class
The `Automation` class is a specialized tentacle that acts as the orchestrator for all active automations. It is responsible for:
*   Loading automation configurations from the tentacles setup [octobot/automation/automation.py:61-67]().
*   Initializing the automation task lifecycle [octobot/automation/automation.py:74-82]().
*   Managing the execution loop for each configured automation [octobot/automation/automation.py:107-112]().

### AutomationDetails
This data class encapsulates the logic for a single automation instance. It holds references to:
*   **Trigger Event**: The event that initiates the automation check.
*   **Conditions**: A list of requirements that must be met after the trigger fires.
*   **Actions**: The operations to perform if all conditions are satisfied.

[octobot/automation/automation.py:36-45]()

### Component Hierarchy Diagram
This diagram maps the high-level automation concepts to their respective code entities.

```mermaid
classDiagram
    class "Automation" as Automation {
        +list automation_tasks
        +list automation_details
        +start()
        +stop()
        +_run_automation()
    }
    class "AutomationDetails" as AutomationDetails {
        +AbstractTriggerEvent trigger_event
        +list conditions
        +list actions
    }
    class "AutomationStep" as AutomationStep {
        <<abstract>>
        +get_name()
        +get_description()
    }
    class "AbstractTriggerEvent" as AbstractTriggerEvent {
        <<abstract>>
        +wait_for_event()
    }
    class "AbstractCondition" as AbstractCondition {
        <<abstract>>
        +check_condition()
    }
    class "AbstractAction" as AbstractAction {
        <<abstract>>
        +execute()
    }

    Automation "1" *-- "many" AutomationDetails : "manages"
    AutomationDetails "1" o-- "1" AbstractTriggerEvent : "triggers on"
    AutomationDetails "1" o-- "many" AbstractCondition : "validates"
    AutomationDetails "1" o-- "many" AbstractAction : "executes"
    AutomationStep <|-- AbstractTriggerEvent
    AutomationStep <|-- AbstractCondition
    AutomationStep <|-- AbstractAction
```
Sources: [octobot/automation/automation.py:36-70](), [octobot/automation/automation.py:24-27]()

---

## Automation Task Lifecycle

Each automation runs in its own asynchronous task managed by the `Automation` class. The lifecycle follows a continuous loop until the bot is stopped or the automation is disabled.

### Execution Flow
1.  **Wait for Trigger**: The task calls `trigger_event.wait_for_event()`. This is an async call that suspends the task until the specific trigger criteria (e.g., price hit, time elapsed) are met [octobot/automation/automation.py:220]().
2.  **Verify Conditions**: Once triggered, the system iterates through all associated `AbstractCondition` objects. If any condition returns `False`, the execution for this cycle is aborted [octobot/automation/automation.py:224-228]().
3.  **Execute Actions**: If all conditions pass, the system executes every `AbstractAction` defined for that automation [octobot/automation/automation.py:230-231]().
4.  **Loop**: The task returns to the "Wait for Trigger" state [octobot/automation/automation.py:218]().

### Task Execution Diagram
The following diagram illustrates the internal logic of the `_run_automation` function.

```mermaid
stateDiagram-v2
    [*] --> WaitForTrigger: "_run_automation()"
    WaitForTrigger --> CheckConditions: "wait_for_event() completes"
    CheckConditions --> ExecuteActions: "All conditions == True"
    CheckConditions --> WaitForTrigger: "Any condition == False"
    ExecuteActions --> WaitForTrigger: "All actions executed"
    WaitForTrigger --> [*]: "task.cancel() / stop()"
```
Sources: [octobot/automation/automation.py:216-241](), [octobot/automation/automation.py:116-122]()

---

## DAG-Based Action Execution (octobot_flow)

Advanced automations utilize the `octobot_flow` package to execute a Directed Acyclic Graph (DAG) of actions. This allows for complex logic, including sequential dependencies, "wait" states, and conditional loops.

### ActionsExecutor and DSLExecutor
The `ActionsExecutor` is responsible for iterating through a list of actions [octobot_flow/logic/actions/actions_executor.py:20-40](). It uses a `DSLExecutor` to interpret and run individual actions, which may be scripted using OctoBot's Domain Specific Language (DSL) [octobot_flow/logic/actions/actions_executor.py:43-47]().

Individual actions are encapsulated in `AbstractActionDetails` or its subclasses like `DSLScriptActionDetails` and `ConfiguredActionDetails` [octobot_flow/entities/actions/action_details.py:24-153]().

### Re-calling and DAG Resets
Actions can return a `ReCallingOperatorResult`, which triggers a DAG reset or a scheduled re-execution [octobot_flow/logic/actions/actions_executor.py:81-84](). 
*   **Reset**: If an action requires a reset to a previous node in the DAG, `_reset_dag_to` is called [octobot_flow/logic/actions/actions_executor.py:65-66]().
*   **Wait/Scheduled Execution**: If an action (like a `WaitOperator`) returns a waiting time, the `ActionsExecutor` calculates the `next_execution_scheduled_to` timestamp [octobot_flow/logic/actions/actions_executor.py:68-70]().

### AutomationJob Lifecycle
The `AutomationJob` (and its runner `AutomationRunnerJob`) handles the environment setup for these flow-based automations:
1.  **Initialization**: Checks if an initialization run is required (e.g., to configure exchange details) [packages/flow/octobot_flow/jobs/automation_runner_job.py:49-51]().
2.  **Action Fetching**: Resolves DSL scripts and fetches executable actions from the state [packages/flow/octobot_flow/jobs/automation_runner_job.py:39-41]().
3.  **Execution**: Calls `_execute_actions` to trigger the `ActionsExecutor` [packages/flow/octobot_flow/jobs/automation_runner_job.py:60]().
4.  **Post-Execution**: Synchronizes elements like trades and handles post-iteration tasks like stopping the automation if requested [packages/flow/octobot_flow/jobs/automation_runner_job.py:61-71]().

### Flow Execution Diagram
```mermaid
sequenceDiagram
    participant Job as "AutomationRunnerJob"
    participant Exec as "ActionsExecutor"
    participant DSL as "DSLExecutor"
    participant State as "AutomationState"

    Job->>Exec: "execute()"
    loop "For each Action"
        Exec->>DSL: "_execute_action(action)"
        DSL-->>Exec: "action.result"
        Exec->>Exec: "_handle_execution_result()"
        Note over Exec: "Check for ReCallingOperatorResult"
        alt "Reset Required"
            Exec->>Exec: "_reset_dag_to(recall_details)"
        end
    end
    Exec-->>Job: "executed_actions"
    Job->>Job: "_fetch_trades_after_execution_if_needed()"
```
Sources: [packages/flow/octobot_flow/jobs/automation_runner_job.py:49-71](), [packages/flow/octobot_flow/logic/actions/actions_executor.py:42-61](), [packages/flow/octobot_flow/logic/actions/actions_executor.py:75-93]()

---

## Base Classes for Implementation

The system is designed for extensibility via the following base classes:

| Class | Purpose | Key Method |
| :--- | :--- | :--- |
| `AbstractTriggerEvent` | Defines when an automation should start checking its conditions. | `wait_for_event()` |
| `AbstractCondition` | Defines a requirement (e.g., "Is the bot in live trading mode?"). | `check_condition()` |
| `AbstractAction` | Defines the operation to perform (e.g., "Cancel all orders"). | `execute()` |
| `ActionsDAGParser` | Parses the list of actions and dependencies into a executable format. | `__post_init__()` |
| `AbstractActionDetails` | Base dataclass for all action execution metadata (results, dependencies, execution time). | `complete()` |
| `ActionDependency` | Defines a relationship where an action depends on the result of another. | `N/A` |

Sources: [octobot/automation/automation.py:24-26](), [packages/flow/octobot_flow/parsers/actions_dag_parser.py:54-119](), [packages/flow/octobot_flow/entities/actions/action_details.py:13-51]()

---

## Configuration and Loading

Automations are loaded from the `tentacles_setup_config`. The `Automation` class dynamically discovers available steps using the `tentacles_management` utility.

### Dynamic Discovery
The `_all_possible_steps` method scans for all classes inheriting from the base step classes that are not abstract [octobot/automation/automation.py:141-150](). This allows new automation tentacles to be added simply by creating new classes in the appropriate directories.

### Loading Sequence
1.  **Initialization**: `initialize()` is called by the OctoBot lifecycle [octobot/automation/automation.py:74]().
2.  **Config Retrieval**: `get_tentacle_config` fetches the user-defined automations from the configuration [octobot/automation/automation.py:102-103]().
3.  **Step Mapping**: `_create_automation_details()` maps the string identifiers in the config to actual class instances [octobot/automation/automation.py:177-214]().
4.  **Task Creation**: For each detail object, an `asyncio.Task` is created running `_run_automation` [octobot/automation/automation.py:109-112]().

### Data Flow: Configuration to Execution
```mermaid
graph TD
    Config["tentacles_setup_config"] -->|Load| AutomationClass["Automation Instance"]
    AutomationClass -->|Parse| DetailObj["AutomationDetails"]
    DetailObj -->|Instantiate| Trig["AbstractTriggerEvent"]
    DetailObj -->|Instantiate| Cond["AbstractCondition"]
    DetailObj -->|Instantiate| Act["AbstractAction"]
    
    Trig -->|Fires| Runner["_run_automation loop"]
    Runner -->|Checks| Cond
    Cond -->|If Valid| Act

    Config -->|Flow Config| FlowState["AutomationState"]
    FlowState -->|Run| Job["AutomationRunnerJob"]
    Job -->|Execute| ActionsExecutor["ActionsExecutor"]
```
Sources: [octobot/automation/automation.py:98-115](), [octobot/automation/automation.py:177-214](), [packages/flow/octobot_flow/jobs/automation_runner_job.py:27-41]()

---

# Page: Built-in Triggers, Conditions & Actions

# Built-in Triggers, Conditions & Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [octobot/automation/__init__.py](octobot/automation/__init__.py)
- [octobot/automation/automation.py](octobot/automation/automation.py)
- [packages/commons/octobot_commons/dsl_interpreter/operators/re_callable_operator_mixin.py](packages/commons/octobot_commons/dsl_interpreter/operators/re_callable_operator_mixin.py)
- [packages/commons/octobot_commons/errors.py](packages/commons/octobot_commons/errors.py)
- [packages/commons/tests/dsl_interpreter/operators/test_re_callable_operator_mixin.py](packages/commons/tests/dsl_interpreter/operators/test_re_callable_operator_mixin.py)
- [packages/flow/octobot_flow/entities/actions/actions_dag.py](packages/flow/octobot_flow/entities/actions/actions_dag.py)
- [packages/flow/octobot_flow/entities/automations/post_iteration_actions_details.py](packages/flow/octobot_flow/entities/automations/post_iteration_actions_details.py)
- [packages/flow/tests/entities/automations/test_octobot_process_state.py](packages/flow/tests/entities/automations/test_octobot_process_state.py)
- [packages/flow/tests/functionnal_tests/actions_reset/test_exchange_actions_split_by_wait.py](packages/flow/tests/functionnal_tests/actions_reset/test_exchange_actions_split_by_wait.py)
- [packages/flow/tests/functionnal_tests/automation_management/test_stop_automation.py](packages/flow/tests/functionnal_tests/automation_management/test_stop_automation.py)
- [packages/flow/tests/functionnal_tests/octobot_process_actions/octobot_process_functional_shared.py](packages/flow/tests/functionnal_tests/octobot_process_actions/octobot_process_functional_shared.py)
- [packages/flow/tests/functionnal_tests/octobot_process_actions/test_octobot_process_edit_config.py](packages/flow/tests/functionnal_tests/octobot_process_actions/test_octobot_process_edit_config.py)
- [packages/flow/tests/functionnal_tests/octobot_process_actions/test_octobot_process_start.py](packages/flow/tests/functionnal_tests/octobot_process_actions/test_octobot_process_start.py)
- [packages/node/octobot_node/scheduler/user_actions/user_actions_executor/automation/create_automation.py](packages/node/octobot_node/scheduler/user_actions/user_actions_executor/automation/create_automation.py)
- [packages/node/octobot_node/scheduler/user_actions/user_actions_executor/util/action_details_factory.py](packages/node/octobot_node/scheduler/user_actions/user_actions_executor/util/action_details_factory.py)
- [packages/node/tests/protocol/test_automations.py](packages/node/tests/protocol/test_automations.py)
- [packages/node/tests/protocol/util/test_privacy_filter.py](packages/node/tests/protocol/util/test_privacy_filter.py)
- [packages/node/tests/scheduler/user_actions/user_actions_executor/automation/test_create_automation.py](packages/node/tests/scheduler/user_actions/user_actions_executor/automation/test_create_automation.py)
- [packages/node/tests/scheduler/user_actions/user_actions_executor/automation/test_stop_automation.py](packages/node/tests/scheduler/user_actions/user_actions_executor/automation/test_stop_automation.py)
- [packages/node/tests/scheduler/user_actions/user_actions_executor/util/test_action_details_factory.py](packages/node/tests/scheduler/user_actions/user_actions_executor/util/test_action_details_factory.py)
- [packages/tentacles/Meta/DSL_operators/automation_operators/__init__.py](packages/tentacles/Meta/DSL_operators/automation_operators/__init__.py)
- [packages/tentacles/Meta/DSL_operators/automation_operators/automation_management.py](packages/tentacles/Meta/DSL_operators/automation_operators/automation_management.py)
- [packages/tentacles/Meta/DSL_operators/octobot_process_operators/octobot_process_ops.py](packages/tentacles/Meta/DSL_operators/octobot_process_operators/octobot_process_ops.py)
- [packages/tentacles/Meta/DSL_operators/octobot_process_operators/tests/test_octobot_process_ops.py](packages/tentacles/Meta/DSL_operators/octobot_process_operators/tests/test_octobot_process_ops.py)
- [packages/tentacles/Meta/DSL_operators/python_std_operators/base_resetting_operators.py](packages/tentacles/Meta/DSL_operators/python_std_operators/base_resetting_operators.py)
- [packages/tentacles/Meta/DSL_operators/python_std_operators/tests/test_base_resetting_operators.py](packages/tentacles/Meta/DSL_operators/python_std_operators/tests/test_base_resetting_operators.py)

</details>



This page documents the standard automation components available in OctoBot. The automation system allows users to define custom workflows by combining **Trigger Events** (when to start), **Conditions** (validation rules), and **Actions** (what to execute). These components are implemented as specialized tentacles within the `Automation` category or as parts of the `octobot_flow` DAG-based execution engine.

## System Overview

The automation engine bridges user-defined configurations to executable code entities. In the current architecture, automations are managed via the `AutomationJob` and `AutomationRunnerJob`, which coordinate the lifecycle of triggers and actions [packages/flow/octobot_flow/jobs/automation_job.py:27-32]().

### Automation Data Flow
The system uses a Directed Acyclic Graph (DAG) of actions defined in the `ActionsDAGParser`. This parser handles complex dependencies, including simulated portfolios and exchange-specific parameters [packages/flow/octobot_flow/parsers/actions_dag_parser.py:54-107]().

**Automation Component Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace (User Config)"
        U_Trigger["'When Price > X'"]
        U_Action["'Sell all'"]
        U_DAG["'Action B depends on Action A'"]
        U_Process["'Run child OctoBot process'"]
    end

    subgraph "CodeEntitySpace (OctoBot Core)"
        AJ["AutomationJob (octobot_flow/jobs/automation_job.py)"]
        ARJ["AutomationRunnerJob (octobot_flow/jobs/automation_runner_job.py)"]
        AE["ActionsExecutor (octobot_flow/logic/actions/actions_executor.py)"]
        ADP["ActionsDAGParser (octobot_flow/parsers/actions_dag_parser.py)"]
        ROP["run_octobot_process (octobot_process_ops.py)"]
        
        AJ -->|Prepares| ARJ
        ARJ -->|Calls| AE
        AE -->|Uses| ADP
        AE -->|Executes DSL| ROP
    end

    U_Trigger -.->|Input| AJ
    U_Action -.->|Parsed by| ADP
    U_DAG -.->|Resolved by| AE
    U_Process -.->|DSL Call| ROP

    AE -->|Iterates| Step["_execute_action"]
    Step -->|Check Result| Result["_handle_execution_result"]
```
Sources: [packages/flow/octobot_flow/jobs/automation_job.py:62-65](), [packages/flow/octobot_flow/logic/actions/actions_executor.py:20-40](), [packages/flow/octobot_flow/parsers/actions_dag_parser.py:54-107](), [packages/tentacles/Meta/DSL_operators/octobot_process_operators/octobot_process_ops.py:58]()

---

## Built-in Trigger Events

Trigger events are the entry points for automations. They determine when the `AutomationJob` should be scheduled for execution. All trigger events inherit from `AbstractTriggerEvent` [octobot/automation/bases/abstract_trigger_event.py:24](). The `Automation` class discovers all available trigger events using `_all_possible_steps` [octobot/automation/automation.py:141-149]().

| Trigger Name | Class | Description |
| :--- | :--- | :--- |
| **Periodic Check** | `PeriodicCheck` | Triggers at a fixed time interval defined in the action parameters [packages/flow/octobot_flow/parsers/actions_dag_parser.py:104](). This is the default trigger [octobot/automation/automation.py:167-172](). |
| **External Signal** | `TradingSignal` | Triggers when a new signal (e.g., from Copy Trading or TradingView) is received [packages/flow/octobot_flow/jobs/automation_job.py:47-55](). |
| **Price Threshold** | `PriceThreshold` | Triggers when a specific symbol reaches a price level. |
| **Profitability Threshold** | `ProfitabilityThreshold` | Triggers when the current portfolio profitability hits a target. |
| **Holding Threshold** | `HoldingThreshold` | Triggers when the amount of a specific asset held reaches a threshold. |
| **Volatility Threshold** | `VolatilityThreshold` | Triggers when the volatility of a symbol crosses a defined threshold. |

Sources: [octobot/automation/automation.py:141-149](), [octobot/automation/automation.py:167-172](), [packages/flow/octobot_flow/parsers/actions_dag_parser.py:104-106](), [packages/flow/octobot_flow/jobs/automation_job.py:47-55]()

---

## Built-in Conditions

Conditions act as filters. In the `octobot_flow` system, conditions are often integrated into the DAG logic or evaluated via scripted operators. All conditions inherit from `AbstractCondition` [octobot/automation/bases/abstract_condition.py:25](). The `Automation` class discovers all available conditions using `_all_possible_steps` [octobot/automation/automation.py:141-149]().

| Condition Name | Class | Description |
| :--- | :--- | :--- |
| **No Condition** | `NoCondition` | A placeholder condition that always evaluates to true. This is the default condition [octobot/automation/automation.py:167-172](). |
| **Scripted Condition** | `dsl_script` | Evaluates a custom DSL script before executing the action [packages/flow/octobot_flow/logic/actions/actions_executor.py:43-47](). |
| **Orphan Grace** | `OrdersSynchronizer` | A specialized condition for copy trading that prevents immediate cancellation of orders if they match a "grace" heuristic [packages/copy/octobot_copy/orders_mirroring/orders_synchronizer.py:103-118](). |

Sources: [octobot/automation/automation.py:141-149](), [octobot/automation/automation.py:167-172](), [packages/flow/octobot_flow/logic/actions/actions_executor.py:43-47]()

---

## Built-in Actions

Actions are the final step in the automation pipeline. They perform operations such as trading, notifications, or bot state changes. All actions inherit from `AbstractAction` [octobot/automation/bases/abstract_action.py:26]().

| Action Type | Class / DSL Operator | Description |
| :--- | :--- | :--- |
| **Send Notification** | `SendNotification` | Sends a notification to configured channels (e.g., Telegram). Default action [octobot/automation/automation.py:167-172](). |
| **Stop Automation** | `stop_automation` | Sets a flag to stop the current automation execution [packages/tentacles/Meta/DSL_operators/automation_operators/automation_management.py](). |
| **Run OctoBot Process** | `run_octobot_process` | Spawns a child OctoBot instance as a separate OS process. Uses a two-layer state (Recall state and Child dump) to monitor liveness [packages/tentacles/Meta/DSL_operators/octobot_process_operators/octobot_process_ops.py:58-70](). |
| **Update Config** | `update_automation_configuration` | Dynamically updates the automation's configuration [packages/tentacles/Meta/DSL_operators/automation_operators/automation_management.py](). |
| **Wait** | `wait` | Pauses execution for a duration. Returns a `ReCallingOperatorResult` to schedule a resume [packages/tentacles/Meta/DSL_operators/python_std_operators/base_resetting_operators.py:35-123](). |
| **Loop Until** | `loop_until` | Repeatedly evaluates a condition until it becomes true [packages/tentacles/Meta/DSL_operators/python_std_operators/base_resetting_operators.py:126-200](). |
| **Trade** | `ActionType.TRADE` | Executes orders on an exchange [packages/flow/octobot_flow/parsers/actions_dag_parser.py:30](). |

### The `run_octobot_process` Operator
This advanced action allows OctoBot to manage child instances. It implements a sophisticated liveness check:
1. **Recall State**: Master-side snapshot (PID, ports, init status) persisted across calls [packages/tentacles/Meta/DSL_operators/octobot_process_operators/octobot_process_ops.py:62-65]().
2. **Child Dump**: A `process_bot_state.json` file written by the child to prove it is timestamp-fresh [packages/tentacles/Meta/DSL_operators/octobot_process_operators/octobot_process_ops.py:66-67]().

**Child Process Lifecycle**
```mermaid
sequenceDiagram
    participant M as Master OctoBot
    participant C as Child OctoBot
    participant FS as FileSystem

    M->>M: run_octobot_process()
    M->>C: spawn_managed_subprocess()
    loop Monitoring
        C->>FS: Write process_bot_state.json
        M->>FS: _load_process_bot_state()
        M->>M: _is_child_confirmed_alive()
    end
    M->>C: SIGTERM (Stop Automation)
```
Sources: [packages/tentacles/Meta/DSL_operators/octobot_process_operators/octobot_process_ops.py:107-162](), [packages/flow/tests/functionnal_tests/octobot_process_actions/test_octobot_process_start.py:90-100]()

---

## Configuration and Lifecycle

Automations are defined via `AutomationState` which includes metadata, exchange account elements, and the actions DAG [packages/flow/octobot_flow/jobs/automation_job.py:40-42]().

### Recall and Reset Mechanisms
OctoBot uses a "re-callable" pattern for actions that take time (like waiting or starting a process). 
- **ReCallingOperatorResult**: An operator can return this object to tell the DAG executor to call it again after a `waiting_time` [packages/commons/octobot_commons/dsl_interpreter/operators/re_callable_operator_mixin.py:33-61]().
- **DAG Reset**: The `ActionsDAG` can reset a specific action and all its downstream dependents to a "pending" state using `reset_to` [packages/flow/octobot_flow/entities/actions/actions_dag.py:57-74]().

Sources: [packages/commons/octobot_commons/dsl_interpreter/operators/re_callable_operator_mixin.py:33-80](), [packages/flow/octobot_flow/entities/actions/actions_dag.py:57-74](), [octobot/automation/automation.py:108-122]()

---

# Page: OctoBot Node (Distributed Mode)

# OctoBot Node (Distributed Mode)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/developers/packages/node.md](docs/content/developers/packages/node.md)
- [packages/node/octobot_node/constants.py](packages/node/octobot_node/constants.py)
- [packages/node/octobot_node/scheduler/__init__.py](packages/node/octobot_node/scheduler/__init__.py)
- [packages/node/octobot_node/scheduler/scheduler.py](packages/node/octobot_node/scheduler/scheduler.py)
- [packages/node/octobot_node/scheduler/schedules.py](packages/node/octobot_node/scheduler/schedules.py)
- [packages/node/octobot_node/scheduler/workflows/dbos_cleanup_workflow.py](packages/node/octobot_node/scheduler/workflows/dbos_cleanup_workflow.py)
- [packages/node/octobot_node/scheduler/workflows_retention.py](packages/node/octobot_node/scheduler/workflows_retention.py)
- [packages/node/octobot_node/scheduler/workflows_version_migration.py](packages/node/octobot_node/scheduler/workflows_version_migration.py)
- [packages/node/tests/functional_tests/test_schedule_startup_backfill_workflow.py](packages/node/tests/functional_tests/test_schedule_startup_backfill_workflow.py)
- [packages/node/tests/scheduler/test_scheduler.py](packages/node/tests/scheduler/test_scheduler.py)
- [packages/node/tests/scheduler/test_schedules.py](packages/node/tests/scheduler/test_schedules.py)
- [packages/node/tests/scheduler/test_shutdown.py](packages/node/tests/scheduler/test_shutdown.py)
- [packages/node/tests/scheduler/test_workflows_retention.py](packages/node/tests/scheduler/test_workflows_retention.py)
- [packages/node/tests/scheduler/test_workflows_version_migration.py](packages/node/tests/scheduler/test_workflows_version_migration.py)
- [packages/node/tests/scheduler/workflows/test_dbos_cleanup_workflow.py](packages/node/tests/scheduler/workflows/test_dbos_cleanup_workflow.py)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/components/Tasks/ExportResultsContent.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/components/Tasks/ExportResultsContent.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/__tests__/client-encryption.test.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/__tests__/client-encryption.test.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/client-encryption.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/client-encryption.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/device-key.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/device-key.ts)

</details>



The OctoBot Node is a distributed execution layer designed to run OctoBot instances across multiple environments. It moves away from the monolithic runtime to a scalable architecture where tasks (like strategy execution or order placement) are decoupled from the management interface. This system allows OctoBot to operate in a high-availability environment using a master/consumer model.

## System Architecture

OctoBot Node operates using two primary roles: **Master** and **Consumer**. These roles coordinate via a shared database backend (PostgreSQL or SQLite) and a durable workflow engine based on DBOS.

### Node Role Interaction Diagram

The following diagram illustrates the relationship between the Node roles and the underlying code entities:

```mermaid
graph TD
    subgraph "Master Node"
        [FastAPI_App] --> |"octobot_node.scheduler.api"| [Scheduler_API]
        [Scheduler_API] --> |"trigger_task()"| [Scheduler_Instance]
    end

    subgraph "Shared Backend"
        [Scheduler_Instance] --> |"DBOS Persistence"| [PostgreSQL_SQLite]
        [PostgreSQL_SQLite] <--> ["octobot_node.enums.SchedulerQueues.AUTOMATION_WORKFLOW_QUEUE"]
        [PostgreSQL_SQLite] <--> ["octobot_node.enums.SchedulerQueues.USER_ACTION_QUEUE"]
        [PostgreSQL_SQLite] <--> ["octobot_node.enums.SchedulerQueues.DBOS_CLEANUP_QUEUE"]
    end

    subgraph "Consumer Node(s)"
        [Worker_Thread] --> |"Polls"| ["octobot_node.enums.SchedulerQueues.AUTOMATION_WORKFLOW_QUEUE"]
        [Worker_Thread] --> |"Executes"| [AutomationWorkflow]
        [AutomationWorkflow] --> |"Uses"| [OctoBotActionsJob]
    end

    style [PostgreSQL_SQLite] stroke-dasharray: 5 5
```
Sources: [packages/node/octobot_node/scheduler/scheduler.py:89-105](), [packages/node/octobot_node/scheduler/scheduler.py:154-161](), [packages/node/octobot_node/enums.py:22-25](), [docs/content/developers/packages/node.md:15-16]()

### Key Components

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Scheduler** | `Scheduler` [packages/node/octobot_node/scheduler/scheduler.py:64]() | Manages the `dbos.DBOS` instance, creates task queues, and handles lifecycle. |
| **Workflow Engine** | `dbos.DBOS` [packages/node/octobot_node/scheduler/scheduler.py:89]() | Provides durable execution, ensuring tasks resume if a node fails. |
| **Automation Workflow** | `AutomationWorkflow` [packages/node/octobot_node/scheduler/workflows/automation_workflow.py:66]() | The logic for executing specific OctoBot actions (e.g., `execute_automation`). |
| **Cleanup Workflow** | `DbosCleanupWorkflow` [packages/node/octobot_node/scheduler/workflows/dbos_cleanup_workflow.py:33]() | Daily maintenance task to purge outdated workflow history and vacuum the database. |
| **API Interface** | `octobot_node.scheduler.api` [packages/node/octobot_node/scheduler/api.py:35]() | Provides status, metrics, and task management functions for the node. |
| **Flow Client** | `OctoBotActionsJob` [packages/node/octobot_node/scheduler/octobot_flow_client.py:112]() | Bridges the scheduler to the `octobot_flow` DAG execution engine. |

## Distributed Operations

OctoBot Node leverages **DBOS** (Durable Binding Operating System) to manage task state and execution. This allows for reliable distributed processing where a task can be enqueued by a Master and picked up by any available Consumer.

### Task Execution Workflow

When a task is triggered, it follows a specific path through the scheduler and workers:

**Task Lifecycle Diagram**
```mermaid
sequenceDiagram
    participant API as "tentacles.Services.Interfaces.node_api_interface.api.routes.tasks"
    participant Tasks as "octobot_node.scheduler.tasks"
    participant Queue as "AUTOMATION_WORKFLOW_QUEUE"
    participant Worker as "AutomationWorkflow"
    participant Context as "task_context.encrypted_task"
    participant Job as "OctoBotActionsJob"

    API->>Tasks: trigger_task(task)
    Tasks->>Queue: enqueue_async(execute_automation)
    Note over Queue: Task persisted in DB
    Queue-->>Worker: Dispatch Task
    Worker->>Context: Decrypt task.content
    Worker->>Worker: execute_iteration()
    Worker->>Job: run()
    Job-->>Worker: iteration_result
    Worker->>Queue: Mark SUCCESS/ERROR
```
Sources: [packages/node/octobot_node/scheduler/scheduler.py:155](), [packages/node/octobot_node/scheduler/task_context.py:30-51](), [docs/content/developers/packages/node.md:17-21]()

### Master vs. Consumer Mode
*   **Master Mode**: Enabled via the `IS_MASTER_MODE` setting. It schedules tasks and provides the management API. [packages/node/octobot_node/scheduler/scheduler.py:128](), [docs/content/developers/packages/node.md:15-16]().
*   **Consumer Mode**: Enabled by setting `CONSUMER_ONLY`. Consumers poll the queues and execute the actual trading logic. [packages/node/octobot_node/scheduler/scheduler.py:129](), [packages/node/octobot_node/scheduler/workflows_retention.py:48-49]().

For details on how tasks are managed and coordinated, see [Node Scheduler & Task Management](#11.1).

## Configuration and Deployment

The node is configured primarily through environment variables and a `.env` file via the `Settings` class. It supports different database backends:
*   **SQLite**: Default for local development (`tasks.db`). [packages/node/octobot_node/scheduler/scheduler.py:97-105]().
*   **PostgreSQL**: Recommended for production distributed modes to allow multiple nodes to share state. [packages/node/octobot_node/scheduler/scheduler.py:84-94]().

### Security and Encryption
Tasks often contain sensitive credentials. The node includes a hybrid RSA/AES-GCM/ECDSA encryption layer.
*   **Server Keys**: The server uses `TASKS_SERVER_RSA_PRIVATE_KEY` for decryption and `TASKS_SERVER_ECDSA_PRIVATE_KEY` for signing results. [packages/node/octobot_node/constants.py:54-57](), [docs/content/developers/packages/node.md:43-49]().
*   **Context Management**: The `encrypted_task` context manager transparently handles decryption and signature verification during execution. [packages/node/octobot_node/scheduler/task_context.py:30-51](), [docs/content/developers/packages/node.md:65-68]().

For details on environment variables and deployment strategies, see [Node Configuration & Deployment](#11.2).

## Node API Service

The Node provides a comprehensive REST API and WebSocket interface for monitoring and control.
*   **Status & Metrics**: The API provides endpoints to check node health, backend type, and task counts. [packages/node/octobot_node/scheduler/api.py:35-116]().
*   **Web UI**: A React-based interface allows users to manage OctoBots (tasks) and their executions, including exporting results. [packages/tentacles/Services/Interfaces/node_web_interface/src/components/Tasks/ExportResultsContent.tsx:149-152]().
*   **Workflow Monitoring**: The scheduler provides methods to list pending and completed workflows, including per-workflow log isolation under `logs/automations/`. [packages/node/octobot_node/scheduler/scheduler.py:109-115](), [packages/node/octobot_node/scheduler/scheduler.py:167-185]().
*   **Maintenance**: A `DbosCleanupWorkflow` runs daily to remove terminal workflows older than the retention period (default 2 days) and vacuum the system database. [packages/node/octobot_node/scheduler/workflows_retention.py:32-34](), [packages/node/octobot_node/scheduler/workflows/dbos_cleanup_workflow.py:27-30]().

Sources: [packages/node/octobot_node/scheduler/scheduler.py:64-156](), [packages/node/octobot_node/scheduler/api.py:35-185](), [packages/node/octobot_node/scheduler/workflows_retention.py:157-193](), [docs/content/developers/packages/node.md:39-68]()

---

# Page: Node Scheduler & Task Management

# Node Scheduler & Task Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [octobot/community/local_authenticator.py](octobot/community/local_authenticator.py)
- [packages/flow/octobot_flow/entities/community/__init__.py](packages/flow/octobot_flow/entities/community/__init__.py)
- [packages/flow/octobot_flow/entities/community/user_authentication.py](packages/flow/octobot_flow/entities/community/user_authentication.py)
- [packages/flow/octobot_flow/errors.py](packages/flow/octobot_flow/errors.py)
- [packages/flow/octobot_flow/jobs/automation_job.py](packages/flow/octobot_flow/jobs/automation_job.py)
- [packages/flow/octobot_flow/repositories/community/authenticator_factory.py](packages/flow/octobot_flow/repositories/community/authenticator_factory.py)
- [packages/flow/octobot_flow/repositories/community/community_repository.py](packages/flow/octobot_flow/repositories/community/community_repository.py)
- [packages/flow/octobot_flow/repositories/community/trading_signals_repository.py](packages/flow/octobot_flow/repositories/community/trading_signals_repository.py)
- [packages/flow/tests/entities/automations/test_octobot_process_state.py](packages/flow/tests/entities/automations/test_octobot_process_state.py)
- [packages/flow/tests/functionnal_tests/octobot_process_actions/octobot_process_functional_shared.py](packages/flow/tests/functionnal_tests/octobot_process_actions/octobot_process_functional_shared.py)
- [packages/flow/tests/functionnal_tests/octobot_process_actions/test_octobot_process_edit_config.py](packages/flow/tests/functionnal_tests/octobot_process_actions/test_octobot_process_edit_config.py)
- [packages/flow/tests/functionnal_tests/octobot_process_actions/test_octobot_process_start.py](packages/flow/tests/functionnal_tests/octobot_process_actions/test_octobot_process_start.py)
- [packages/flow/tests/jobs/test_automation_job.py](packages/flow/tests/jobs/test_automation_job.py)
- [packages/flow/tests/repositories/community/test_community_repository.py](packages/flow/tests/repositories/community/test_community_repository.py)
- [packages/flow/tests/repositories/community/test_trading_signals_channel.py](packages/flow/tests/repositories/community/test_trading_signals_channel.py)
- [packages/node/octobot_node/config.py](packages/node/octobot_node/config.py)
- [packages/node/octobot_node/enums.py](packages/node/octobot_node/enums.py)
- [packages/node/octobot_node/models.py](packages/node/octobot_node/models.py)
- [packages/node/octobot_node/protocol/user_actions.py](packages/node/octobot_node/protocol/user_actions.py)
- [packages/node/octobot_node/protocol/user_data.py](packages/node/octobot_node/protocol/user_data.py)
- [packages/node/octobot_node/scheduler/__init__.py](packages/node/octobot_node/scheduler/__init__.py)
- [packages/node/octobot_node/scheduler/api.py](packages/node/octobot_node/scheduler/api.py)
- [packages/node/octobot_node/scheduler/encryption/README.md](packages/node/octobot_node/scheduler/encryption/README.md)
- [packages/node/octobot_node/scheduler/encryption/task_inputs.py](packages/node/octobot_node/scheduler/encryption/task_inputs.py)
- [packages/node/octobot_node/scheduler/internal_trading_signals.py](packages/node/octobot_node/scheduler/internal_trading_signals.py)
- [packages/node/octobot_node/scheduler/octobot_flow_client.py](packages/node/octobot_node/scheduler/octobot_flow_client.py)
- [packages/node/octobot_node/scheduler/scheduler.py](packages/node/octobot_node/scheduler/scheduler.py)
- [packages/node/octobot_node/scheduler/schedules.py](packages/node/octobot_node/scheduler/schedules.py)
- [packages/node/octobot_node/scheduler/task_context.py](packages/node/octobot_node/scheduler/task_context.py)
- [packages/node/octobot_node/scheduler/tasks.py](packages/node/octobot_node/scheduler/tasks.py)
- [packages/node/octobot_node/scheduler/user_actions/user_actions_executor/automation/create_automation.py](packages/node/octobot_node/scheduler/user_actions/user_actions_executor/automation/create_automation.py)
- [packages/node/octobot_node/scheduler/user_actions/user_actions_executor/base_user_action_executor.py](packages/node/octobot_node/scheduler/user_actions/user_actions_executor/base_user_action_executor.py)
- [packages/node/octobot_node/scheduler/user_actions/user_actions_executor/util/account_state_updater.py](packages/node/octobot_node/scheduler/user_actions/user_actions_executor/util/account_state_updater.py)
- [packages/node/octobot_node/scheduler/user_actions/user_actions_executor/util/action_details_factory.py](packages/node/octobot_node/scheduler/user_actions/user_actions_executor/util/action_details_factory.py)
- [packages/node/octobot_node/scheduler/workflows/automation_workflow.py](packages/node/octobot_node/scheduler/workflows/automation_workflow.py)
- [packages/node/octobot_node/scheduler/workflows/dbos_cleanup_workflow.py](packages/node/octobot_node/scheduler/workflows/dbos_cleanup_workflow.py)
- [packages/node/octobot_node/scheduler/workflows/params/__init__.py](packages/node/octobot_node/scheduler/workflows/params/__init__.py)
- [packages/node/octobot_node/scheduler/workflows/params/automation_workflow_params.py](packages/node/octobot_node/scheduler/workflows/params/automation_workflow_params.py)
- [packages/node/octobot_node/scheduler/workflows/params/base_params.py](packages/node/octobot_node/scheduler/workflows/params/base_params.py)
- [packages/node/octobot_node/scheduler/workflows/params/user_action_workflow_params.py](packages/node/octobot_node/scheduler/workflows/params/user_action_workflow_params.py)
- [packages/node/octobot_node/scheduler/workflows_retention.py](packages/node/octobot_node/scheduler/workflows_retention.py)
- [packages/node/octobot_node/scheduler/workflows_util.py](packages/node/octobot_node/scheduler/workflows_util.py)
- [packages/node/requirements.txt](packages/node/requirements.txt)
- [packages/node/tests/functional_tests/test_emit_and_copy_grid_automation_signals.py](packages/node/tests/functional_tests/test_emit_and_copy_grid_automation_signals.py)
- [packages/node/tests/functional_tests/test_start_check_and_stop_grid_workflow.py](packages/node/tests/functional_tests/test_start_check_and_stop_grid_workflow.py)
- [packages/node/tests/functional_tests/util/workflow_common.py](packages/node/tests/functional_tests/util/workflow_common.py)
- [packages/node/tests/protocol/test_automations.py](packages/node/tests/protocol/test_automations.py)
- [packages/node/tests/protocol/util/test_privacy_filter.py](packages/node/tests/protocol/util/test_privacy_filter.py)
- [packages/node/tests/scheduler/__init__.py](packages/node/tests/scheduler/__init__.py)
- [packages/node/tests/scheduler/test_api.py](packages/node/tests/scheduler/test_api.py)
- [packages/node/tests/scheduler/test_internal_trading_signals.py](packages/node/tests/scheduler/test_internal_trading_signals.py)
- [packages/node/tests/scheduler/test_octobot_flow_client.py](packages/node/tests/scheduler/test_octobot_flow_client.py)
- [packages/node/tests/scheduler/test_scheduler.py](packages/node/tests/scheduler/test_scheduler.py)
- [packages/node/tests/scheduler/test_schedules.py](packages/node/tests/scheduler/test_schedules.py)
- [packages/node/tests/scheduler/test_shutdown.py](packages/node/tests/scheduler/test_shutdown.py)
- [packages/node/tests/scheduler/test_task_context.py](packages/node/tests/scheduler/test_task_context.py)
- [packages/node/tests/scheduler/test_tasks.py](packages/node/tests/scheduler/test_tasks.py)
- [packages/node/tests/scheduler/test_workflows_retention.py](packages/node/tests/scheduler/test_workflows_retention.py)
- [packages/node/tests/scheduler/test_workflows_util_automation_state.py](packages/node/tests/scheduler/test_workflows_util_automation_state.py)
- [packages/node/tests/scheduler/user_actions/user_actions_executor/automation/test_create_automation.py](packages/node/tests/scheduler/user_actions/user_actions_executor/automation/test_create_automation.py)
- [packages/node/tests/scheduler/user_actions/user_actions_executor/automation/test_stop_automation.py](packages/node/tests/scheduler/user_actions/user_actions_executor/automation/test_stop_automation.py)
- [packages/node/tests/scheduler/user_actions/user_actions_executor/util/test_account_state_updater.py](packages/node/tests/scheduler/user_actions/user_actions_executor/util/test_account_state_updater.py)
- [packages/node/tests/scheduler/user_actions/user_actions_executor/util/test_action_details_factory.py](packages/node/tests/scheduler/user_actions/user_actions_executor/util/test_action_details_factory.py)
- [packages/node/tests/scheduler/workflows/test_automation_workflow.py](packages/node/tests/scheduler/workflows/test_automation_workflow.py)
- [packages/node/tests/scheduler/workflows/test_dbos_cleanup_workflow.py](packages/node/tests/scheduler/workflows/test_dbos_cleanup_workflow.py)
- [packages/protocol/docs/AccountPermission.md](packages/protocol/docs/AccountPermission.md)
- [packages/protocol/docs/AccountState.md](packages/protocol/docs/AccountState.md)
- [packages/protocol/octobot_protocol/models/account_permission.py](packages/protocol/octobot_protocol/models/account_permission.py)
- [packages/protocol/octobot_protocol/models/account_state.py](packages/protocol/octobot_protocol/models/account_state.py)
- [packages/protocol/octobot_protocol_ts/models/AccountPermission.ts](packages/protocol/octobot_protocol_ts/models/AccountPermission.ts)
- [packages/protocol/octobot_protocol_ts/models/AccountState.ts](packages/protocol/octobot_protocol_ts/models/AccountState.ts)
- [packages/sync/octobot_sync/client.py](packages/sync/octobot_sync/client.py)
- [packages/sync/octobot_sync/constants.py](packages/sync/octobot_sync/constants.py)
- [packages/tentacles/Meta/DSL_operators/octobot_process_operators/octobot_process_ops.py](packages/tentacles/Meta/DSL_operators/octobot_process_operators/octobot_process_ops.py)
- [packages/tentacles/Meta/DSL_operators/octobot_process_operators/tests/test_octobot_process_ops.py](packages/tentacles/Meta/DSL_operators/octobot_process_operators/tests/test_octobot_process_ops.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/config.py](packages/tentacles/Services/Interfaces/node_api_interface/api/routes/config.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/tasks.py](packages/tentacles/Services/Interfaces/node_api_interface/api/routes/tasks.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/tests/test_routes_config.py](packages/tentacles/Services/Interfaces/node_api_interface/tests/test_routes_config.py)
- [packages/tentacles/Services/Interfaces/node_web_interface/biome.json](packages/tentacles/Services/Interfaces/node_web_interface/biome.json)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/routes/_layout/octobots/index.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/routes/_layout/octobots/index.tsx)

</details>



The OctoBot Node scheduler is a distributed task execution system built on the **DBOS** (Database-Oriented Operating System) framework. It manages the lifecycle of trading tasks, bot operations, and automated actions across a cluster of nodes. The system supports high availability by using a persistent database backend (PostgreSQL or SQLite) to track task states, ensuring that tasks can be recovered or redistributed if a node fails.

## Scheduler Architecture

The `Scheduler` class is the central coordinator for task execution. It initializes the DBOS instance, configures task queues, and provides methods to introspect task statuses.

### Core Components

| Component | Responsibility |
| :--- | :--- |
| `Scheduler` | Manages the DBOS lifecycle, queue creation, and task status retrieval [packages/node/octobot_node/scheduler/scheduler.py:64-71](). |
| `DBOS` | Provides the underlying reliable execution engine, handling persistence and distributed locking [packages/node/octobot_node/scheduler/scheduler.py:89-105](). |
| `AUTOMATION_WORKFLOW_QUEUE` | A specialized DBOS queue used to dispatch automation-related workflows to available consumer nodes [packages/node/octobot_node/scheduler/scheduler.py:155](). |
| `USER_ACTION_QUEUE` | A queue dedicated to processing user-initiated actions like creating or stopping bots [packages/node/octobot_node/scheduler/scheduler.py:156](). |
| `TaskContext` | A context manager that handles transparent encryption and decryption of task payloads [packages/node/octobot_node/scheduler/task_context.py:33-39](). |

### System Entity Mapping
The following diagram illustrates how high-level scheduling concepts map to specific code entities within the `octobot_node` package.

**Scheduler Entity Relationship**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Task Definition"]
        B["Execution Queue"]
        C["Automation Workflow"]
        D["Persistence Layer"]
    end

    subgraph "Code Entity Space"
        A --> E["octobot_node.models.Task"]
        B --> F["octobot_node.enums.SchedulerQueues.AUTOMATION_WORKFLOW_QUEUE"]
        C --> G["octobot_node.scheduler.workflows.automation_workflow.AutomationWorkflow"]
        D --> H["SCHEDULER_POSTGRES_URL / SCHEDULER_SQLITE_FILE"]
    end

    E -.-> G
    F -.-> G
    G -.-> H
```
Sources: [packages/node/octobot_node/scheduler/scheduler.py:155-156](), [packages/node/octobot_node/scheduler/scheduler.py:84-105](), [packages/node/octobot_node/models.py:12-40](), [packages/node/octobot_node/config.py:1-50]().

## Task Execution Flow

Tasks are triggered via the `trigger_task` function, which enqueues a specific DBOS workflow based on the `TaskType`.

1.  **Task Creation**: A `Task` model is passed to `trigger_task` [packages/node/octobot_node/scheduler/tasks.py:46]().
2.  **Workflow Dispatch**: If `task.type` is `EXECUTE_ACTIONS`, the system enqueues the `AutomationWorkflow.execute_automation` workflow into the `AUTOMATION_WORKFLOW_QUEUE` [packages/node/octobot_node/scheduler/tasks.py:55-67]().
3.  **Consumer Processing**: A consumer node picks up the task and executes the logic defined in `AutomationWorkflow`. This workflow involves waiting for priority actions via `_wait_and_trigger_on_actions_update`, executing iterations, and rescheduling itself as a child workflow to prevent infinite stack growth [packages/node/octobot_node/scheduler/workflows/automation_workflow.py:52-112]().

### Task Workflow Sequence
This diagram traces an automation task from the scheduler trigger to execution on a consumer node using `octobot_flow`.

**Distributed Task Workflow**
```mermaid
sequenceDiagram
    participant TSK as "octobot_node.scheduler.tasks"
    participant DBOS as "DBOS (Scheduler.INSTANCE)"
    participant AW as "AutomationWorkflow (execute_automation)"
    participant CL as "octobot_node.scheduler.octobot_flow_client"

    TSK->>DBOS: "AUTOMATION_WORKFLOW_QUEUE.enqueue_async(execute_automation, inputs)"
    Note over DBOS: "Task persisted in Backend"
    DBOS->>AW: "Dispatch to Consumer"
    AW->>AW: "execute_iteration(inputs, actions_update)"
    AW->>CL: "OctoBotActionsJob(content).run()"
    Note right of CL: "Executes actions via octobot_flow"
    CL-->>AW: "OctoBotActionsJobResult"
    AW-->>DBOS: "Mark Workflow SUCCESS / Reschedule"
```
Sources: [packages/node/octobot_node/scheduler/tasks.py:46-70](), [packages/node/octobot_node/scheduler/workflows/automation_workflow.py:52-112](), [packages/node/octobot_node/scheduler/scheduler.py:155](), [packages/node/octobot_node/scheduler/octobot_flow_client.py:146-166]().

## Priority Actions & Signals

The scheduler supports real-time updates to running workflows through DBOS messages.

*   **User Actions**: Users can send manual triggers or configuration updates to a running automation using `send_actions_to_active_automation` [packages/node/octobot_node/scheduler/tasks.py:165-170]().
*   **Trading Signals**: External signals (e.g., from a master bot) are delivered to copier automations via `trigger_copier_automation`, which sends an `ACTIONS_UPDATE` message on the specific DBOS topic [packages/node/octobot_node/scheduler/tasks.py:78-88]().
*   **Message Handling**: The `AutomationWorkflow` utilizes `dbos.recv` within `_wait_and_trigger_on_actions_update` to listen for these updates during its execution cycle [packages/node/octobot_node/scheduler/workflows/automation_workflow.py:255-267]().

Sources: [packages/node/octobot_node/scheduler/tasks.py:73-170](), [packages/node/octobot_node/scheduler/workflows/automation_workflow.py:255-275]().

## Task Context & Security

The `encrypted_task` context manager provides a security layer for sensitive task data (e.g., API keys or portfolio details).

*   **Decryption**: On entry, if `is_node_side_encryption_enabled` is true and metadata is present, it decrypts `task.content` using `encryption.decrypt_task_content` [packages/node/octobot_node/scheduler/task_context.py:47-52]().
*   **Execution**: The task logic runs within the `with encrypted_task(task)` block inside the `execute_iteration` step [packages/node/octobot_node/scheduler/workflows/automation_workflow.py:173-174]().
*   **Encryption**: On exit, it ensures the `next_actions_description` is encrypted if needed and clears sensitive data from the result object [packages/node/octobot_node/scheduler/task_context.py:61-80]().

Sources: [packages/node/octobot_node/scheduler/task_context.py:33-80](), [packages/node/octobot_node/scheduler/encryption/__init__.py:1-50]().

## Node Coordination & API

The node operates in different modes which dictate scheduler behavior:

*   **Master Mode**: The node can schedule and manage workflows (`IS_MASTER_MODE=True`) [packages/node/octobot_node/config.py:1-100]().
*   **Consumer Only**: The node strictly processes tasks from the database without hosting the full API/UI (`CONSUMER_ONLY=True`) [packages/node/octobot_node/config.py:1-100]().
*   **Scheduler Status**: The scheduler is considered enabled if either `IS_MASTER_MODE` or `CONSUMER_ONLY` is true [packages/node/octobot_node/scheduler/scheduler.py:125-130]().

### Task Monitoring
The `octobot_node.scheduler.api` provides functions to query the state of workflows:
*   **`get_task_metrics()`**: Retrieves counts of pending and completed workflows without loading heavy output data by using `load_output=False` [packages/node/octobot_node/scheduler/api.py:75-117]().
*   **`get_node_status()`**: Returns the current operational state, backend type, and worker count [packages/node/octobot_node/scheduler/api.py:34-61]().

### API Endpoints
The `node_api_interface` exposes the scheduler functionality via REST:
*   **`POST /tasks/`**: Triggers new tasks using `octobot_node.scheduler.tasks.trigger_task` [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/tasks.py:53-69]().
*   **`GET /tasks/metrics`**: Returns current task statistics for the logged-in user [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/tasks.py:85-88]().
*   **`POST /tasks/cancel`**: Terminates active workflows [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/tasks.py:152-168]().

Sources: [packages/node/octobot_node/scheduler/scheduler.py:125-130](), [packages/node/octobot_node/scheduler/api.py:34-183](), [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/tasks.py:53-168]().

---

# Page: Node Configuration & Deployment

# Node Configuration & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/developers/packages/node.md](docs/content/developers/packages/node.md)
- [octobot/community/wallet_backend/__init__.py](octobot/community/wallet_backend/__init__.py)
- [octobot/community/wallet_backend/community_wallet.py](octobot/community/wallet_backend/community_wallet.py)
- [packages/commons/octobot_commons/profiles/backends/sync_profile_backend.py](packages/commons/octobot_commons/profiles/backends/sync_profile_backend.py)
- [packages/node/octobot_node/constants.py](packages/node/octobot_node/constants.py)
- [packages/node/octobot_node/errors.py](packages/node/octobot_node/errors.py)
- [packages/node/octobot_node/scheduler/user_actions/user_actions_executor/strategy/strategy_profile_validation.py](packages/node/octobot_node/scheduler/user_actions/user_actions_executor/strategy/strategy_profile_validation.py)
- [packages/node/octobot_node/scheduler/workflows_version_migration.py](packages/node/octobot_node/scheduler/workflows_version_migration.py)
- [packages/node/tests/functional_tests/test_schedule_startup_backfill_workflow.py](packages/node/tests/functional_tests/test_schedule_startup_backfill_workflow.py)
- [packages/node/tests/scheduler/test_workflows_version_migration.py](packages/node/tests/scheduler/test_workflows_version_migration.py)
- [packages/services/octobot_services/constants.py](packages/services/octobot_services/constants.py)
- [packages/sync/octobot_sync/chain/__init__.py](packages/sync/octobot_sync/chain/__init__.py)
- [packages/sync/octobot_sync/chain/evm.py](packages/sync/octobot_sync/chain/evm.py)
- [packages/sync/tests/sync/collection_backend/test_file_checksum_tracked_cache.py](packages/sync/tests/sync/collection_backend/test_file_checksum_tracked_cache.py)
- [packages/sync/tests/test_app_helpers.py](packages/sync/tests/test_app_helpers.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/nodes.py](packages/tentacles/Services/Interfaces/node_api_interface/api/routes/nodes.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/setup.py](packages/tentacles/Services/Interfaces/node_api_interface/api/routes/setup.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/wallets.py](packages/tentacles/Services/Interfaces/node_api_interface/api/routes/wallets.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py](packages/tentacles/Services/Interfaces/node_api_interface/node_api.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/tests/test_routes_nodes.py](packages/tentacles/Services/Interfaces/node_api_interface/tests/test_routes_nodes.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/tests/test_routes_setup.py](packages/tentacles/Services/Interfaces/node_api_interface/tests/test_routes_setup.py)
- [packages/tentacles/Services/Interfaces/node_api_interface/tests/test_routes_wallets.py](packages/tentacles/Services/Interfaces/node_api_interface/tests/test_routes_wallets.py)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/components/Settings/WalletManagement/AddWalletDialog.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/components/Settings/WalletManagement/AddWalletDialog.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/components/Tasks/ExportResultsContent.tsx](packages/tentacles/Services/Interfaces/node_web_interface/src/components/Tasks/ExportResultsContent.tsx)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/__tests__/client-encryption.test.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/__tests__/client-encryption.test.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/client-encryption.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/client-encryption.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/lib/device-key.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/lib/device-key.ts)
- [packages/tentacles/Services/Interfaces/node_web_interface/src/utils.ts](packages/tentacles/Services/Interfaces/node_web_interface/src/utils.ts)
- [packages/tentacles/Services/Services_bases/node_api_service/node_api.py](packages/tentacles/Services/Services_bases/node_api_service/node_api.py)
- [packages/tentacles/Services/Services_bases/node_api_service/tests/test_node_external_host.py](packages/tentacles/Services/Services_bases/node_api_service/tests/test_node_external_host.py)
- [pants-plugins/python_plugins/register.py](pants-plugins/python_plugins/register.py)
- [tests/unit_tests/community/test_wallet_backend.py](tests/unit_tests/community/test_wallet_backend.py)

</details>



This page covers the configuration, environment setup, and deployment strategies for the **OctoBot Node**. The node is a distributed component of the OctoBot ecosystem designed to manage multiple bot instances, schedule tasks via DBOS, and provide a centralized API and Web interface.

## Node Configuration System

The OctoBot Node utilizes a robust configuration system. It supports environment variable overrides, `.env` file loading, and type-safe validation of settings.

### Settings and Environment Loading
The node's runtime behavior is governed by environment variables. Constants for the node, including retry intervals and backoff rates for automation and user action workflows, are centralized in `packages/node/octobot_node/constants.py` [packages/node/octobot_node/constants.py:28-45](). The `NodeApiService` in the tentacles system also manages configuration mapping between the OctoBot `config.json` and the node's internal settings [packages/tentacles/Services/Services_bases/node_api_service/node_api.py:111-125]().

### Key Environment Variables
The following variables define the node's behavior and connectivity:

| Variable | Type | Default | Purpose |
| :--- | :--- | :--- | :--- |
| `NODE_API_PORT` | `int` | `8000` | Port for the Node API [packages/services/octobot_services/constants.py:79](). |
| `ENABLE_NODE_API` | `bool` | `false` | Enables the node interface [packages/services/octobot_services/constants.py:77](). |
| `ENV_NODE_SQLITE_FILE` | `str` | `tasks.db` | The SQLite database file for task tracking [packages/services/octobot_services/constants.py:91](). |
| `ENV_NODE_POSTGRES_URL`| `url` | `None` | Postgres connection string for production scheduling [packages/services/octobot_services/constants.py:92](). |
| `NODE_EXTERNAL_HOST` | `str` | `None` | Host header for sync signature verification [packages/services/octobot_services/constants.py:93](). |
| `AUTOMATION_WORKFLOW_RETRY_INTERVAL_SECONDS` | `float` | `1.0` | Initial retry interval for automation workflows [packages/node/octobot_node/constants.py:29](). |
| `AUTOMATION_WORKFLOW_MAX_ITERATION_RETRIES` | `int` | `19` | Maximum retries for automation workflows [packages/node/octobot_node/constants.py:30](). |
| `TASKS_SERVER_RSA_PRIVATE_KEY` | `str` | `None` | RSA key to decrypt incoming task content [packages/node/octobot_node/constants.py:55](). |
| `SCHEDULER_APPLICATION_VERSION` | `str` | `"octobot_node_v1"` | Stable DBOS version for workflow recovery [packages/node/octobot_node/constants.py:88](). |
| `ALWAYS_ENSURE_SCHEDULER_APPLICATION_VERSION` | `bool` | `false` | Forces migration of stranded workflows on startup [packages/node/octobot_node/constants.py:89-91](). |

**Sources:** [packages/node/octobot_node/constants.py:28-45](), [packages/node/octobot_node/constants.py:88-91](), [packages/services/octobot_services/constants.py:71-93](), [packages/tentacles/Services/Services_bases/node_api_service/node_api.py:60-70]()

---

## Master vs. Consumer Mode

The node operates in two primary modes that dictate its role in the distributed architecture.

### Master Mode
Enabled via the `IS_MASTER_MODE` setting [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/setup.py:121]().
- **Role**: Serves the FastAPI web interface and REST API via `NodeApiInterface` [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py:67-82]().
- **Scheduling**: Manages the DBOS-based task scheduler and coordinates workflows [packages/node/octobot_node/scheduler/scheduler.py:1-20]().
- **Wallet Management**: The master node is responsible for managing wallets, including creation, import, and export via the `/api/v1/wallets` and `/api/v1/setup` routes [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/wallets.py:78-123]().
- **Authentication**: Uses `WalletBackend` to manage encrypted EVM wallet entries for node access and task signing [octobot/community/wallet_backend/community_wallet.py:82-128]().

### Consumer Mode
- **Role**: Executes the actual bot logic and scheduled tasks.
- **Scaling**: Multiple consumer workers can be started to process tasks in parallel. Each worker is assigned a unique `SCHEDULER_EXECUTOR_ID` [packages/node/octobot_node/constants.py:84]().
- **Task Recovery**: Consumers use the `SCHEDULER_APPLICATION_VERSION` to identify and resume workflows they are capable of handling [packages/node/octobot_node/constants.py:88-91]().

### Node Runtime Architecture
The following diagram associates the configuration and deployment parameters with the internal code entities.

```mermaid
graph TD
    subgraph "Entrypoint_Configuration"
        A["NodeApiInterface"] -- "IS_MASTER_MODE" --> B["FastAPI_App"]
        A -- "scheduler.initialize_scheduler" --> C["DBOS_Engine"]
    end

    subgraph "Code_Entity_Space"
        B -- "Routes" --> D["api.routes.setup"]
        B -- "Routes" --> E["api.routes.wallets"]
        D -- "init_setup" --> F["CommunityAuthentication"]
        F -- "manages" --> G["WalletBackend"]
        G -- "stores" --> H["WalletEntry"]
    end

    subgraph "Infrastructure_Persistence"
        C -- "SQLAlchemy/DBOS" --> I["Postgres_or_SQLite"]
        H -- "Encrypted_JSON" --> J["config.json"]
        I -- "Workflows" --> K["SCHEDULER_APPLICATION_VERSION"]
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#bcf,stroke:#333,stroke-width:2px
    style C fill:#bcf,stroke:#333,stroke-width:2px
    style D fill:#cde,stroke:#333,stroke-width:2px
    style E fill:#cde,stroke:#333,stroke-width:2px
    style F fill:#def,stroke:#333,stroke-width:2px
    style G fill:#def,stroke:#333,stroke-width:2px
    style H fill:#efg,stroke:#333,stroke-width:2px
    style I fill:#fgh,stroke:#333,stroke-width:2px
```
**Node Runtime Architecture and Code Entities**
**Sources:** [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py:89-107](), [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/setup.py:83-122](), [octobot/community/wallet_backend/community_wallet.py:82-100](), [packages/node/octobot_node/constants.py:88-91]()

---

## Deployment and Redis Backend

The node can utilize Redis for coordination or as a sidecar component.

- **Redis Setup**: The `NodeApiService` allows configuring a `node-redis-url` for the scheduler [packages/tentacles/Services/Services_bases/node_api_service/node_api.py:65]().
- **Production Persistence**: For multi-node distributed setups, `SCHEDULER_POSTGRES_URL` must be provided to `node_config.settings` [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py:98-99]().
- **CORS Configuration**: The API supports configurable CORS origins and regex to allow secure access from `octobot.cloud` or local environments [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py:55-58]().

### Task Encryption & Security
The node implements a hybrid encryption model for tasks:
1.  **Server Keys**: `TASKS_SERVER_RSA_PRIVATE_KEY` and `TASKS_SERVER_ECDSA_PRIVATE_KEY` must be set in the environment [packages/node/octobot_node/constants.py:54-57]().
2.  **Browser Keys**: The web interface fetches server public keys to encrypt task payloads before submission [packages/tentacles/Services/Interfaces/node_web_interface/src/components/Tasks/ExportResultsContent.tsx:193-205]().
3.  **Decryption**: Encrypted results are decrypted on the client side using the user's local RSA keys [packages/tentacles/Services/Interfaces/node_web_interface/src/components/Tasks/ExportResultsContent.tsx:224-230]().

```mermaid
graph LR
    subgraph "Client_Browser"
        A["Node_Web_UI"] -- "loadClientKeys" --> B["RSA_Private_Key"]
        A -- "decryptAndVerify" --> C["Result_Data"]
    end
    
    subgraph "Master_Node"
        D["Node_API"] -- "GET /setup/wallet/export" --> E["WalletExport"]
        E -- "private_key" --> B
        D -- "TasksService.exportResults" --> F["Encrypted_Task_Results"]
    end
    
    F -- "Network" --> A
```
**Client-Side Encryption and Wallet Export Flow**
**Sources:** [packages/tentacles/Services/Interfaces/node_web_interface/src/components/Tasks/ExportResultsContent.tsx:193-230](), [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/setup.py:125-163](), [octobot/community/wallet_backend/community_wallet.py:156-181]()

---

## Node API & Interface Setup

The node provides a FastAPI-based application created in `NodeApiInterface.create_app` [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py:170-174]().

### Initialization Sequence
1.  **Service Preparation**: `NodeApiService.prepare()` reads configuration and initializes the DBOS scheduler [packages/tentacles/Services/Services_bases/node_api_service/node_api.py:111-129]().
2.  **Interface Start**: `NodeApiInterface._async_run()` binds the host/port and starts the `uvicorn` server [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py:89-122]().
3.  **Setup Check**: The UI calls `/api/v1/setup/status` to determine if a wallet is already configured [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/setup.py:66-70]().
4.  **Admin Creation**: If not configured, `init_setup` creates the first admin wallet and sets the node mode [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/setup.py:83-122]().

**Sources:** [packages/tentacles/Services/Interfaces/node_api_interface/node_api.py:89-132](), [packages/tentacles/Services/Services_bases/node_api_service/node_api.py:111-129](), [packages/tentacles/Services/Interfaces/node_api_interface/api/routes/setup.py:66-122]()

---

# Page: Infrastructure & DevOps

# Infrastructure & DevOps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.toml](Cargo.toml)
- [Dockerfile](Dockerfile)
- [docker-compose.https.yml](docker-compose.https.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/README.md](docker/README.md)
- [docker/docker-entrypoint.sh](docker/docker-entrypoint.sh)
- [docker/tunnel.sh](docker/tunnel.sh)
- [octobot/community/wallet_backend/errors.py](octobot/community/wallet_backend/errors.py)
- [octobot/community/wallet_backend/wallet_storage.py](octobot/community/wallet_backend/wallet_storage.py)
- [packages/README.md](packages/README.md)
- [packages/services/octobot_services/enums.py](packages/services/octobot_services/enums.py)
- [packages/sync/tests/test_integration_cap_sync.py](packages/sync/tests/test_integration_cap_sync.py)
- [packages/sync/tests/test_integration_product_signals_server.py](packages/sync/tests/test_integration_product_signals_server.py)
- [pants-plugins/python_plugins/__init__.py](pants-plugins/python_plugins/__init__.py)
- [pants.toml](pants.toml)

</details>



This section provides a high-level overview of the infrastructure, automation, and deployment mechanisms that support OctoBot. The project utilizes modern DevOps practices, including a multi-stage CI/CD pipeline, containerized deployment strategies, and a robust self-update system to ensure reliability across different environments.

## CI/CD Pipeline Overview

OctoBot's continuous integration and delivery are primarily managed through **GitHub Actions**. The pipeline is designed to handle the complexity of a multi-package repository and multi-architecture deployments.

*   **Build System**: The project uses the [Pants build system](https://www.pantsbuild.org/) to manage dependencies and package the application into wheels `[ .github/workflows/main.yml:31-35 ]()`. Configuration for Pants is defined in `pants.toml`, including backend packages for Python, Docker, and Shell `[ pants.toml:1-9 ]()`.
*   **Automated Testing**: Tests are executed across multiple packages (e.g., `octobot`, `packages/trading`, `packages/evaluators`, `packages/sync`) using `pytest` with parallel execution `[ .github/workflows/main.yml:67-92 ]()` and `[ .github/workflows/main.yml:164-185 ]()`.
*   **Artifact Generation**: The pipeline produces Python wheels via `pants package :OctoBot $(pants list --filter-target-type=package_shell_command ::)` `[ .github/workflows/main.yml:58 ]()`, multi-arch Docker images (AMD64, ARM), and packaged "tentacles" for the plugin system.
*   **Linting**: Code quality is enforced using `pylint` with specific configurations for different packages `[ .github/workflows/main.yml:130-140 ]()` and `cargo clippy` for Rust-based components `[ .github/workflows/main.yml:47-51 ]()`.

For details on workflow triggers, multi-arch builds, and release management, see [CI/CD Pipeline](#12.1).

### CI/CD Workflow to Code Association

The following diagram illustrates how the GitHub Actions workflow interacts with specific build entities and commands defined in the repository.

```mermaid
graph TD
    subgraph "GitHub Actions (.github/workflows/main.yml)"
        OnPushTags["on: push (master, dev, tags)"] --> JobBuild["job: build"]
        JobBuild --> JobTests["job: tests"]
        JobTests --> JobDocker["job: docker"]
    end

    subgraph "Code Entities & Tools"
        JobBuild -- "pants package :OctoBot" --> DistOctobotWhl["dist/octobot-*.whl"]
        JobTests -- "pytest tests -n auto" --> PackagesDir["packages/"]
        JobDocker -- "docker buildx" --> Dockerfile["Dockerfile"]
    end

    DistOctobotWhl -- "pip install" --> DockerImage["Docker Image"]
    Dockerfile -- "ENTRYPOINT" --> DockerEntrypointSh["docker-entrypoint.sh"]
    PackagesDir -- "cargo test" --> RustCrates["packages/*/crates/*/"]
```
Sources: `[ .github/workflows/main.yml:1-205 ]()`, `[ pants.toml:1-58 ]()`, `[ .github/workflows/main.yml:58 ]()`

---

## Docker Deployment

OctoBot is optimized for containerized environments, providing a streamlined way to deploy the bot with all its dependencies.

*   **Multi-Stage Build**: The `Dockerfile` uses a multi-stage approach to minimize image size. It compiles dependencies in a `base` stage using `python:3.13-slim-trixie` and copies only the necessary virtual environment to the final production image `[ Dockerfile:1-45 ]()`.
*   **Persistence**: Four main volumes are defined to ensure user data, logs, and plugins survive container restarts: `/octobot/backtesting`, `/octobot/logs`, `/octobot/tentacles`, and `/octobot/user` `[ Dockerfile:68-71 ]()`.
*   **Entrypoint Logic**: The `docker-entrypoint.sh` script handles initial configuration setup, such as injecting `OCTOBOT_CONFIG` into the `config.json` file before launching the main process `[ docker/docker-entrypoint.sh:7-9 ]()`. It also executes `tunnel.sh` for Cloudflare tunnel setup `[ docker/docker-entrypoint.sh:11 ]()`.
*   **Health Monitoring**: A built-in health check monitors the web interface on port `5001` to ensure the bot is responsive `[ Dockerfile:75-76 ]()`.
*   **Cloudflare Integration**: A `tunnel.sh` script allows for secure remote access via Cloudflare Tunnels if a `CLOUDFLARE_TOKEN` is provided `[ docker/tunnel.sh:14-25 ]()`.
*   **Container Orchestration**: Standard deployments use `docker-compose.yml` which includes a `watchtower` service for automated image updates `[ docker-compose.yml:15-21 ]()`. An alternative `docker-compose.https.yml` is provided for deployments requiring HTTPS/SSL via Traefik `[ docker-compose.https.yml:1-50 ]()`.

For details on `docker-compose` setups and storage scripts, see [Docker Deployment](#12.2).

### Docker Infrastructure Association

This diagram maps Docker infrastructure components to the files and environment variables they manage during the container lifecycle.

```mermaid
graph LR
    subgraph "Container Runtime (Dockerfile)"
        DockerEntrypointSh["docker-entrypoint.sh"] --> OctoBotCLI["OctoBot CLI"]
        Healthcheck["HEALTHCHECK"] -- "curl http://127.0.0.1:5001" --> WebInterface["Web Interface (port 5001)"]
    end

    subgraph "Storage & Config"
        EnvOctobotConfig["ENV OCTOBOT_CONFIG"] --> UserConfigJson["/octobot/user/config.json"]
        VolumeUser["VOLUME /octobot/user"] --> UserConfigJson
        VolumeTentacles["VOLUME /octobot/tentacles"] --> TentaclesDir["/octobot/tentacles"]
        VolumeBacktesting["VOLUME /octobot/backtesting"] --> BacktestingDir["/octobot/backtesting"]
        VolumeLogs["VOLUME /octobot/logs"] --> LogsDir["/octobot/logs"]
    end

    subgraph "Networking & Connectivity"
        TunnelSh["tunnel.sh"] -- "cloudflared tunnel" --> CloudflareToken["CLOUDFLARE_TOKEN"]
        Expose5001["EXPOSE 5001"] --> WebInterface
    end
```
Sources: `[ Dockerfile:68-78 ]()`, `[ docker/docker-entrypoint.sh:1-18 ]()`, `[ docker/tunnel.sh:14-26 ]()`, `[ docker-compose.yml:1-21 ]()`, `[ docker-compose.https.yml:1-50 ]()`

---

## Updater System

To maintain security and access new features, OctoBot includes a specialized update mechanism capable of updating both the core application and its "tentacles."

*   **Self-Updates**: Depending on the distribution (Binary, Python, or Docker), the bot identifies the appropriate update strategy. Docker-based updates are often handled externally by `watchtower` `[ docker-compose.yml:15-21 ]()`.
*   **Tentacle Updates**: The bot can programmatically install and update tentacles using the `OctoBot tentacles --install` command, which is utilized during CI testing and manual deployment `[ .github/workflows/main.yml:160-161 ]()`.
*   **Version Management**: The infrastructure tracks versions via environment variables like `TENTACLES_URL_TAG` and `VERSION` to ensure compatibility between the bot core and its plugins `[ Dockerfile:34-37 ]()`.

For details on the `UpdaterFactory` and specific update implementations, see [Updater System](#12.3).

---

## Testing Infrastructure

The DevOps pipeline integrates several testing layers to ensure stability:
1.  **Unit Tests**: Focused on individual packages and logic defined in `pants.toml` `[ pants.toml:22-37 ]()` and executed via `pytest` `[ .github/workflows/main.yml:164-185 ]()`.
2.  **Package-Specific CI**: The CI pipeline dynamically detects if a package contains Rust code and runs `cargo clippy` and `cargo test` accordingly `[ .github/workflows/main.yml:98-106 ]()`.
3.  **Frontend Testing**: Automatically finds and runs `npm test` for tentacle-based web interfaces `[ .github/workflows/main.yml:194-203 ]()`.
4.  **Rust Backend Tests**: Validating high-performance Rust components within the Python environment via `pytest --backend=rust` `[ .github/workflows/main.yml:188-193 ]()`.
5.  **Integration Tests**: Validates complex subsystems like `octobot_sync` using `StarfishClient` and mock servers to test end-to-end data round-trips `[ packages/sync/tests/test_integration_cap_sync.py:126-134 ]()`.

For details on the testing framework, see [Testing](#13).

Sources:
- `[ .github/workflows/main.yml:1-205 ]()`
- `[ Dockerfile:1-79 ]()`
- `[ pants.toml:1-58 ]()`
- `[ docker/docker-entrypoint.sh:1-18 ]()`
- `[ docker/tunnel.sh:1-27 ]()`
- `[ docker-compose.yml:1-21 ]()`
- `[ docker-compose.https.yml:1-50 ]()`
- `[ packages/sync/tests/test_integration_cap_sync.py:126-170 ]()`

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [BUILD](BUILD)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.toml](Cargo.toml)
- [octobot/__init__.py](octobot/__init__.py)
- [octobot/community/wallet_backend/errors.py](octobot/community/wallet_backend/errors.py)
- [octobot/community/wallet_backend/wallet_storage.py](octobot/community/wallet_backend/wallet_storage.py)
- [packages/README.md](packages/README.md)
- [packages/services/octobot_services/enums.py](packages/services/octobot_services/enums.py)
- [packages/sync/tests/test_integration_cap_sync.py](packages/sync/tests/test_integration_cap_sync.py)
- [packages/sync/tests/test_integration_product_signals_server.py](packages/sync/tests/test_integration_product_signals_server.py)
- [packages/tentacles_manager/tests/configuration/test_tentacle_configuration.py](packages/tentacles_manager/tests/configuration/test_tentacle_configuration.py)
- [packages/tentacles_manager/tests/conftest.py](packages/tentacles_manager/tests/conftest.py)
- [pants-plugins/python_plugins/__init__.py](pants-plugins/python_plugins/__init__.py)
- [pants.toml](pants.toml)
- [tests/unit_tests/community/test_community_tentacles_package.py](tests/unit_tests/community/test_community_tentacles_package.py)
- [tests/unit_tests/community/test_tentacles_packages.py](tests/unit_tests/community/test_tentacles_packages.py)
- [tests/unit_tests/test_configuration_manager.py](tests/unit_tests/test_configuration_manager.py)
- [tests/unit_tests/test_octobot_version.py](tests/unit_tests/test_octobot_version.py)
- [tests/unit_tests/updater/test_updater.py](tests/unit_tests/updater/test_updater.py)

</details>



The OctoBot CI/CD pipeline is a multi-layered automation system designed to ensure code quality, package integrity, and seamless deployment across various platforms. It leverages GitHub Actions for primary orchestration, the Pants build system for monorepo management, and specialized workflows for Docker image generation and plugin (tentacle) distribution.

## Pipeline Architecture Overview

The pipeline is primarily defined in `.github/workflows/main.yml`, which orchestrates building, testing, and deployment. It manages a complex dependency graph between the core bot, internal packages, and external tentacles.

### Build and Test Flow
The CI process is triggered on pushes to `master`, `dev`, and all tags `[*]`, as well as on pull requests `[.github/workflows/main.yml:2-10]()`.

1.  **Wheel Building**: Uses the Pants build system to package the `OctoBot` distribution into a `.whl` file `[.github/workflows/main.yml:57-58]()`.
2.  **Parallel Testing**: Runs tests across multiple internal packages (e.g., `packages/trading`, `packages/evaluators`, `packages/node`) in parallel matrix jobs `[.github/workflows/main.yml:67-91]()`.
3.  **Linting**: Executes `pylint` using a centralized `standard.rc` configuration `[.github/workflows/main.yml:131-140]()`.
4.  **Rust Integration**: Detects Rust crates in packages and runs `cargo clippy` and `cargo test` if applicable `[.github/workflows/main.yml:41-51]()`.
5.  **Dockerization**: Builds multi-arch images (AMD64/ARM64) and pushes them to Docker Hub `[.github/workflows/main.yml:205-231]()`.

### Code-to-System Mapping: CI Components

This diagram maps the CI workflow names and jobs to the specific configuration files and build tools they utilize.

```mermaid
graph TD
    subgraph "GitHub_Actions_Space"
        MAIN_WF["main.yml (Workflow)"]
        JOB_BUILD["build (Job)"]
        JOB_TESTS["tests (Job)"]
        JOB_DOCKER["docker (Job)"]
    end

    subgraph "Code_Entity_Space"
        PANTS_CFG["pants.toml"]
        BUILD_FILE["BUILD"]
        PYTEST["pytest"]
        PYLINT["pylint"]
        HADOLINT["hadolint"]
        MATURIN["maturin"]
    end

    MAIN_WF --> JOB_BUILD
    MAIN_WF --> JOB_TESTS
    MAIN_WF --> JOB_DOCKER

    JOB_BUILD -- "executes" --> PANTS_CFG
    JOB_BUILD -- "references" --> BUILD_FILE
    JOB_BUILD -- "compiles_rust" --> MATURIN
    JOB_TESTS -- "runs" --> PYTEST
    JOB_TESTS -- "checks" --> PYLINT
    JOB_DOCKER -- "validates" --> HADOLINT
```
**Sources:** `[.github/workflows/main.yml:13-231]()`, `[pants.toml:1-9]()`, `[BUILD:155-183]()`.

---

## Pants Build System

OctoBot uses **Pants v2.30.0** to manage its monorepo structure `[pants.toml:3]()`. Pants provides fine-grained dependency tracking and caching, which is critical for a project with many sub-packages.

### Configuration and Targets
The `pants.toml` file defines the project roots, including the core `octobot` folder and various sub-packages in `packages/` `[pants.toml:16-39]()`. 

*   **python_distribution**: Defined in the root `BUILD` file, the `OctoBot` target manages the creation of the primary Python package, including entry points for the CLI `[BUILD:153-181]()`. The version is sourced from `octobot/__init__.py` `[BUILD:164]()`, which is `3.0.0-beta1` `[octobot/__init__.py:19]()`.
*   **pex_binary**: Creates an executable Python environment for the `start` command using `octobot.cli:main` `[BUILD:124-134]()`.
*   **Dependency Inference**: Pants automatically infers dependencies between packages by analyzing import statements `[pants.toml:45-49]()`.
*   **Docker Integration**: Pants manages Docker image builds via the `docker_image` target, which depends on the Python distribution wheels and configuration resources `[BUILD:194-211]()`.

**Sources:** `[pants.toml:1-58]()`, `[BUILD:1-211]()`, `[CLAUDE.md:5-14]()`, `[octobot/__init__.py:19]()`.

---

## Docker Pipeline

The Docker workflow handles the creation of production-ready images. It uses `docker/setup-buildx-action` to support multi-platform builds `[.github/workflows/main.yml:205-231]()`.

### Image Build Process
1.  **Hadolint**: The `Dockerfile` is linted to ensure best practices, ignoring specific rules like `DL3013` `[.github/workflows/main.yml:219-224]()`.
2.  **Wheel Injection**: The pre-built `.whl` from the build job is downloaded and installed inside the container to ensure the Docker image matches the tested code `[.github/workflows/main.yml:119-129]()`.
3.  **Tentacle Pre-installation**: Tentacles are bundled into the image during the build process using the `OctoBot tentacles --install` command `[.github/workflows/main.yml:154-162]()`.
4.  **Tagging**: Images are tagged based on the branch (e.g., `latest` for master, `staging` for dev) or git tags for releases `[.github/workflows/main.yml:225-231]()`.

**Sources:** `[.github/workflows/main.yml:204-231]()`, `[BUILD:194-211]()`.

---

## Testing Infrastructure

OctoBot employs a rigorous testing strategy divided into unit, functional, and distribution tests.

### Test Execution Logic
The CI job `tests` runs `pytest` with `xdist` (`-n auto`) for parallel execution `[.github/workflows/main.yml:163-187]()`. 

| Test Type | Description | Relevant Configuration |
| :--- | :--- | :--- |
| **Python Tests** | Standard unit and functional tests for Python modules. | `[BUILD:96-121]()` |
| **Rust Backend Tests** | Runs Python tests using the compiled Rust backend where available. | `[.github/workflows/main.yml:188-193]()` |
| **Frontend Tests** | Runs `npm test` for tentacle web interfaces by searching for `package.json`. | `[.github/workflows/main.yml:194-203]()` |
| **Monorepo Tests** | Tests for internal packages like `octobot_sync` or `octobot_node`. | `[.github/workflows/main.yml:76-90]()` |

### Code-to-Entity Space: Build and Test Entities

This diagram illustrates the relationship between build targets and test dependencies in the monorepo.

```mermaid
graph LR
    subgraph "Build_Target_Space"
        OCTOBOT_DIST["python_distribution(:OctoBot)"]
        START_PEX["pex_binary(:start)"]
        DOCKER_IMG["docker_image(:docker)"]
    end

    subgraph "Test_Dependency_Space"
        PY_TESTS["python_tests(:tests)"]
        TEST_UTILS["python_sources(:test_utils)"]
        REQS["python_requirements(:reqs)"]
    end

    OCTOBOT_DIST -- "depends_on" --> REQS
    START_PEX -- "entry_point" --> OCTOBOT_DIST
    PY_TESTS -- "uses" --> TEST_UTILS
    PY_TESTS -- "validates" --> OCTOBOT_DIST
    DOCKER_IMG -- "packages" --> OCTOBOT_DIST
```
**Sources:** `[BUILD:96-121]()`, `[BUILD:124-134]()`, `[BUILD:153-181]()`, `[BUILD:194-211]()`.

---

## Tentacle Packaging and Distribution

Tentacles (plugins) are handled separately from the core bot to allow for dynamic updates and isolated testing.

1.  **Packaging**: The CI uses `OctoBot tentacles -d packages/tentacles -p any_platform.zip` to create a distributable archive of all built-in tentacles `[.github/workflows/main.yml:160]()`.
2.  **Installation**: During testing, these tentacles are installed into a temporary `output` directory to validate that the core bot can load them correctly `[.github/workflows/main.yml:159-161]()`.
3.  **Import Logic**: Tentacles use a specific import priority, preferring the installed `tentacles.*` path over direct imports to ensure compatibility in both development and production environments `[CLAUDE.md:97-105]()`.
4.  **Unsigned Tentacles in Tests**: During testing, unsigned tentacles are allowed via the `ALLOW_UNSIGNED_TENTACLES` environment variable `[.github/workflows/main.yml:157]()` and global mocks in test fixtures `[packages/tentacles_manager/tests/conftest.py:31-44]()`.

**Sources:** `[.github/workflows/main.yml:154-162]()`, `[CLAUDE.md:51-75]()`, `[CLAUDE.md:97-105]()`, `[packages/tentacles_manager/tests/conftest.py:31-44]()`.

---

## Multi-Language Build (Rust + Python)

OctoBot packages can contain both Python code and colocated Rust crates compiled via [PyO3](https://pyo3.rs/) and [maturin](https://www.maturin.rs/).

*   **Workspace**: The root `Cargo.toml` defines a workspace for all crates located in `packages/*/crates/*` `[Cargo.toml:1-10]()`.
*   **Maturin**: Rust wheels are built using `maturin` and Pants during the `build` job `[.github/workflows/main.yml:53-58]()`.
*   **CI Validation**: The `build` job installs the Rust toolchain and runs `cargo clippy` and `cargo test` across the workspace to ensure Rust code quality `[.github/workflows/main.yml:41-51]()`.
*   **Feature Detection**: The CI job `tests` dynamically detects if a package has Rust components by checking for `Cargo.toml` in the package structure `[.github/workflows/main.yml:98-105]()`.

**Sources:** `[Cargo.toml:1-10]()`, `[.github/workflows/main.yml:41-58]()`, `[.github/workflows/main.yml:98-105]()`, `[.github/workflows/main.yml:188-193]()`.

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [docker-compose.https.yml](docker-compose.https.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/README.md](docker/README.md)
- [docker/docker-entrypoint.sh](docker/docker-entrypoint.sh)
- [docker/tunnel.sh](docker/tunnel.sh)
- [octobot/strategy_optimizer/strategy_test_suite.py](octobot/strategy_optimizer/strategy_test_suite.py)
- [tests/Dockerfile](tests/Dockerfile)
- [tests/docker-entrypoint.sh](tests/docker-entrypoint.sh)
- [tests/unit_tests/__init__.py](tests/unit_tests/__init__.py)
- [tests/unit_tests/strategy_optimizer/test_strategy_optimizer.py](tests/unit_tests/strategy_optimizer/test_strategy_optimizer.py)
- [tests/unit_tests/strategy_optimizer/test_strategy_test_suite.py](tests/unit_tests/strategy_optimizer/test_strategy_test_suite.py)

</details>



The OctoBot Docker deployment architecture is designed for high availability, portability, and ease of maintenance. It utilizes a multi-stage build process to minimize image size and separates persistent data into dedicated volumes. The deployment supports various networking configurations, including standard HTTP, automated HTTPS via Traefik/Let's Encrypt, and secure tunneling via Cloudflare.

## Multi-Stage Build Process

The `Dockerfile` employs a two-stage build to ensure that heavy compilation dependencies do not persist in the final production image.

### Build Stage: `base`
The first stage, named `base`, is responsible for compiling C-extensions and installing the OctoBot package into a virtual environment.
- **Base Image**: `python:3.13-slim-trixie` [Dockerfile:1]().
- **Dependencies**: Installs build essentials, `git`, `gcc`, and various development libraries required for Python packages like `cryptography`, `lxml`, and numerical libraries like `libopenblas-dev` [Dockerfile:5-19]().
- **Environment**: Sets `CRYPTOGRAPHY_DONT_BUILD_RUST=1` to support cross-platform builds (specifically `armv7`) without requiring a Rust compiler [Dockerfile:22]().
- **Installation**: Copies the wheel file from `dist/` and installs it into `/opt/venv` along with `extra_requirements.txt` [Dockerfile:24-30]().

### Final Stage
The final production image is optimized for runtime and security.
- **Base Image**: Re-uses `python:3.13-slim-trixie` to ensure a clean slate [Dockerfile:32]().
- **Artifact Transfer**: Copies the pre-configured virtual environment from the `base` stage [Dockerfile:45]().
- **Configuration**: Copies default configuration files and Docker-specific scripts [Dockerfile:46-47]().
- **Runtime Libraries**: Installs only the shared libraries necessary for execution (e.g., `curl`, `libxslt-dev`, `libjpeg62-turbo-dev`, `libopenblas-dev`) [Dockerfile:50-61]().

### Image Metadata and Health
- **Labels**: Includes versioning and maintainer metadata [Dockerfile:39-41]().
- **Health Check**: Runs every 15 seconds, attempting to `curl` the internal web interface on port `5001`. It allows 5 retries before marking the container as unhealthy [Dockerfile:75-76]().

**Sources:** [Dockerfile:1-79]()

## Container Entrypoint and Initialization

The container execution is managed by `docker-entrypoint.sh`, which handles configuration injection and external connectivity before launching the bot.

### Entrypoint Logic (`docker-entrypoint.sh`)
1. **Config Injection**: If the environment variable `OCTOBOT_CONFIG` is present, its content is written to `/octobot/user/config.json`. This allows users to pass an entire JSON configuration via environment variables [docker/docker-entrypoint.sh:7-9]().
2. **Tunneling**: Executes `tunnel.sh` to establish external access if configured [docker/docker-entrypoint.sh:12]().
3. **Execution**: Launches the bot using the `OctoBot` console script installed in the virtual environment, passing any command-line arguments [docker/docker-entrypoint.sh:18]().

### Cloudflare Tunneling (`tunnel.sh`)
OctoBot supports Cloudflare Tunnels for secure access without opening firewall ports.
- **Activation**: Triggered if `CLOUDFLARE_TOKEN` is provided [docker/tunnel.sh:14]().
- **Installation**: Dynamically installs the `cloudflared` package from the official Cloudflare repository within the container if the token is present [docker/tunnel.sh:17-22]().
- **Process**: Starts `cloudflared` as a background process, routing the internal `http://localhost:5001` to the Cloudflare network [docker/tunnel.sh:25]().

**Sources:** [docker/docker-entrypoint.sh:1-19](), [docker/tunnel.sh:1-27]()

## Volume Management and Data Persistence

OctoBot requires persistent storage for user data, logs, and plugins. The `Dockerfile` defines four primary volumes:

| Volume Path | Purpose |
| :--- | :--- |
| `/octobot/backtesting` | Stores historical market data and backtesting results [Dockerfile:68](). |
| `/octobot/logs` | Stores application logs for debugging and auditing [Dockerfile:69](). |
| `/octobot/tentacles` | Stores installed strategy and evaluator plugins (Tentacles) [Dockerfile:70](). |
| `/octobot/user` | Stores `config.json`, trading profiles, and the local database [Dockerfile:71](). |

### Storage Flow Diagram

This diagram illustrates how the `OctoBot` runtime interacts with the defined Docker volumes and the code entities responsible for them.

```mermaid
graph TD
    subgraph "Container Runtime"
        OB_CLI["OctoBot CLI (octobot/cli.py)"]
        TM_MGR["TentaclesManager (octobot/tentacles/manager.py)"]
        CFG_MGR["ConfigurationManager (octobot/configuration/manager.py)"]
    end

    subgraph "Docker Volumes"
        V_USER["/octobot/user"]
        V_LOGS["/octobot/logs"]
        V_TENT["/octobot/tentacles"]
        V_BACK["/octobot/backtesting"]
    end

    CFG_MGR -->| "Reads/Writes config.json" | V_USER
    TM_MGR -->| "Installs/Loads Packages" | V_TENT
    OB_CLI -->| "Writes Runtime Logs" | V_LOGS
    OB_CLI -->| "Stores OHLCV Data" | V_BACK
```

**Sources:** [Dockerfile:68-71](), [docker-compose.yml:6-10]()

## Deployment Orchestration

OctoBot provides multiple `docker-compose` configurations to cater to different security and storage requirements.

### Standard Setup (`docker-compose.yml`)
The default setup exposes the web interface on a configurable port (defaulting to 80) and includes `watchtower` for automated image updates.
- **Service `octobot`**: Uses the `drakkarsoftware/octobot:stable` image tag and maps the four standard volumes [docker-compose.yml:4-13]().
- **Service `watchtower`**: Monitors the `octobot` container and automatically pulls/restarts when a new image is pushed to the registry [docker-compose.yml:15-21]().

### HTTPS/SSL Setup (`docker-compose.https.yml`)
For secure public access, OctoBot integrates with **Traefik** as a reverse proxy.
- **Traefik Integration**: Handles SSL termination using Let's Encrypt [docker-compose.https.yml:21-43]().
- **Routing**: OctoBot is labeled with `traefik.http.routers.octobot.rule` to match a specific `HOST` environment variable [docker-compose.https.yml:9]().
- **Automatic Redirection**: Traefik is configured to redirect all HTTP traffic to HTTPS via the `websecure` entrypoint [docker-compose.https.yml:27-31]().

### Deployment Entity Mapping

This diagram maps the Docker Compose services to their roles and the corresponding code entrypoints.

```mermaid
graph LR
    subgraph "External Traffic"
        HTTP["Port 80"]
        HTTPS["Port 443"]
    end

    subgraph "Docker Host"
        subgraph "Reverse Proxy"
            T["traefik:v2"]
        end
        
        subgraph "Application"
            OB_S["octobot:stable"]
            EP["docker-entrypoint.sh"]
            OS["OctoBot CLI"]
        end

        subgraph "Maintenance"
            WT["watchtower"]
        end
    end

    HTTP --> T
    HTTPS --> T
    T -->| "Forward to 5001" | OB_S
    OB_S -- "ENTRYPOINT" --> EP
    EP -- "Executes" --> OS
    WT -->| "docker.sock" | OB_S
```

**Sources:** [docker-compose.yml:1-21](), [docker-compose.https.yml:1-50](), [docker/docker-entrypoint.sh:17-18]()

## Testing in Docker

OctoBot includes a specialized Docker environment for running automated tests. The `tests/Dockerfile` extends the standard OctoBot image to include development requirements and test scripts.

- **Test Entrypoint**: `tests/docker-entrypoint.sh` manages the test lifecycle.
- **Tentacle Installation**: Before running tests, the entrypoint attempts to install all tentacles using `OctoBot tentacles --install -a` [tests/docker-entrypoint.sh:7-13]().
- **Execution**: Runs `pytest` while ignoring specific exchange integration tests that require live credentials [tests/docker-entrypoint.sh:16]().

**Sources:** [tests/Dockerfile:1-13](), [tests/docker-entrypoint.sh:1-17]()

---

# Page: Updater System

# Updater System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD](BUILD)
- [octobot/__init__.py](octobot/__init__.py)
- [octobot/api/updater.py](octobot/api/updater.py)
- [octobot/community/tentacles_packages.py](octobot/community/tentacles_packages.py)
- [octobot/updater/__init__.py](octobot/updater/__init__.py)
- [octobot/updater/binary_updater.py](octobot/updater/binary_updater.py)
- [octobot/updater/python_updater.py](octobot/updater/python_updater.py)
- [octobot/updater/updater.py](octobot/updater/updater.py)
- [octobot/updater/updater_factory.py](octobot/updater/updater_factory.py)
- [packages/tentacles_manager/tests/configuration/test_tentacle_configuration.py](packages/tentacles_manager/tests/configuration/test_tentacle_configuration.py)
- [packages/tentacles_manager/tests/conftest.py](packages/tentacles_manager/tests/conftest.py)
- [tests/unit_tests/community/test_community_tentacles_package.py](tests/unit_tests/community/test_community_tentacles_package.py)
- [tests/unit_tests/community/test_tentacles_packages.py](tests/unit_tests/community/test_tentacles_packages.py)
- [tests/unit_tests/test_configuration_manager.py](tests/unit_tests/test_configuration_manager.py)
- [tests/unit_tests/test_octobot_version.py](tests/unit_tests/test_octobot_version.py)
- [tests/unit_tests/updater/__init__.py](tests/unit_tests/updater/__init__.py)
- [tests/unit_tests/updater/test_updater.py](tests/unit_tests/updater/test_updater.py)

</details>



The OctoBot Updater System is responsible for managing the lifecycle of the bot's core software and its associated tentacles. It provides an abstraction layer to handle updates across different distribution methods, including Python source/pip installations and standalone binary distributions.

## Architecture Overview

The system is built around the `Updater` base class and specialized implementations for different environments. The `UpdaterFactory` determines the appropriate updater at runtime based on the bot's installation type.

### Key Components

| Component | Description |
| :--- | :--- |
| `Updater` | Abstract base class defining the interface for version checking and update execution [octobot/updater/updater.py:25-28](). |
| `UpdaterFactory` | Logic to instantiate the correct updater based on `os_util.get_octobot_type()` [octobot/updater/updater_factory.py:24-33](). |
| `PythonUpdater` | Handles updates for source installations using `git` or `pip` [octobot/updater/python_updater.py:29-32](). |
| `BinaryUpdater` | Handles updates for PyInstaller-generated executables by downloading new binaries from GitHub [octobot/updater/binary_updater.py:50-54](). |
| `Tentacles Packages` | Module for calculating tentacle installation/uninstallation needs based on bot version [octobot/community/tentacles_packages.py:21-27](). |

### Updater Selection Logic
The `create_updater` function in `updater_factory.py` maps the environment to an implementation:
- **DOCKER**: Returns `None`. Updates for Docker are handled by pulling new images rather than internal self-updates [octobot/updater/updater_factory.py:27-28]().
- **BINARY**: Returns `BinaryUpdater` [octobot/updater/binary_updater.py:50-54]() via [octobot/updater/updater_factory.py:29-30]().
- **PYTHON**: Returns `PythonUpdater` [octobot/updater/python_updater.py:29-32]() via [octobot/updater/updater_factory.py:31-32]().

**Sources:** [octobot/updater/updater.py:25-28](), [octobot/updater/updater_factory.py:24-33](), [octobot/api/updater.py:20-21]().

---

## Update Workflow

The update process follows a standardized sequence: checking for updates, applying the core update, updating tentacles, and restarting the process.

### Core Logic Flow
The `Updater.update()` method orchestrates the sequence:
1.  `update_impl()`: Executes the specific logic to replace the bot's core files [octobot/updater/updater.py:65]().
2.  `post_update()`: Triggered upon success to synchronize tentacles [octobot/updater/updater.py:57-60, 66]().
3.  `update_tentacles()`: Downloads tentacles compatible with the new version [octobot/updater/updater.py:47-55]().
4.  `restart_bot()`: Restarts the process to load new code [octobot/updater/updater.py:59]().

### Implementation Details

#### PythonUpdater
Supports two modes based on the presence of a `.git` directory [octobot/updater/python_updater.py:32]():
- **Git Mode**: Performs `self._run_git_fetch()` [octobot/updater/python_updater.py:38, 107-110]() and `self._run_git_checkout_tag()` [octobot/updater/python_updater.py:78, 121-128]().
- **Pip Mode**: Fetches version data from PyPI via `_get_latest_pypi_version_data()` [octobot/updater/python_updater.py:44, 50-60]() and runs `_run_pip_update_package()` [octobot/updater/python_updater.py:82, 136-137](). This mode requires the `ENABLE_PYTHON_UPDATER` environment variable to be set [octobot/updater/python_updater.py:35, 76]().

#### BinaryUpdater
Specifically designed for standalone executables:
- **Platform Detection**: Identifies OS and architecture (e.g., Windows x64, Linux ARM) via `_create_release_asset_name()` to match GitHub release assets [octobot/updater/binary_updater.py:105-126]().
- **Atomic Replacement**: Downloads the new binary with a `.new` suffix [octobot/updater/binary_updater.py:130](), renames the current binary to `.bak` [octobot/updater/binary_updater.py:147-152](), and moves the new one into place [octobot/updater/binary_updater.py:153]().
- **Permissions**: Automatically grants execution rights on non-Windows platforms using `os.chmod` and `stat.S_IEXEC` [octobot/updater/binary_updater.py:155-156]().

### Update Execution Diagram

```mermaid
sequenceDiagram
    participant UI as "Web Interface / CLI"
    participant UF as "UpdaterFactory"
    participant U as "Updater Implementation"
    participant GH as "GitHub / PyPI"
    participant TM as "TentaclesManager"

    UI->>UF: "create_updater()"
    UF-->>UI: "BinaryUpdater / PythonUpdater"
    UI->>U: "update()"
    U->>U: "update_impl()"
    U->>GH: "Download Core Files / Binary"
    U->>U: "post_update()"
    U->>U: "update_tentacles()"
    U->>TM: "install_all_tentacles(bot_version)"
    U->>UI: "restart_bot()"
```
**Sources:** [octobot/updater/updater.py:47-67](), [octobot/updater/python_updater.py:34-45](), [octobot/updater/binary_updater.py:58-64]().

---

## Tentacle Synchronization

Updating the bot core often requires updating tentacles to maintain compatibility. The system uses version strings and placeholders to verify and fetch compatible packages.

### Tentacle Update Logic
The `update_tentacles` method in `updater.py` ensures:
- **Version Compatibility**: Fetches the `bot_version` from the updater and requests tentacles matching that version [octobot/updater/updater.py:48, 51-55]().
- **Source Resolution**: Uses `configuration_manager.get_default_tentacles_url(version=bot_version)` to find the correct repository [octobot/updater/updater.py:52]().
- **Authentication**: Integrates `authentication.Authenticator` to include user-specific saved package URLs [octobot/updater/updater.py:49-50]().

### Tentacle Package Management
The module `octobot/community/tentacles_packages.py` handles the logic for determining which packages to add or remove:
- `get_to_install_and_remove_tentacles`: Compares `installed_community_package_urls` against `additional_tentacles_package_urls` and environment variables [octobot/community/tentacles_packages.py:45-64]().
- `adapt_url_to_bot_version`: Replaces `constants.VERSION_PLACEHOLDER` in URLs with the target bot version to ensure the correct package version is downloaded [octobot/community/tentacles_packages.py:39-42]().
- `has_tentacles_to_install_and_uninstall_tentacles_if_necessary`: High-level entry point that checks for pending installations and triggers `uninstall_tentacles` if needed [octobot/community/tentacles_packages.py:21-36]().

### Entity Mapping: Update Commands to Code

```mermaid
graph TD
    subgraph "Updater Space (octobot/updater/)"
        UPD_BASE["Updater.update_tentacles"]
        UPD_PY["PythonUpdater"]
        UPD_BIN["BinaryUpdater"]
    end

    subgraph "Tentacle Logic (octobot/community/)"
        TP_MAIN["tentacles_packages.py"]
        TP_URL["adapt_url_to_bot_version"]
        TP_DIFF["get_to_install_and_remove_tentacles"]
    end

    subgraph "Management (octobot_tentacles_manager/)"
        TM_API["tentacles_manager_api"]
    end

    UPD_BASE -->|calls| TM_API
    TP_MAIN -->|uses| TP_URL
    TP_MAIN -->|calls| TP_DIFF
    TP_DIFF -->|queries| TM_API
```
**Sources:** [octobot/updater/updater.py:47-55](), [octobot/community/tentacles_packages.py:21-42, 45-58]().

---

## Key Functions and Classes

### `Updater` Class [octobot/updater/updater.py:25]()
- `should_be_updated()`: Compares `get_latest_version()` against `constants.VERSION` using `packaging_version.parse` [octobot/updater/updater.py:29-37]().
- `update_tentacles()`: Orchestrates the re-installation of tentacles for the target version via `commands.install_all_tentacles` [octobot/updater/updater.py:47-55]().

### `BinaryUpdater` Class [octobot/updater/binary_updater.py:50]()
- `_get_latest_release_data()`: Queries the GitHub API for the latest release metadata [octobot/updater/binary_updater.py:70-80]().
- `_create_release_asset_name()`: Constructs the expected filename based on `os_util.get_os()` and machine architecture (e.g. `x64` or `arm_x64`) [octobot/updater/binary_updater.py:105-126]().
- `_download_binary()`: Uses `aiohttp_util.download_stream_file` to perform a non-blocking download of the executable [octobot/updater/binary_updater.py:128-143]().

### `PythonUpdater` Class [octobot/updater/python_updater.py:29]()
- `get_latest_version()`: Checks for updates via Git tags or PyPI data based on the environment [octobot/updater/python_updater.py:34-45]().
- `_run_pip_command()`: Executes pip as a module via `sys.executable` and `shlex_quote` to ensure the correct environment is updated [octobot/updater/python_updater.py:89-96]().
- `_run_git_command()`: Wrapper for `subprocess.check_output` to interact with the local repository using the `git` executable [octobot/updater/python_updater.py:98-105]().

**Sources:** [octobot/updater/updater.py:25-67](), [octobot/updater/binary_updater.py:50-156](), [octobot/updater/python_updater.py:29-141]().

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev_requirements.txt](dev_requirements.txt)
- [octobot/backtesting/abstract_backtesting_test.py](octobot/backtesting/abstract_backtesting_test.py)
- [octobot/community/errors_upload/sentry_aiohttp_transport.py](octobot/community/errors_upload/sentry_aiohttp_transport.py)
- [octobot/strategy_optimizer/optimizer_data_files/ExchangeHistoryDataCollector_1711122002.311132.data](octobot/strategy_optimizer/optimizer_data_files/ExchangeHistoryDataCollector_1711122002.311132.data)
- [setup.cfg](setup.cfg)
- [tests/functional_tests/evaluators_tests/__init__.py](tests/functional_tests/evaluators_tests/__init__.py)
- [tests/functional_tests/evaluators_tests/abstract_TA_test.py](tests/functional_tests/evaluators_tests/abstract_TA_test.py)
- [tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py](tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py)
- [tests/static/AbstractExchangeHistoryCollector_1586017993.616272.data](tests/static/AbstractExchangeHistoryCollector_1586017993.616272.data)
- [tests/static/config.json](tests/static/config.json)
- [tests/static/default_tentacles_config.json](tests/static/default_tentacles_config.json)
- [tests/test_utils/config.py](tests/test_utils/config.py)
- [tests/test_utils/data_bank.py](tests/test_utils/data_bank.py)
- [tests/test_utils/memory_check_util.py](tests/test_utils/memory_check_util.py)
- [tests/unit_tests/community/errors_upload/test_sentry_aiohttp_transport.py](tests/unit_tests/community/errors_upload/test_sentry_aiohttp_transport.py)

</details>



OctoBot utilizes a comprehensive testing strategy to ensure the reliability of its trading engine, evaluator logic, and exchange integrations. The test suite is divided into several layers, ranging from isolated unit tests to full-system functional tests and live exchange integration validation.

### Test Architecture Overview

The testing infrastructure is designed to validate both the core `octobot` package and its various modular sub-packages (e.g., `octobot_trading`, `octobot_evaluators`, `octobot_backtesting`). OctoBot relies on `pytest` as its primary test runner, supported by plugins like `pytest-asyncio` for handling the bot's heavy reliance on asynchronous operations [dev_requirements.txt:1-2]().

| Test Category | Description | Primary Location |
| :--- | :--- | :--- |
| **Unit Tests** | Tests individual components (e.g., `SentryAiohttpTransport`) in isolation using mocks. | `tests/unit_tests/` |
| **Functional Tests** | Validates end-to-end flows like bot startup, TA evaluator reactions, and backtesting. | `tests/functional_tests/` |
| **Exchange Tests** | Authenticated tests against real exchange APIs using CCXT connectors. | `tentacles/Trading/Exchange/tests/` |
| **Interface Tests** | Validates Web UI routes and plugin distribution logic. | `packages/tentacles/Services/Interfaces/web_interface/tests/` |

The following diagram illustrates the relationship between the testing frameworks and the code entities they target:

**Testing Framework to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Test_Space"
        UT["pytest_(Unit_Tests)"]
        FT["pytest_(Functional_Tests)"]
        BT["AbstractBacktestingTest"]
        TA["AbstractTATest"]
    end

    subgraph "Code_Entity_Space"
        OB["octobot.octobot.OctoBot"]
        IB["octobot.api.backtesting.create_independent_backtesting"]
        EM["octobot_trading.exchanges.exchange_manager.ExchangeManager"]
        DB["tests.test_utils.data_bank.DataBank"]
    end

    UT -.->|Mocks_&_Validates| OB
    FT -.->|Launches| OB
    FT -.->|Uses_Static_Data| DB
    BT -.->|Initializes| IB
    TA -.->|Mocks| EM
```
Sources: [tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py:37-38](), [tests/test_utils/data_bank.py:40-57](), [tests/functional_tests/evaluators_tests/abstract_TA_test.py:37-43](), [octobot/backtesting/abstract_backtesting_test.py:123-131]().

---

### 13.1 Unit & Functional Tests
Unit tests focus on logic in isolation. For example, the `SentryAiohttpTransport` is tested by ensuring the `AiohttpWorker` correctly manages the queue and asynchronous sessions [octobot/community/errors_upload/sentry_aiohttp_transport.py:172-181](). The `test_upload_error` unit test validates that errors and exceptions are correctly queued and sent via the `sentry_init` fixture [tests/unit_tests/community/errors_upload/test_sentry_aiohttp_transport.py:84-110]().

Functional tests simulate real-world operations:
- **Launch Test**: Ensures the `OctoBot` instance can initialize and shut down cleanly.
- **Backtesting Tests**: Validate the consistency of the backtesting engine. The `AbstractStrategyTest` class provides a framework for running backtests with specific configurations and asserting profitability results [tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py:53-63]().
- **TA Evaluator Tests**: Uses `AbstractTATest` and the `DataBank` to replay historical market scenarios to verify technical analysis signals [tests/functional_tests/evaluators_tests/abstract_TA_test.py:48-80]().
- **Memory Check**: A specialized utility `run_independent_backtestings_with_memory_check` uses `ErrorContainer` to ensure no objects are leaked after a backtesting run by checking remaining objects via `check_independent_backtesting_remaining_objects` [tests/test_utils/memory_check_util.py:29-61]().

For details, see [Unit & Functional Tests](#13.1).

### 13.2 Exchange Integration Tests
Exchange tests ensure that the CCXT-based connectors correctly handle order placement and balance fetching. These tests validate the `ExchangeManager` and `ExchangeSymbolData` interactions [tests/test_utils/data_bank.py:54-55]().

The framework provides:
- `AbstractAuthenticatedExchangeTester`: Base class for REST API validation.
- `AbstractAuthenticatedFutureExchangeTester`: Specialized for leverage and margin trading.

For details, see [Exchange Integration Tests](#13.2).

### 13.3 Web Interface & Strategy Test Suites
The Web Interface is tested using a framework that validates route accessibility and plugin distribution.

The `StrategyTestSuite` is used by the `StrategyOptimizer` to run market scenarios against a strategy. Scenarios are provided by the `DataBank`, which includes specific modes like `sudden_dump_mode`, `sudden_pump_mode`, or `overall_flat_trend_mode` [tests/test_utils/data_bank.py:117-132](). The `AbstractStrategyTest` class provides a framework for testing strategy evaluators with specific trading modes and configurations [tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py:37-52]().

**Market Scenario Simulation**
```mermaid
graph LR
    subgraph "Data_Input"
        DB["tests.test_utils.data_bank.DataBank"]
    end

    subgraph "Scenarios"
        DUMP["sudden_dump_mode"]
        PUMP["sudden_pump_mode"]
        FLAT["overall_flat_trend_mode"]
    end

    subgraph "Evaluator_Logic"
        TA["tests.functional_tests.evaluators_tests.abstract_TA_test.AbstractTATest"]
        STRAT_TEST["tests.functional_tests.strategy_evaluators_tests.abstract_strategy_test.AbstractStrategyTest"]
    end

    DB --> DUMP
    DB --> PUMP
    DB --> FLAT
    DUMP --> TA
    PUMP --> TA
    FLAT --> TA
    TA -->|Asserts| RES_TA["TA_Signal_Accuracy"]
    DB --> STRAT_TEST
    STRAT_TEST -->|Asserts| RES_STRAT["Strategy_Profitability"]
```
Sources: [tests/test_utils/data_bank.py:117-132](), [tests/functional_tests/evaluators_tests/abstract_TA_test.py:128-145](), [tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py:53-63]().

For details, see [Web Interface & Strategy Test Suites](#13.3).

---

### CI/CD Integration
OctoBot uses an automated pipeline to run `pytest` across all packages. The bot also includes self-monitoring via Sentry; the `SentryAiohttpTransport` uses an `AiohttpWorker` to asynchronously upload error reports without blocking the main trading loop [octobot/community/errors_upload/sentry_aiohttp_transport.py:172-181]().

Sources: [dev_requirements.txt:1-5](), [octobot/community/errors_upload/sentry_aiohttp_transport.py:172-181](), [tests/unit_tests/community/errors_upload/test_sentry_aiohttp_transport.py:37-64]().

---

# Page: Unit & Functional Tests

# Unit & Functional Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev_requirements.txt](dev_requirements.txt)
- [octobot/api/__init__.py](octobot/api/__init__.py)
- [octobot/api/backtesting.py](octobot/api/backtesting.py)
- [octobot/api/strategy_optimizer.py](octobot/api/strategy_optimizer.py)
- [octobot/backtesting/abstract_backtesting_test.py](octobot/backtesting/abstract_backtesting_test.py)
- [octobot/backtesting/independent_backtesting.py](octobot/backtesting/independent_backtesting.py)
- [octobot/backtesting/octobot_backtesting.py](octobot/backtesting/octobot_backtesting.py)
- [octobot/community/errors_upload/sentry_aiohttp_transport.py](octobot/community/errors_upload/sentry_aiohttp_transport.py)
- [octobot/logger.py](octobot/logger.py)
- [octobot/octobot_backtesting_factory.py](octobot/octobot_backtesting_factory.py)
- [octobot/strategy_optimizer/optimizer_data_files/ExchangeHistoryDataCollector_1711122002.311132.data](octobot/strategy_optimizer/optimizer_data_files/ExchangeHistoryDataCollector_1711122002.311132.data)
- [octobot/strategy_optimizer/strategy_design_optimizer.py](octobot/strategy_optimizer/strategy_design_optimizer.py)
- [octobot/strategy_optimizer/strategy_optimizer.py](octobot/strategy_optimizer/strategy_optimizer.py)
- [octobot/strategy_optimizer/test_suite_result.py](octobot/strategy_optimizer/test_suite_result.py)
- [setup.cfg](setup.cfg)
- [tests/functional_tests/backtesting_tests/backtesting_test.py](tests/functional_tests/backtesting_tests/backtesting_test.py)
- [tests/functional_tests/evaluators_tests/__init__.py](tests/functional_tests/evaluators_tests/__init__.py)
- [tests/functional_tests/evaluators_tests/abstract_TA_test.py](tests/functional_tests/evaluators_tests/abstract_TA_test.py)
- [tests/functional_tests/launch_test/launch_test.py](tests/functional_tests/launch_test/launch_test.py)
- [tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py](tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py)
- [tests/static/AbstractExchangeHistoryCollector_1586017993.616272.data](tests/static/AbstractExchangeHistoryCollector_1586017993.616272.data)
- [tests/static/config.json](tests/static/config.json)
- [tests/static/default_tentacles_config.json](tests/static/default_tentacles_config.json)
- [tests/test_utils/bot_management.py](tests/test_utils/bot_management.py)
- [tests/test_utils/config.py](tests/test_utils/config.py)
- [tests/test_utils/data_bank.py](tests/test_utils/data_bank.py)
- [tests/test_utils/logging.py](tests/test_utils/logging.py)
- [tests/test_utils/memory_check_util.py](tests/test_utils/memory_check_util.py)
- [tests/unit_tests/community/errors_upload/test_sentry_aiohttp_transport.py](tests/unit_tests/community/errors_upload/test_sentry_aiohttp_transport.py)
- [tests/unit_tests/trading_modes_tests/trading_mode_test_toolkit.py](tests/unit_tests/trading_modes_tests/trading_mode_test_toolkit.py)

</details>



This page documents the testing infrastructure of OctoBot, covering unit tests for core logic, functional tests for end-to-end scenarios, and specialized utilities for data simulation, strategy optimization, and memory management.

## Testing Strategy Overview

OctoBot utilizes a multi-layered testing approach to ensure reliability across its distributed and asynchronous architecture:

1.  **Unit Tests**: Focused on individual components like Technical Analysis (TA) evaluators, trading logic, and community service integrations.
2.  **Functional Tests**: Validate the integration of multiple subsystems, including full bot startup, backtesting execution, and strategy optimization.
3.  **Data Bank & Simulation**: Uses historical market data to replay scenarios and verify evaluator reactions.
4.  **Resource Monitoring**: Includes automated memory leak detection for long-running processes like backtesting and optimizer campaigns.

The development environment requires `pytest`, `pytest-asyncio`, and `mock` for executing these suites [dev_requirements.txt:1-7]().

## Functional Testing Framework

Functional tests ensure that the bot's core entry points and lifecycle management function correctly in a simulated environment.

### Bot Launch Test
The launch test verifies that `OctoBot` can initialize, start all internal tasks, and shut down cleanly without hanging. It utilizes `octobot.commands.start_bot` and mocks external interfaces to isolate core logic.

- **Initialization**: Disables `WebInterface` and sets community identifiers to production mode [tests/functional_tests/launch_test/launch_test.py:37-38]().
- **Execution**: Runs the bot for a fixed duration (e.g., 10 seconds) using the `TaskManager` async loop [tests/functional_tests/launch_test/launch_test.py:43-46]().
- **Teardown**: The `stop_bot` function ensures all tasks, community sessions, and CCXT throttle tasks are cancelled to prevent zombie processes [tests/functional_tests/launch_test/launch_test.py:50-70]().

### Backtesting Functional Tests
These tests validate the `IndependentBacktesting` engine, ensuring that runs are deterministic and free of memory leaks.

- **Determinism**: The `_check_backtesting_results` function compares two identical backtesting runs to ensure `previous_profitability == current_profitability` [tests/functional_tests/backtesting_tests/backtesting_test.py:150-153]().
- **Data Synchronization**: Tests cover various scenarios: single file, double synchronized files, and partially synchronized files (common part only vs. full range) [tests/functional_tests/backtesting_tests/backtesting_test.py:53-121]().
- **Lifecycle Management**: `IndependentBacktesting` manages the `OctoBotBacktesting` instance, handling initialization, time window configuration, and data fetching [octobot/backtesting/independent_backtesting.py:91-106](), [octobot/backtesting/octobot_backtesting.py:104-142]().

**Backtesting Data Flow**
```mermaid
graph TD
    subgraph "TestExecution"
        ["test_single_data_file_backtesting"] --> ["run_independent_backtesting"]
    end

    subgraph "OctoBot_API_Space"
        ["run_independent_backtesting"] --> ["octobot.api.backtesting.create_independent_backtesting"]
        ["octobot.api.backtesting.create_independent_backtesting"] --> ["IndependentBacktesting_Instance"]
        ["IndependentBacktesting_Instance"] --> ["octobot.api.backtesting.initialize_and_run_independent_backtesting"]
    end

    subgraph "OctoBot_Core_Space"
        ["IndependentBacktesting_Instance"] -- "delegates to" --> ["OctoBotBacktesting"]
        ["OctoBotBacktesting"] --> ["octobot_backtesting.api.start_backtesting"]
    end

    subgraph "Validation"
        ["IndependentBacktesting_Instance"] --> ["octobot_trading.api.get_profitability_stats"]
        ["octobot_trading.api.get_profitability_stats"] --> ["Assert_Determinism"]
        ["IndependentBacktesting_Instance"] --> ["octobot.api.backtesting.check_independent_backtesting_remaining_objects"]
    end
```
Sources: [tests/functional_tests/backtesting_tests/backtesting_test.py:25-52](), [octobot/api/backtesting.py:21-60](), [octobot/backtesting/independent_backtesting.py:91-121](), [octobot/backtesting/octobot_backtesting.py:104-139]()

## Evaluator & Strategy Testing Framework

Evaluators and strategies are tested using a "Black Box" approach where known market moves are replayed to verify signal accuracy and profitability.

### Abstract TA Testing
The `AbstractTATest` class provides a template for testing Technical Analysis evaluators against specific market conditions [tests/functional_tests/evaluators_tests/abstract_TA_test.py:27-32]().

- **Stress Testing**: Replays entire datasets and ensures the evaluator produces a non-neutral signal at a minimum frequency (default 75%) [tests/functional_tests/evaluators_tests/abstract_TA_test.py:85-121]().
- **Market Scenarios**: Specific methods test reactions to:
    - **Dumps/Pumps**: Sudden price drops or rises [tests/functional_tests/evaluators_tests/abstract_TA_test.py:128-142]().
    - **Over-bought/Over-sold**: Reversion scenarios [tests/functional_tests/evaluators_tests/abstract_TA_test.py:64-74]().

### Strategy Evaluator Tests
Strategies are tested via the `AbstractStrategyTest` which utilizes `octobot_api` to create independent backtesting runs [tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py:37-66]().

- **Configuration Injection**: It dynamically updates the `tentacles_setup_config` to activate only the strategy under test and its required sub-evaluators [tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py:78-98]().
- **Profitability Validation**: Compares the backtesting `run_profitability` against a hardcoded expected value using `trading_api.get_profitability_stats` [tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py:53-62]().

### Strategy Optimizer Tests
The Strategy Optimizer system is tested through its ability to manage multi-processed optimization campaigns.

- **Design Optimization**: `StrategyDesignOptimizer` manages the distribution of backtesting runs across CPU cores using `multiprocessing.Queue` and `multiprocessing.Pool` [octobot/strategy_optimizer/strategy_design_optimizer.py:135-162]().
- **API Integration**: The `octobot.api.strategy_optimizer` provides high-level functions to create, resume, and report on optimization campaigns [octobot/api/strategy_optimizer.py:22-58]().

Sources: [tests/functional_tests/evaluators_tests/abstract_TA_test.py:27-142](), [tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py:37-98](), [octobot/strategy_optimizer/strategy_design_optimizer.py:135-162](), [octobot/api/strategy_optimizer.py:22-58]()

## Test Utilities

### Data Bank
The `DataBank` class is the central repository for historical OHLCV data used in tests. It wraps `ExchangeDataImporter` to provide specific market "modes" [tests/test_utils/data_bank.py:40-46]().

| Mode | Description | Source |
| :--- | :--- | :--- |
| `rise_after_over_sold_mode` | Replays a recovery from a dip. | [tests/test_utils/data_bank.py:102-107]() |
| `sudden_dump_mode` | Replays a heavy price drop. | [tests/test_utils/data_bank.py:117-119]() |
| `sudden_pump_mode` | Replays a heavy price pump. | [tests/test_utils/data_bank.py:123-125]() |
| `overall_flat_trend_mode` | Replays a long period of low volatility. | [tests/test_utils/data_bank.py:132-144]() |

### Memory Check Utility
To prevent regressions in resource usage during heavy backtesting, the `run_independent_backtestings_with_memory_check` utility is used [tests/test_utils/memory_check_util.py:29-31]().

1.  Runs backtesting multiple times (default 3) [tests/test_utils/memory_check_util.py:44]().
2.  Calls `stop_independent_backtesting(memory_check=True)` [tests/test_utils/memory_check_util.py:58]().
3.  Uses `check_independent_backtesting_remaining_objects` to verify that all `ExchangeManager`, `Trader`, and `Evaluator` instances have been garbage collected [tests/test_utils/memory_check_util.py:60]().

### Sentry Transport Testing
OctoBot includes tests for its custom Sentry transport `SentryAiohttpTransport` to ensure error reporting works asynchronously without blocking the bot's main loop [octobot/community/errors_upload/sentry_aiohttp_transport.py:28-37]().

**Entity Mapping: Testing Infrastructure**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        ["Test Configuration"]
        ["Historical Data"]
        ["Trading Logic"]
        ["Optimization Engine"]
    end

    subgraph "Code_Entity_Space"
        ["Test Configuration"] --> ["tests/static/config.json"]
        ["Test Configuration"] --> ["tests/test_utils/config.py::load_test_tentacles_config"]
        ["Historical Data"] --> ["tests/test_utils/data_bank.py::DataBank"]
        ["Historical Data"] --> ["tests/static/*.data"]
        ["Trading Logic"] --> ["tests/unit_tests/trading_modes_tests/trading_mode_test_toolkit.py"]
        ["Optimization Engine"] --> ["octobot/strategy_optimizer/strategy_design_optimizer.py::StrategyDesignOptimizer"]
    end
```
Sources: [tests/test_utils/data_bank.py:40-55](), [tests/test_utils/memory_check_util.py:19-26](), [tests/static/config.json:1-40](), [octobot/strategy_optimizer/strategy_design_optimizer.py:63-93](), [tests/unit_tests/trading_modes_tests/trading_mode_test_toolkit.py:25-52]()

## Configuration for Tests

Tests use a dedicated static configuration to ensure isolation from the user's local `config.json`.

- **Test Config**: Located at `tests/static/config.json`, it defines a limited set of exchanges (e.g., `binanceus`) and a list of static data files for backtesting [tests/static/config.json:7-38]().
- **Tentacle Activation**: Configuration for tests is loaded via `load_test_tentacles_config` which points to `default_tentacles_config.json` [tests/test_utils/config.py:18-22]().
- **Simulator Settings**: Strategy tests often force fees to 0 via the `CONFIG_SIMULATOR` keys to simplify profitability assertions [tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py:44-47]().

Sources: [tests/static/config.json:1-40](), [tests/test_utils/config.py:18-23](), [tests/functional_tests/strategy_evaluators_tests/abstract_strategy_test.py:40-51]()

---

# Page: Exchange Integration Tests

# Exchange Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [additional_tests/exchanges_tests/__init__.py](additional_tests/exchanges_tests/__init__.py)
- [additional_tests/exchanges_tests/abstract_authenticated_exchange_tester.py](additional_tests/exchanges_tests/abstract_authenticated_exchange_tester.py)
- [additional_tests/exchanges_tests/abstract_authenticated_future_exchange_tester.py](additional_tests/exchanges_tests/abstract_authenticated_future_exchange_tester.py)
- [additional_tests/exchanges_tests/test_ascendex.py](additional_tests/exchanges_tests/test_ascendex.py)
- [additional_tests/exchanges_tests/test_binance.py](additional_tests/exchanges_tests/test_binance.py)
- [additional_tests/exchanges_tests/test_binance_futures.py](additional_tests/exchanges_tests/test_binance_futures.py)
- [additional_tests/exchanges_tests/test_bingx.py](additional_tests/exchanges_tests/test_bingx.py)
- [additional_tests/exchanges_tests/test_bitget.py](additional_tests/exchanges_tests/test_bitget.py)
- [additional_tests/exchanges_tests/test_bybit.py](additional_tests/exchanges_tests/test_bybit.py)
- [additional_tests/exchanges_tests/test_bybit_futures.py](additional_tests/exchanges_tests/test_bybit_futures.py)
- [additional_tests/exchanges_tests/test_coinbase.py](additional_tests/exchanges_tests/test_coinbase.py)
- [additional_tests/exchanges_tests/test_coinex.py](additional_tests/exchanges_tests/test_coinex.py)
- [additional_tests/exchanges_tests/test_cryptocom.py](additional_tests/exchanges_tests/test_cryptocom.py)
- [additional_tests/exchanges_tests/test_hollaex.py](additional_tests/exchanges_tests/test_hollaex.py)
- [additional_tests/exchanges_tests/test_kucoin.py](additional_tests/exchanges_tests/test_kucoin.py)
- [additional_tests/exchanges_tests/test_kucoin_futures.py](additional_tests/exchanges_tests/test_kucoin_futures.py)
- [additional_tests/exchanges_tests/test_mexc.py](additional_tests/exchanges_tests/test_mexc.py)
- [additional_tests/exchanges_tests/test_okx.py](additional_tests/exchanges_tests/test_okx.py)
- [additional_tests/exchanges_tests/test_okx_futures.py](additional_tests/exchanges_tests/test_okx_futures.py)
- [additional_tests/exchanges_tests/test_phemex.py](additional_tests/exchanges_tests/test_phemex.py)

</details>



The Exchange Integration Testing framework in OctoBot is designed to validate the interaction between the bot's abstraction layers and real cryptocurrency exchange APIs. Unlike unit tests that mock exchange responses, these integration tests perform live authenticated requests to ensure that order placement, portfolio fetching, and trade parsing work correctly across different exchange implementations.

## Testing Framework Architecture

The framework is built on a hierarchical structure of abstract testers that define standard test cases for spot and futures trading. Each supported exchange implements a concrete subclass of these testers, overriding configuration parameters specific to that exchange's API behavior.

### Class Hierarchy and Data Flow

The following diagram illustrates how the abstract testers provide the logic while specific exchange files provide the configuration and credentials.

**Exchange Test Entity Relationship**
```mermaid
graph TD
    subgraph "Abstract Logic Space"
        ["AbstractAuthenticatedExchangeTester"]
        ["AbstractAuthenticatedFutureExchangeTester"]
    end

    subgraph "Concrete Implementation Space"
        ["TestBinanceAuthenticatedExchange"]
        ["TestKucoinFuturesAuthenticatedExchange"]
        ["TestBybitAuthenticatedExchange"]
        ["TestHollaexAuthenticatedExchange"]
        ["TestMEXCAuthenticatedExchange"]
        ["TestCoinbaseAuthenticatedExchange"]
        ["TestBingxAuthenticatedExchange"]
        ["TestAscendexAuthenticatedExchange"]
    end

    subgraph "Configuration & Auth"
        ["ENV / .env Variables"]
        ["get_authenticated_exchange_manager"]
    end

    ["AbstractAuthenticatedExchangeTester"] --> ["AbstractAuthenticatedFutureExchangeTester"]
    ["AbstractAuthenticatedExchangeTester"] -- "Inherited by Spot" --> ["TestBinanceAuthenticatedExchange"]
    ["AbstractAuthenticatedExchangeTester"] -- "Inherited by Spot" --> ["TestBybitAuthenticatedExchange"]
    ["AbstractAuthenticatedExchangeTester"] -- "Inherited by Spot" --> ["TestHollaexAuthenticatedExchange"]
    ["AbstractAuthenticatedExchangeTester"] -- "Inherited by Spot" --> ["TestMEXCAuthenticatedExchange"]
    ["AbstractAuthenticatedExchangeTester"] -- "Inherited by Spot" --> ["TestCoinbaseAuthenticatedExchange"]
    ["AbstractAuthenticatedExchangeTester"] -- "Inherited by Spot" --> ["TestBingxAuthenticatedExchange"]
    ["AbstractAuthenticatedExchangeTester"] -- "Inherited by Spot" --> ["TestAscendexAuthenticatedExchange"]
    ["AbstractAuthenticatedFutureExchangeTester"] -- "Inherited by Futures" --> ["TestKucoinFuturesAuthenticatedExchange"]
    
    ["get_authenticated_exchange_manager"] -- "Injects API Keys" --> ["TestBinanceAuthenticatedExchange"]
    ["get_authenticated_exchange_manager"] -- "Injects API Keys" --> ["TestKucoinFuturesAuthenticatedExchange"]
    ["get_authenticated_exchange_manager"] -- "Injects API Keys" --> ["TestHollaexAuthenticatedExchange"]
    ["ENV / .env Variables"] -- "Provides" --> ["get_authenticated_exchange_manager"]
```
Sources: [additional_tests/exchanges_tests/abstract_authenticated_exchange_tester.py:66-71](), [additional_tests/exchanges_tests/abstract_authenticated_future_exchange_tester.py:26-30](), [additional_tests/exchanges_tests/test_kucoin_futures.py:25-31](), [additional_tests/exchanges_tests/test_mexc.py:24-28](), [additional_tests/exchanges_tests/test_coinbase.py:26-30](), [additional_tests/exchanges_tests/test_bingx.py:25-29](), [additional_tests/exchanges_tests/test_ascendex.py:25-29]()

### Core Components

| Component | Role |
| :--- | :--- |
| `AbstractAuthenticatedExchangeTester` | Defines base tests for portfolio fetching, order creation/cancellation, and API key permission validation. [additional_tests/exchanges_tests/abstract_authenticated_exchange_tester.py:66-140]() |
| `AbstractAuthenticatedFutureExchangeTester` | Extends the base tester with futures-specific logic: leverage management, margin types (Isolated/Cross), and position tracking. [additional_tests/exchanges_tests/abstract_authenticated_future_exchange_tester.py:26-36]() |
| `get_authenticated_exchange_manager` | An async context manager that initializes a real `ExchangeManager` with credentials from environment variables and mocks necessary internal channels for testing. [additional_tests/exchanges_tests/__init__.py:82-116]() |
| `ExchangeChannelMock` | Mocks internal OctoBot channels (`ORDERS_CHANNEL`/`BALANCE_CHANNEL`) during integration tests to prevent side effects while allowing order state transitions. [additional_tests/exchanges_tests/__init__.py:45-68]() |

Sources: [additional_tests/exchanges_tests/abstract_authenticated_exchange_tester.py:66-140](), [additional_tests/exchanges_tests/abstract_authenticated_future_exchange_tester.py:26-36](), [additional_tests/exchanges_tests/__init__.py:45-116](), [additional_tests/exchanges_tests/__init__.py:142-143]()

## Implementation Details

### The Test Lifecycle
Tests are executed using `pytest` with the `pytest-asyncio` plugin. The `get_authenticated_exchange_manager` context manager handles the setup and teardown of the exchange connection, including proxy configuration if `[EXCHANGE]_IS_PROXIED` is set in environment variables.

**Authentication and Setup Flow**
```mermaid
sequenceDiagram
    participant T as "Exchange Tester"
    participant M as "get_authenticated_exchange_manager"
    participant B as "ExchangeBuilder"
    participant E as "ExchangeManager"
    
    T->>M: Enter Context (async with)
    M->>M: _load_exchange_creds_env_variables_if_necessary()
    M->>B: create_exchange_builder(config, exchange_name)
    M->>B: .is_real().is_rest_only()
    B->>E: build()
    M-->>T: yield exchange_manager
    T->>E: Execute Live API (e.g. test_create_and_cancel_limit_orders)
    T->>M: Exit Context
    M->>E: stop()
```
Sources: [additional_tests/exchanges_tests/__init__.py:82-133](), [additional_tests/exchanges_tests/abstract_authenticated_exchange_tester.py:16-28]()

### Key Configuration Parameters
Exchange-specific test files define class-level constants to handle variations in API behavior:

- `ORDER_SIZE`: Percentage of the test account's portfolio to use for test orders. [additional_tests/exchanges_tests/abstract_authenticated_exchange_tester.py:90]()
- `EXPECT_MISSING_FEE_IN_CANCELLED_ORDERS`: Set to `True` if the exchange does not return fee data for cancelled orders. [additional_tests/exchanges_tests/abstract_authenticated_exchange_tester.py:97]()
- `SPECIAL_ORDER_TYPES_BY_EXCHANGE_ID`: A mapping used to verify that complex order types (Stop Loss, Take Profit) are parsed correctly from raw exchange data. [additional_tests/exchanges_tests/abstract_authenticated_exchange_tester.py:78-87]()
- `CONVERTS_ORDER_SIZE_BEFORE_PUSHING_TO_EXCHANGES`: Boolean indicating if the bot needs to adjust sizes for precision before sending. [additional_tests/exchanges_tests/abstract_authenticated_exchange_tester.py:92]()
- `IS_AUTHENTICATED_REQUEST_CHECK_AVAILABLE`: Set to `True` when `is_authenticated_request` is implemented and should be verified. [additional_tests/exchanges_tests/abstract_authenticated_exchange_tester.py:125]()
- `USE_ORDER_OPERATION_TO_CHECK_API_KEY_RIGHTS`: Set to `True` when API key rights can't be checked via a dedicated permissions endpoint and must be tested by attempting an order. [additional_tests/exchanges_tests/abstract_authenticated_exchange_tester.py:127-128]()

Sources: [additional_tests/exchanges_tests/abstract_authenticated_exchange_tester.py:78-130]()

## Running Tests

To run these tests, real API credentials must be provided via environment variables or a `.env` file in the test directory.

### Environment Variables
The system looks for variables following the pattern:
- `[EXCHANGE_NAME]_API_KEY`
- `[EXCHANGE_NAME]_API_SECRET`
- `[EXCHANGE_NAME]_API_PASSWORD` (if required, e.g., KuCoin)
- `[EXCHANGE_NAME]_IS_PROXIED`: If "true", uses `PROXY_URL` for requests. [additional_tests/exchanges_tests/__init__.py:71-72]()

### Example: KuCoin Futures Test Configuration
The `TestKucoinFuturesAuthenticatedExchange` class demonstrates futures-specific overrides:
- `SYMBOL`: `DOT/USDT:USDT` (Linear Perpetual). [additional_tests/exchanges_tests/test_kucoin_futures.py:34]()
- `INVERSE_SYMBOL`: `DOT/USD:DOT` (Inverse Perpetual). [additional_tests/exchanges_tests/test_kucoin_futures.py:35]()
- `SUPPORTS_GET_LEVERAGE`: `False` (Overridden if the API doesn't support fetching current leverage). [additional_tests/exchanges_tests/test_kucoin_futures.py:37]()

Sources: [additional_tests/exchanges_tests/test_kucoin_futures.py:30-44]()

## Supported Exchange Implementations

The codebase includes dedicated test suites for the following integrations:

| Exchange | File | Key Characteristics |
| :--- | :--- | :--- |
| **AscendEx** | `test_ascendex.py` | Basic spot order and portfolio validation. [additional_tests/exchanges_tests/test_ascendex.py:28-36]() |
| **Binance** | `test_binance.py` | Handles duplicate trade ratios (10%) and legacy invalid orders. [additional_tests/exchanges_tests/test_binance.py:34-41]() |
| **Binance Futures** | `test_binance_futures.py` | Validates linear and inverse perpetuals; handles separate account types for linear/inverse. [additional_tests/exchanges_tests/test_binance_futures.py:118-123]() |
| **BingX** | `test_bingx.py` | Validates `TAKE_STOP_MARKET` and `TAKE_STOP_LIMIT` order types. [additional_tests/exchanges_tests/test_bingx.py:53-68]() |
| **Coinbase** | `test_coinbase.py` | Uses 8s sleep before checking portfolio to allow for API sync. [additional_tests/exchanges_tests/test_coinbase.py:41-42]() |
| **HollaEx** | `test_hollaex.py` | Notes specific issues with stop parameter formatting (string vs float) on specific exchanges. [additional_tests/exchanges_tests/test_hollaex.py:98]() |
| **KuCoin** | `test_kucoin.py` | Requires order size conversion; uses `USDC` settlement for spot tests. [additional_tests/exchanges_tests/test_kucoin.py:31-40]() |
| **KuCoin Futures** | `test_kucoin_futures.py` | Tests contract sizes different from 1 unit; validates linear and inverse positions. [additional_tests/exchanges_tests/test_kucoin_futures.py:32-112]() |
| **MEXC** | `test_mexc.py` | Validates `USED_TO_HAVE_UNTRADABLE_SYMBOL` logic. [additional_tests/exchanges_tests/test_mexc.py:40]() |

Sources: [additional_tests/exchanges_tests/test_ascendex.py](), [additional_tests/exchanges_tests/test_binance.py](), [additional_tests/exchanges_tests/test_binance_futures.py](), [additional_tests/exchanges_tests/test_bingx.py](), [additional_tests/exchanges_tests/test_coinbase.py](), [additional_tests/exchanges_tests/test_hollaex.py](), [additional_tests/exchanges_tests/test_kucoin.py](), [additional_tests/exchanges_tests/test_kucoin_futures.py](), [additional_tests/exchanges_tests/test_mexc.py]()

---

# Page: Web Interface & Strategy Test Suites

# Web Interface & Strategy Test Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [octobot/strategy_optimizer/strategy_test_suite.py](octobot/strategy_optimizer/strategy_test_suite.py)
- [packages/node/octobot_node/scheduler/workflows/user_action_workflow.py](packages/node/octobot_node/scheduler/workflows/user_action_workflow.py)
- [packages/node/tests/functional_tests/test_accounts_CRUD_operations.py](packages/node/tests/functional_tests/test_accounts_CRUD_operations.py)
- [packages/node/tests/scheduler/workflows/test_user_action_workflow.py](packages/node/tests/scheduler/workflows/test_user_action_workflow.py)
- [packages/tentacles/Services/Interfaces/web_interface/tests/__init__.py](packages/tentacles/Services/Interfaces/web_interface/tests/__init__.py)
- [packages/tentacles/Services/Interfaces/web_interface/tests/distribution_tester.py](packages/tentacles/Services/Interfaces/web_interface/tests/distribution_tester.py)
- [packages/tentacles/Services/Interfaces/web_interface/tests/plugin_tester.py](packages/tentacles/Services/Interfaces/web_interface/tests/plugin_tester.py)
- [tests/Dockerfile](tests/Dockerfile)
- [tests/docker-entrypoint.sh](tests/docker-entrypoint.sh)
- [tests/unit_tests/__init__.py](tests/unit_tests/__init__.py)
- [tests/unit_tests/strategy_optimizer/test_strategy_optimizer.py](tests/unit_tests/strategy_optimizer/test_strategy_optimizer.py)
- [tests/unit_tests/strategy_optimizer/test_strategy_test_suite.py](tests/unit_tests/strategy_optimizer/test_strategy_test_suite.py)

</details>



This section covers the specialized testing frameworks within OctoBot designed to validate the Flask-based web interface and the market scenario simulations used by the Strategy Optimizer, as well as the functional testing of trading modes and strategies.

## Web Interface Testing Framework

OctoBot utilizes a specialized testing harness for its web interface. This framework allows for automated browsing of all routes, validation of authentication redirects, and plugin-specific route verification.

### Core Testing Utilities

The framework relies on a context manager to lifecycle the web server during tests and abstract classes to define test suites for different OctoBot distributions.

| Class / Function | Role |
| :--- | :--- |
| `get_web_interface` | An `asynccontextmanager` that initializes a mock OctoBot instance, starts the Flask server on a random port in a separate thread, and ensures cleanup. [packages/tentacles/Services/Interfaces/web_interface/tests/__init__.py:98-127]() |
| `AbstractDistributionTester` | Base class for testing entire OctoBot distributions (e.g., Default, Enterprise). It iterates through all registered Flask rules. [packages/tentacles/Services/Interfaces/web_interface/tests/distribution_tester.py:26-32]() |
| `AbstractPluginTester` | Base class for testing specific web interface plugins. It filters routes belonging only to the target plugin. [packages/tentacles/Services/Interfaces/web_interface/tests/plugin_tester.py:23-28]() |
| `check_page_no_login_redirect` | Validates that a page loads with a 200 status and does not redirect to the login page. [packages/tentacles/Services/Interfaces/web_interface/tests/__init__.py:128-141]() |
| `check_page_login_redirect` | Validates that an unauthenticated request to a protected route redirects to the login page. [packages/tentacles/Services/Interfaces/web_interface/tests/__init__.py:143-151]() |

**Sources:** [packages/tentacles/Services/Interfaces/web_interface/tests/__init__.py:98-151](), [packages/tentacles/Services/Interfaces/web_interface/tests/distribution_tester.py:26-32](), [packages/tentacles/Services/Interfaces/web_interface/tests/plugin_tester.py:23-28]()

### Web Interface Startup Sequence in Tests

The following diagram illustrates how the test environment initializes the web interface for validation, bridging the natural language test steps to the internal class and function entities.

**Web Interface Test Initialization Flow**
```mermaid
sequenceDiagram
    participant T as "Pytest / Task"
    participant CM as "get_web_interface (Context Manager)"
    participant B as "OctoBot (Mocked Instance)"
    participant WI as "WebInterface Instance"
    participant S as "Flask Server (threading.Thread)"

    T->>CM: "enter context"
    CM->>B: "_init_bot(distribution)"
    B-->>CM: "return bot instance"
    CM->>WI: "WebInterface(config)"
    CM->>WI: "set_requires_password(bool)"
    CM->>S: "threading.Thread(target=_start_web_interface)"
    S->>WI: "interface.start()"
    loop "Until started or timeout"
        CM->>WI: "check started property"
    end
    CM-->>T: "yield web_interface_instance"
    T->>T: "run route assertions"
    T->>CM: "exit context"
    CM->>WI: "stop()"
```
**Sources:** [packages/tentacles/Services/Interfaces/web_interface/tests/__init__.py:60-127]()

---

## Strategy Test Suites

The `StrategyTestSuite` is a specialized backtesting implementation used by the `StrategyOptimizer`. Instead of testing a single historical file, it runs a strategy through a battery of predefined market scenarios to calculate a robustness score.

### Market Scenarios
The suite executes several tests defined in `StrategyTestSuite` to evaluate strategy robustness using static data files:
1.  **Slow Downtrend**: Gradual price decline. [octobot/strategy_optimizer/strategy_test_suite.py:72-73]()
2.  **Sharp Downtrend**: Rapid price crashes. [octobot/strategy_optimizer/strategy_test_suite.py:75-76]()
3.  **Flat Markets**: Sideways movement with low volatility. [octobot/strategy_optimizer/strategy_test_suite.py:78-79]()
4.  **Slow/Sharp Uptrend**: Price increases. [octobot/strategy_optimizer/strategy_test_suite.py:81-85]()
5.  **Up then Down**: Market reversal scenario. [octobot/strategy_optimizer/strategy_test_suite.py:87-88]()

### Implementation Details
-   **Test Execution:** The `run_test_suite` method iterates through the scenario list, tracking progress in `self.current_progress` and catching exceptions for reporting. [octobot/strategy_optimizer/strategy_test_suite.py:51-67]()
-   **Result Aggregation:** Results are collected via `_handle_results`, which stores profitability (compared to market average) and trade counts for each scenario. [octobot/strategy_optimizer/strategy_test_suite.py:90-110]()
-   **Backtesting Integration:** Uses `octobot_backtesting_api.create_independent_backtesting` and `initialize_and_run_independent_backtesting` to execute the simulations without persistence (`enable_storage=False`). [octobot/strategy_optimizer/strategy_test_suite.py:112-132]()
-   **Result Object:** The `get_test_suite_result` method returns a `TestSuiteResult` containing the aggregated performance metrics, risk settings, and timeframes used. [octobot/strategy_optimizer/strategy_test_suite.py:42-49]()

### Strategy Optimizer Integration
The `StrategyOptimizer` uses the `StrategyTestSuite` to find optimal configurations by running it across multiple iterations (e.g., genetic algorithm populations). It tracks the total number of runs and logs progress for each configuration tested. [tests/unit_tests/strategy_optimizer/test_strategy_optimizer.py:38-55]()

**Strategy Optimization Data Flow**
```mermaid
graph TD
    subgraph "Optimizer_Core"
        SO["StrategyOptimizer.find_optimal_configuration"]
    end

    subgraph "Test_Suite_Execution"
        STS["StrategyTestSuite.run_test_suite"]
        HR["_handle_results"]
        RBC["_run_backtesting_with_current_config"]
    end

    subgraph "Backtesting_API"
        CIB["create_independent_backtesting"]
        IRB["initialize_and_run_independent_backtesting"]
    end

    SO -->|instantiates| STS
    STS -->|calls scenarios| RBC
    RBC --> CIB
    RBC --> IRB
    IRB -->|results| HR
    HR -->|collects| TSR["TestSuiteResult"]
    TSR -->|return to| SO
```
**Sources:** [octobot/strategy_optimizer/strategy_test_suite.py:51-132](), [tests/unit_tests/strategy_optimizer/test_strategy_optimizer.py:38-55]()

---

## Node & Distributed Functional Testing

For the OctoBot Node (distributed mode), functional tests validate complex asynchronous workflows like account CRUD operations and user action execution using a DBOS-based scheduler.

### User Action Workflows
The `UserActionWorkflow` handles the execution of commands (e.g., starting/stopping automations) with built-in retry logic for transient failures.

-   **Retry Policy:** The `_should_retry` method classifies errors to determine if DBOS should attempt a retry. It excludes terminal errors like `AuthenticationError` or `ValidationError`. [packages/node/octobot_node/scheduler/workflows/user_action_workflow.py:51-60]()
-   **Execution Step:** The `_execute_user_action` step uses a factory to resolve the appropriate executor for a given `UserAction` and runs it. [packages/node/octobot_node/scheduler/workflows/user_action_workflow.py:62-91]()
-   **Functional Validation:** Tests verify that workflows complete within a timeout (`_WORKFLOW_RESULT_TIMEOUT_SECONDS`) and that the resulting account state matches expected holdings after mock exchange interactions. [packages/node/tests/functional_tests/test_accounts_CRUD_operations.py:129-182]()

**Sources:** [packages/node/octobot_node/scheduler/workflows/user_action_workflow.py:51-91](), [packages/node/tests/functional_tests/test_accounts_CRUD_operations.py:129-182]()

## Docker Test Environment
OctoBot provides a dedicated `Dockerfile` and `docker-entrypoint.sh` for running the entire test suite in an isolated container. This environment automatically installs all required tentacles and runs `pytest`, ignoring exchange-specific integration tests that require live credentials. [tests/Dockerfile:1-13](), [tests/docker-entrypoint.sh:1-17]()

**Sources:** [tests/Dockerfile:1-13](), [tests/docker-entrypoint.sh:1-17]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [BUILD](BUILD)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [additional_tests/supabase_backend_tests/.env.template](additional_tests/supabase_backend_tests/.env.template)
- [additional_tests/supabase_backend_tests/__init__.py](additional_tests/supabase_backend_tests/__init__.py)
- [additional_tests/supabase_backend_tests/test_bot_elements.py](additional_tests/supabase_backend_tests/test_bot_elements.py)
- [additional_tests/supabase_backend_tests/test_user_elements.py](additional_tests/supabase_backend_tests/test_user_elements.py)
- [full_requirements.txt](full_requirements.txt)
- [octobot/__init__.py](octobot/__init__.py)
- [octobot/cli.py](octobot/cli.py)
- [octobot/commands.py](octobot/commands.py)
- [octobot/community/__init__.py](octobot/community/__init__.py)
- [octobot/community/authentication.py](octobot/community/authentication.py)
- [octobot/community/errors.py](octobot/community/errors.py)
- [octobot/community/feeds/__init__.py](octobot/community/feeds/__init__.py)
- [octobot/community/feeds/abstract_feed.py](octobot/community/feeds/abstract_feed.py)
- [octobot/community/feeds/community_mqtt_feed.py](octobot/community/feeds/community_mqtt_feed.py)
- [octobot/community/feeds/community_supabase_feed.py](octobot/community/feeds/community_supabase_feed.py)
- [octobot/community/feeds/community_ws_feed.py](octobot/community/feeds/community_ws_feed.py)
- [octobot/community/feeds/feed_factory.py](octobot/community/feeds/feed_factory.py)
- [octobot/community/graphql_requests.py](octobot/community/graphql_requests.py)
- [octobot/community/identifiers_provider.py](octobot/community/identifiers_provider.py)
- [octobot/community/models/__init__.py](octobot/community/models/__init__.py)
- [octobot/community/models/bot_log.py](octobot/community/models/bot_log.py)
- [octobot/community/models/community_public_data.py](octobot/community/models/community_public_data.py)
- [octobot/community/models/community_user_account.py](octobot/community/models/community_user_account.py)
- [octobot/community/models/executed_product_details.py](octobot/community/models/executed_product_details.py)
- [octobot/community/models/formatters.py](octobot/community/models/formatters.py)
- [octobot/community/models/startup_info.py](octobot/community/models/startup_info.py)
- [octobot/community/models/strategy_data.py](octobot/community/models/strategy_data.py)
- [octobot/community/supabase_backend/__init__.py](octobot/community/supabase_backend/__init__.py)
- [octobot/community/supabase_backend/community_supabase_client.py](octobot/community/supabase_backend/community_supabase_client.py)
- [octobot/community/supabase_backend/configuration_storage.py](octobot/community/supabase_backend/configuration_storage.py)
- [octobot/community/supabase_backend/enums.py](octobot/community/supabase_backend/enums.py)
- [octobot/community/supabase_backend/supabase_client.py](octobot/community/supabase_backend/supabase_client.py)
- [octobot/community/wallet_backend/errors.py](octobot/community/wallet_backend/errors.py)
- [octobot/community/wallet_backend/wallet_storage.py](octobot/community/wallet_backend/wallet_storage.py)
- [octobot/configuration_manager.py](octobot/configuration_manager.py)
- [octobot/constants.py](octobot/constants.py)
- [octobot/enums.py](octobot/enums.py)
- [octobot/initializer.py](octobot/initializer.py)
- [octobot/octobot.py](octobot/octobot.py)
- [octobot/octobot_api.py](octobot/octobot_api.py)
- [octobot/octobot_channel_consumer.py](octobot/octobot_channel_consumer.py)
- [octobot/producers/evaluator_producer.py](octobot/producers/evaluator_producer.py)
- [octobot/producers/exchange_producer.py](octobot/producers/exchange_producer.py)
- [octobot/producers/interface_producer.py](octobot/producers/interface_producer.py)
- [octobot/producers/service_feed_producer.py](octobot/producers/service_feed_producer.py)
- [octobot/task_manager.py](octobot/task_manager.py)
- [packages/README.md](packages/README.md)
- [packages/flow/octobot_flow/logic/dsl/dsl_executor.py](packages/flow/octobot_flow/logic/dsl/dsl_executor.py)
- [packages/node/octobot_node/scheduler/__init__.py](packages/node/octobot_node/scheduler/__init__.py)
- [packages/node/octobot_node/scheduler/scheduler.py](packages/node/octobot_node/scheduler/scheduler.py)
- [packages/node/octobot_node/scheduler/schedules.py](packages/node/octobot_node/scheduler/schedules.py)
- [packages/node/octobot_node/scheduler/workflows/dbos_cleanup_workflow.py](packages/node/octobot_node/scheduler/workflows/dbos_cleanup_workflow.py)
- [packages/node/octobot_node/scheduler/workflows_retention.py](packages/node/octobot_node/scheduler/workflows_retention.py)
- [packages/node/tests/scheduler/test_scheduler.py](packages/node/tests/scheduler/test_scheduler.py)
- [packages/node/tests/scheduler/test_schedules.py](packages/node/tests/scheduler/test_schedules.py)
- [packages/node/tests/scheduler/test_shutdown.py](packages/node/tests/scheduler/test_shutdown.py)
- [packages/node/tests/scheduler/test_workflows_retention.py](packages/node/tests/scheduler/test_workflows_retention.py)
- [packages/node/tests/scheduler/workflows/test_dbos_cleanup_workflow.py](packages/node/tests/scheduler/workflows/test_dbos_cleanup_workflow.py)
- [packages/services/octobot_services/enums.py](packages/services/octobot_services/enums.py)
- [packages/sync/tests/test_integration_cap_sync.py](packages/sync/tests/test_integration_cap_sync.py)
- [packages/sync/tests/test_integration_product_signals_server.py](packages/sync/tests/test_integration_product_signals_server.py)
- [packages/tentacles/Automation/conditions/scripted_condition/scripted_condition.py](packages/tentacles/Automation/conditions/scripted_condition/scripted_condition.py)
- [packages/tentacles/Meta/DSL_operators/exchange_operators/__init__.py](packages/tentacles/Meta/DSL_operators/exchange_operators/__init__.py)
- [packages/tentacles/Meta/DSL_operators/exchange_operators/exchange_personal_data_operators/__init__.py](packages/tentacles/Meta/DSL_operators/exchange_operators/exchange_personal_data_operators/__init__.py)
- [packages/tentacles/Meta/DSL_operators/exchange_operators/exchange_public_data_operators/__init__.py](packages/tentacles/Meta/DSL_operators/exchange_operators/exchange_public_data_operators/__init__.py)
- [packages/tentacles/Meta/DSL_operators/exchange_operators/exchange_public_data_operators/price_operators.py](packages/tentacles/Meta/DSL_operators/exchange_operators/exchange_public_data_operators/price_operators.py)
- [packages/tentacles/Trading/Mode/dsl_trading_mode/dsl_trading.py](packages/tentacles/Trading/Mode/dsl_trading_mode/dsl_trading.py)
- [packages/tentacles/Trading/Mode/dsl_trading_mode/tests/test_dsl_trading_mode.py](packages/tentacles/Trading/Mode/dsl_trading_mode/tests/test_dsl_trading_mode.py)
- [packages/tentacles/Trading/Mode/simple_market_making_trading_mode/advanced_reference_price.py](packages/tentacles/Trading/Mode/simple_market_making_trading_mode/advanced_reference_price.py)
- [packages/tentacles/Trading/Mode/simple_market_making_trading_mode/tests/test_advanced_reference_price.py](packages/tentacles/Trading/Mode/simple_market_making_trading_mode/tests/test_advanced_reference_price.py)
- [packages/tentacles/Trading/Mode/trading_view_signals_trading_mode/tradingview_signal_to_dsl_translator.py](packages/tentacles/Trading/Mode/trading_view_signals_trading_mode/tradingview_signal_to_dsl_translator.py)
- [packages/tentacles_manager/tests/configuration/test_tentacle_configuration.py](packages/tentacles_manager/tests/configuration/test_tentacle_configuration.py)
- [packages/tentacles_manager/tests/conftest.py](packages/tentacles_manager/tests/conftest.py)
- [packages/trading/octobot_trading/enums.py](packages/trading/octobot_trading/enums.py)
- [packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_connector.py](packages/trading/octobot_trading/exchanges/connectors/ccxt/ccxt_connector.py)
- [packages/trading/octobot_trading/exchanges/types/rest_exchange.py](packages/trading/octobot_trading/exchanges/types/rest_exchange.py)
- [packages/trading/octobot_trading/modes/modes_util.py](packages/trading/octobot_trading/modes/modes_util.py)
- [packages/trading/octobot_trading/modes/script_keywords/basic_keywords/price.py](packages/trading/octobot_trading/modes/script_keywords/basic_keywords/price.py)
- [packages/trading/octobot_trading/personal_data/orders/types/limit/limit_order.py](packages/trading/octobot_trading/personal_data/orders/types/limit/limit_order.py)
- [packages/trading/requirements.txt](packages/trading/requirements.txt)
- [packages/trading/tests/exchanges/connectors/ccxt/test_ccxt_connector.py](packages/trading/tests/exchanges/connectors/ccxt/test_ccxt_connector.py)
- [packages/trading/tests/exchanges/implementations/test_default_rest_exchange.py](packages/trading/tests/exchanges/implementations/test_default_rest_exchange.py)
- [packages/trading/tests_additional/real_exchanges/real_exchange_tester.py](packages/trading/tests_additional/real_exchanges/real_exchange_tester.py)
- [pants-plugins/python_plugins/__init__.py](pants-plugins/python_plugins/__init__.py)
- [pants.toml](pants.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [start.py](start.py)
- [tests/unit_tests/community/test_authentication.py](tests/unit_tests/community/test_authentication.py)
- [tests/unit_tests/community/test_community_mqtt_feed.py](tests/unit_tests/community/test_community_mqtt_feed.py)
- [tests/unit_tests/community/test_community_supabase_client.py](tests/unit_tests/community/test_community_supabase_client.py)
- [tests/unit_tests/community/test_community_supabase_feed.py](tests/unit_tests/community/test_community_supabase_feed.py)
- [tests/unit_tests/community/test_community_tentacles_package.py](tests/unit_tests/community/test_community_tentacles_package.py)
- [tests/unit_tests/community/test_community_ws_feed.py](tests/unit_tests/community/test_community_ws_feed.py)
- [tests/unit_tests/community/test_tentacles_packages.py](tests/unit_tests/community/test_tentacles_packages.py)
- [tests/unit_tests/test_cli.py](tests/unit_tests/test_cli.py)
- [tests/unit_tests/test_configuration_manager.py](tests/unit_tests/test_configuration_manager.py)
- [tests/unit_tests/test_octobot_version.py](tests/unit_tests/test_octobot_version.py)
- [tests/unit_tests/updater/test_updater.py](tests/unit_tests/updater/test_updater.py)

</details>



This page provides a comprehensive reference for OctoBot-specific terminology, architectural concepts, and domain jargon. It is designed to help onboarding engineers navigate the codebase by linking high-level concepts to their technical implementations.

## Core System Concepts

### The OctoBot Instance
The `OctoBot` class is the central coordinator of the application. It manages the lifecycle of all subsystems, including producers, consumers, and the task manager [octobot/octobot.py:54-116](). Each instance is assigned a unique `bot_id` (UUID) upon instantiation [octobot/octobot.py:93]().

### Producers & Consumers
OctoBot follows a producer-consumer pattern mediated by a centralized channel system.
*   **Producers**: Specialized classes that fetch or generate data (Market data, Evaluator signals, UI interactions) and push them into the `OctoBotChannel` [octobot/octobot.py:133-141](). Key types include `ExchangeProducer`, `EvaluatorProducer`, `InterfaceProducer`, and `ServiceFeedProducer` [octobot/octobot.py:137-141]().
*   **Consumers**: Components that subscribe to specific channels to react to data, such as the `OctoBotChannelGlobalConsumer` [octobot/octobot.py:90]().

### Tentacles
Tentacles are OctoBot's plugin system. They contain the logic for strategies, evaluators, exchanges, and interfaces. They are managed by the `TentaclesManager` [octobot/cli.py:38-40]() and are installed into the `tentacles/` directory [octobot/constants.py:45-52](). Tentacles can be officially signed or unsigned (for development) [octobot/cli.py:157]().

### Configuration Manager
The `ConfigurationManager` handles the merging and validation of `config.json`, user profiles, and runtime overrides [octobot/octobot.py:72-73](). It maintains a registry of configuration elements identified by keys like `constants.CONFIG_KEY` [octobot/octobot.py:73](). It also handles the initialization of default configurations during the first startup [octobot/cli.py:151-155]().

---

## Architecture Visualized

### From Natural Language to Code Entities (Core)
The following diagram maps common architectural terms to their respective classes and files in the repository.

**System Mapping: Core Runtime**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["The Bot Instance"]
        B["Plugin / Plugin System"]
        C["Async Task Loop"]
        D["Event Bus"]
        E["Data Generator"]
    end

    subgraph "Code Entity Space"
        A1["OctoBot Class <br/> (octobot/octobot.py)"]
        B1["Tentacles <br/> (octobot_tentacles_manager/api.py)"]
        C1["TaskManager <br/> (octobot/task_manager.py)"]
        D1["OctoBotChannelGlobalConsumer <br/> (octobot/octobot_channel_consumer.py)"]
        E1["AbstractProducer <br/> (octobot/producers/)"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1
```
**Sources:** [octobot/octobot.py:54-116](), [octobot/octobot.py:133-149](), [octobot/cli.py:38-46]().

---

## Community & Cloud Terms

### Community Authentication
The system that handles user login, session management, and synchronization with `octobot.cloud`. It utilizes a Supabase backend [octobot/community/authentication.py:118-119](). It includes logic for token refresh and session persistence via `ASyncConfigurationStorage` [octobot/community/authentication.py:118](). It also handles multi-instance synchronization using `octobot_sync` [octobot/community/authentication.py:50-51]() and EVM wallet management [octobot/constants.py:129-130]().

### Community Feed
A real-time communication layer between the local OctoBot and the cloud infrastructure. It supports multiple protocols, primarily MQTT [octobot/constants.py:65-66]() and WebSocket [octobot/community/feeds/community_ws_feed.py:1-20]().

### Bot Deployment
In the context of OctoBot Cloud, a "Deployment" represents a specific running instance of a bot profile on managed infrastructure. Its state is tracked via `BotDeploymentStatus` (e.g., `RUNNING`, `STOPPED`, `PENDING`) [octobot/community/supabase_backend/enums.py:75-83]().

**System Mapping: Community Integration**
```mermaid
graph TD
    subgraph "Cloud Concepts"
        User["Cloud User"]
        Sync["Data Sync"]
        PubSub["Cloud Messaging"]
        DB["Cloud Database"]
    end

    subgraph "Code Entity Space"
        Auth["CommunityAuthentication <br/> (octobot/community/authentication.py)"]
        CBot["CommunityBot <br/> (octobot/community/community_bot.py)"]
        Feed["AbstractFeed <br/> (octobot/community/feeds/abstract_feed.py)"]
        Supa["CommunitySupabaseClient <br/> (octobot/community/supabase_backend/community_supabase_client.py)"]
    end

    User --- Auth
    Sync --- CBot
    PubSub --- Feed
    DB --- Supa
```
**Sources:** [octobot/community/authentication.py:98-137](), [octobot/community/supabase_backend/enums.py:75-83](), [octobot/constants.py:65-80](), [octobot/community/authentication.py:118-119]().

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **OHLCV** | Open, High, Low, Close, Volume. The standard format for market candle data. | `octobot/constants.py` |
| **CCXT** | CryptoCurrency eXchange Trading library. The underlying library used for exchange connectivity. | [README.md:80]() |
| **TA** | Technical Analysis. Refers to evaluators using mathematical indicators like RSI or MACD. | [README.md:33]() |
| **Backtesting** | Simulating a strategy on historical data to evaluate performance. | [octobot/cli.py:71-78]() |
| **Paper Trading** | Live trading simulation using real-time market data but virtual funds. Enabled via `simulate` flag. | [octobot/cli.py:79-81]() |
| **DSL** | Domain Specific Language. Used for creating scripted conditions in automations and trading modes. | [CHANGELOG.md:29](), [CHANGELOG.md:60]() |
| **DBOS** | Database-backed Operating System. Used in the OctoBot Node for reliable task scheduling and workflows. | [packages/node/octobot_node/scheduler/scheduler.py:1-50]() |
| **Distribution** | Specific package flavors of OctoBot (e.g., `DEFAULT`, `MARKET_MAKING`, `PREDICTION_MARKET`). | [octobot/cli.py:158-160]() |
| **Iceberg** | A table format used for historical OHLCV data storage and retrieval in backtesting. | [octobot/constants.py:98-108]() |
| **Pants** | The build system used for packaging OctoBot and its internal packages. | [.github/workflows/main.yml:31-36]() |
| **Node Mode** | The default OctoBot 3.0 runtime mode acting as an orchestrator/backend for new interfaces. | [CHANGELOG.md:12-19]() |

---

## Domain Concepts

### Automations
The `Automation` class manages triggered actions (e.g., price alerts, profitability checks) based on tentacle configurations [octobot/octobot.py:166](). It allows users to define complex workflows that execute when specific market conditions are met.

### Wallet Backend
A service that manages EVM wallets and their synchronization across instances using the `octobot_sync` protocol [octobot/community/authentication.py:136-138](). It supports different storage backends like `config`, `file`, or `env` [octobot/constants.py:131-133]().

### Bot Metadata
OctoBot stores execution metadata (start time, version, configuration snapshots) during initialization to facilitate auditing and cloud reporting [octobot/octobot.py:167]().

**Sources:** [octobot/octobot.py:166-167](), [octobot/community/authentication.py:136-138](), [octobot/constants.py:131-133](), [CHANGELOG.md:9-25]().