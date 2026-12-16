<!-- source: DeepWiki mcp.deepwiki.com · repo hummingbot/hummingbot · page 8 V2 Backtesting · fetched 2026-11-12 -->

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

