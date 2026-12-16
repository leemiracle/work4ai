<!-- source: DeepWiki mcp.deepwiki.com · repo Drakkar-Software/OctoBot · page 7 Tentacles System · fetched 2026-11-12 -->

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

