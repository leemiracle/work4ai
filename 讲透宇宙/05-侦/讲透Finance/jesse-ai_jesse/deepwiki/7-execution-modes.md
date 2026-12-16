<!-- source: DeepWiki mcp.deepwiki.com · repo jesse-ai/jesse · page 7 Execution Modes · fetched 2026-11-12 -->

# Execution Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/controllers/monte_carlo_controller.py](jesse/controllers/monte_carlo_controller.py)
- [jesse/controllers/significance_test_controller.py](jesse/controllers/significance_test_controller.py)
- [jesse/mcp/resources/significance_test.md](jesse/mcp/resources/significance_test.md)
- [jesse/models/MonteCarloSession.py](jesse/models/MonteCarloSession.py)
- [jesse/models/SignificanceTestSession.py](jesse/models/SignificanceTestSession.py)
- [jesse/modes/backtest_mode.py](jesse/modes/backtest_mode.py)
- [jesse/modes/monte_carlo_mode/MonteCarloRunner.py](jesse/modes/monte_carlo_mode/MonteCarloRunner.py)
- [jesse/modes/monte_carlo_mode/__init__.py](jesse/modes/monte_carlo_mode/__init__.py)
- [jesse/modes/optimize_mode/Optimize.py](jesse/modes/optimize_mode/Optimize.py)
- [jesse/modes/optimize_mode/__init__.py](jesse/modes/optimize_mode/__init__.py)
- [jesse/modes/optimize_mode/fitness.py](jesse/modes/optimize_mode/fitness.py)
- [jesse/modes/significance_test_mode/SignificanceTestRunner.py](jesse/modes/significance_test_mode/SignificanceTestRunner.py)
- [jesse/modes/significance_test_mode/__init__.py](jesse/modes/significance_test_mode/__init__.py)
- [jesse/research/backtest.py](jesse/research/backtest.py)
- [jesse/research/monte_carlo/common.py](jesse/research/monte_carlo/common.py)
- [jesse/research/optimize/__init__.py](jesse/research/optimize/__init__.py)
- [jesse/services/charts.py](jesse/services/charts.py)
- [tests/test_isolated_backtest.py](tests/test_isolated_backtest.py)

</details>



## Purpose and Scope

Execution modes are the primary operational contexts in which Jesse runs trading strategies. Each mode serves a distinct purpose in the trading workflow: backtesting validates strategies against historical data, optimization searches for optimal hyperparameters, Monte Carlo analysis assesses strategy robustness, live trading executes strategies in real-time, and import mode fetches historical market data.

This document covers the architecture, data flow, and implementation details of each execution mode. For information about strategy development within these modes, see [Strategy Development](#4). For data management specifics, see [Data Management](#5). For metrics and analysis output, see [Metrics and Analysis](#8).

## Execution Mode Architecture

Jesse implements five distinct execution modes, each with dedicated entry points and processing pipelines. The modes share common infrastructure (store, router, config) but differ in their simulation logic, parallelization strategy, and output generation.

### Mode Overview

| Mode | Primary Purpose | Parallelization | Output Type |
|------|----------------|-----------------|-------------|
| Backtest | Historical strategy validation | Single process | Metrics, equity curve, trades |
| Optimization | Hyperparameter search | Ray distributed (multi-core) | Best trials, objective curve |
| Monte Carlo | Robustness validation | Ray distributed (multi-core) | Confidence intervals, scenarios |
| Live Trading | Real-time execution | Single process | Live positions, orders |
| Import Candles | Historical data acquisition | Single process | Database persistence |

### Mode Entry Points and Controllers

```mermaid
graph TB
    subgraph "API Layer"
        BacktestAPI["POST /backtest<br/>backtest_controller.py"]
        OptimizeAPI["POST /optimization<br/>optimization_controller.py"]
        MonteCarloAPI["POST /monte-carlo<br/>monte_carlo_controller.py"]
        LiveAPI["POST /live<br/>live_controller.py"]
        ImportAPI["POST /import-candles<br/>candles_controller.py"]
    end
    
    subgraph "Mode Entry Functions"
        BacktestRun["backtest_mode.run()<br/>modes/backtest_mode.py:32-49"]
        OptimizeRun["optimize_mode.run()<br/>modes/optimize_mode/__init__.py:14-28"]
        MonteCarloRun["monte_carlo_mode.run()<br/>modes/monte_carlo_mode/__init__.py"]
        LiveRun["live_mode.run()<br/>jesse_live plugin"]
        ImportRun["import_candles_mode.run()<br/>modes/import_candles_mode.py"]
    end
    
    subgraph "Core Execution"
        Simulator["simulator()<br/>backtest_mode.py:458-462"]
        Optimizer["Optimizer.run()<br/>Optimize.py:501-657"]
        MCRunner["MonteCarloRunner.run()<br/>MonteCarloRunner.py:106-158"]
        LiveExchange["Live Exchange Driver<br/>jesse_live"]
    end
    
    subgraph "Process Manager"
        ProcessMgr["process_manager.add_task()<br/>multiprocessing.py"]
    end
    
    BacktestAPI --> ProcessMgr
    OptimizeAPI --> ProcessMgr
    MonteCarloAPI --> ProcessMgr
    LiveAPI --> ProcessMgr
    ImportAPI --> ProcessMgr
    
    ProcessMgr --> BacktestRun
    ProcessMgr --> OptimizeRun
    ProcessMgr --> MonteCarloRun
    ProcessMgr --> LiveRun
    ProcessMgr --> ImportRun
    
    BacktestRun --> Simulator
    OptimizeRun --> Optimizer
    MonteCarloRun --> MCRunner
    LiveRun --> LiveExchange
```

**Sources:** [jesse/modes/backtest_mode.py:32-49](), [jesse/modes/optimize_mode/__init__.py:14-117](), [jesse/controllers/monte_carlo_controller.py:77-94](), [jesse/modes/monte_carlo_mode/MonteCarloRunner.py:106-158]()

## Backtest Mode

Backtest mode simulates strategy execution against historical data, providing metrics and visualizations to evaluate strategy performance. It operates in two sub-modes: **step mode** (minute-by-minute simulation) and **fast mode** (batch processing).

### Backtest Execution Flow

```mermaid
graph TB
    Start["run()<br/>backtest_mode.py:32"]
    
    Config["set_config(user_config)<br/>backtest_mode.py:102"]
    Router["router.initiate(routes, data_routes)<br/>backtest_mode.py:110"]
    StoreInit["store.candles.init_storage(5000)<br/>backtest_mode.py:118"]
    
    LoadCandles["load_candles()<br/>backtest_mode.py:137"]
    Warmup["_handle_warmup_candles()<br/>backtest_mode.py:141"]
    
    ModeCheck{"fast_mode?"}
    
    StepSim["_step_simulator()<br/>backtest_mode.py:465"]
    SkipSim["_skip_simulator()<br/>backtest_mode.py:874"]
    
    LoopStart["for i in range(length)"]
    ExecStrategy["r.strategy._execute()<br/>backtest_mode.py:547"]
    ExecOrders["_execute_market_orders()<br/>backtest_mode.py:558"]
    
    GenerateOutputs["_generate_outputs()<br/>backtest_mode.py:844"]
    
    Start --> Config
    Config --> Router
    Router --> StoreInit
    StoreInit --> LoadCandles
    LoadCandles --> Warmup
    Warmup --> ModeCheck
    
    ModeCheck -->|"fast_mode=False"| StepSim
    ModeCheck -->|"fast_mode=True"| SkipSim
    
    StepSim --> LoopStart
    LoopStart --> ExecStrategy
    ExecStrategy --> ExecOrders
    ExecOrders --> GenerateOutputs
```

**Sources:** [jesse/modes/backtest_mode.py:32-170](), [jesse/modes/backtest_mode.py:458-462]()

### Isolated Backtest Function

For research and optimization, Jesse provides `research.backtest()`, an isolated pure function that can be used in multiprocessing environments. It resets store and config state after execution, enabling multiple sequential backtests without interference.

**Sources:** [jesse/research/backtest.py:15-84](), [jesse/research/backtest.py:87-172]()

## Optimization Mode

Optimization mode searches for optimal strategy hyperparameters using distributed parallel backtesting with Ray and Optuna. It divides data into training and testing periods to prevent overfitting.

### Optimization Architecture

```mermaid
graph TB
    subgraph "Initialization"
        OptimizeRun["optimize_mode.run()<br/>__init__.py:14"]
        LoadCandles["_get_training_and_testing_candles()<br/>__init__.py:149"]
        CreateOptimizer["Optimizer()<br/>Optimize.py:86"]
    end
    
    subgraph "Ray Distributed Execution"
        RayInit["ray.init(num_cpus)<br/>Optimize.py:154"]
        RayEval["@ray.remote<br/>ray_evaluate_trial()<br/>Optimize.py:23"]
    end
    
    subgraph "Trial Evaluation"
        Fitness["get_fitness()<br/>fitness.py:23"]
        TrainingBT["isolated_backtest()<br/>training_candles"]
        TestingBT["isolated_backtest()<br/>testing_candles"]
    end
    
    OptimizeRun --> LoadCandles
    LoadCandles --> CreateOptimizer
    CreateOptimizer --> RayInit
    RayInit --> RayEval
    RayEval --> Fitness
    Fitness --> TrainingBT
    TrainingBT --> TestingBT
```

**Sources:** [jesse/modes/optimize_mode/__init__.py:14-117](), [jesse/modes/optimize_mode/Optimize.py:86-178](), [jesse/modes/optimize_mode/fitness.py:23-110]()

### Fitness Scoring

The fitness score is calculated based on a configurable objective function (default: Sharpe ratio). Normalization ranges are defined in `fitness.py` to provide a consistent score between 0 and 1.

| Objective | File Reference |
|-----------|----------------|
| Sharpe | [jesse/modes/optimize_mode/fitness.py:52]() |
| Calmar | [jesse/modes/optimize_mode/fitness.py:55]() |
| Sortino | [jesse/modes/optimize_mode/fitness.py:58]() |

**Sources:** [jesse/modes/optimize_mode/fitness.py:46-77]()

## Monte Carlo Mode

Monte Carlo mode validates strategy robustness by running simulations. It supports **trade-order shuffling** (shuffling PNLs of original trades) and **candle resampling** (running backtests on synthetic data).

### Monte Carlo Architecture

```mermaid
graph TB
    subgraph "Mode Entry"
        MCRun["monte_carlo_mode.run()<br/>controllers/monte_carlo_controller.py:78"]
        CreateRunner["MonteCarloRunner()<br/>MonteCarloRunner.py:33"]
    end
    
    subgraph "Simulations"
        MCTrades["monte_carlo_trades()<br/>monte_carlo_trades.py"]
        MCCandles["monte_carlo_candles()<br/>monte_carlo_candles.py"]
    end
    
    MCRun --> CreateRunner
    CreateRunner --> MCTrades
    CreateRunner --> MCCandles
```

**Sources:** [jesse/controllers/monte_carlo_controller.py:78-94](), [jesse/modes/monte_carlo_mode/MonteCarloRunner.py:115-124]()

## Significance Testing

Significance testing evaluates if a strategy's performance is statistically significant compared to random chance. It generates synthetic "random" trade sets and compares their performance to the observed strategy performance.

### Significance Test Runner

```mermaid
graph TB
    Runner["SignificanceTestRunner<br/>SignificanceTestRunner.py:18"]
    RuleTest["rule_significance_test()<br/>SignificanceTestRunner.py:149"]
    PlotTest["plot_significance_test()<br/>SignificanceTestRunner.py:170"]
    
    Runner --> RuleTest
    RuleTest --> PlotTest
```

**Sources:** [jesse/modes/significance_test_mode/SignificanceTestRunner.py:18-58](), [jesse/modes/significance_test_mode/SignificanceTestRunner.py:101-193]()

## Process Management

All execution modes are managed as background tasks. The `ProcessManager` handles lifecycle events, while a `Timeloop` job inside each mode checks for termination requests from the user.

```python
# Periodic termination check in backtest_mode.py:54-57
@status_checker.job(interval=timedelta(seconds=1))
def handle_time():
    if is_process_active(client_id) is False:
        raise exceptions.Termination
```

**Sources:** [jesse/modes/backtest_mode.py:54-57](), [jesse/modes/optimize_mode/Optimize.py:168-175](), [jesse/modes/monte_carlo_mode/MonteCarloRunner.py:92-100]()

---

