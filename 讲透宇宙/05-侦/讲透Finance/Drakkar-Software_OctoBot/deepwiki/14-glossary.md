<!-- source: DeepWiki mcp.deepwiki.com · repo Drakkar-Software/OctoBot · page 14 Glossary · fetched 2026-11-12 -->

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