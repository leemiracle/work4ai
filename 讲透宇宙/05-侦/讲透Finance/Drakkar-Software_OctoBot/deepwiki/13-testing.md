<!-- source: DeepWiki mcp.deepwiki.com · repo Drakkar-Software/OctoBot · page 13 Testing · fetched 2026-11-12 -->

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

