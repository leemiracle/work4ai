<!-- source: DeepWiki mcp.deepwiki.com · repo Drakkar-Software/OctoBot · page 6 Backtesting & Strategy Optimization · fetched 2026-11-12 -->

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

