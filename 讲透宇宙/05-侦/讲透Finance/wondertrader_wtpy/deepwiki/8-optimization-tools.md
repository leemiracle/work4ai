<!-- source: DeepWiki mcp.deepwiki.com · repo wondertrader/wtpy · page 8 Optimization Tools · fetched 2026-11-12 -->

# Optimization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wtpy/apps/WtCCLoader.py](wtpy/apps/WtCCLoader.py)
- [wtpy/apps/WtCtaGAOptimizer.py](wtpy/apps/WtCtaGAOptimizer.py)
- [wtpy/apps/WtCtaOptimizer.py](wtpy/apps/WtCtaOptimizer.py)
- [wtpy/apps/WtHftOptimizer.py](wtpy/apps/WtHftOptimizer.py)
- [wtpy/apps/WtHotPicker.py](wtpy/apps/WtHotPicker.py)
- [wtpy/apps/__init__.py](wtpy/apps/__init__.py)

</details>



The WonderTrader Python framework (wtpy) includes a suite of optimization tools designed to help traders find optimal trading parameters and manage trading contracts efficiently. These tools work in conjunction with the backtesting engine to improve strategy performance through systematic parameter tuning and contract selection.

## Overview

The optimization tools in wtpy consist of three parameter optimizers and a hot contract selection tool:

1. **Strategy Parameter Optimizers**:
   - `WtCtaOptimizer`: For CTA (Commodity Trading Advisor) strategies
   - `WtHftOptimizer`: For HFT (High-Frequency Trading) strategies 
   - `WtCtaGAOptimizer`: Genetic algorithm-based optimizer for CTA strategies

2. **Hot Contract Selection Tool**:
   - `WtHotPicker`: For identifying actively traded futures contracts

```mermaid
graph TB
    subgraph "Optimization Tools"
        WtCtaOptimizer["WtCtaOptimizer<br/>(CTA Strategy Optimizer)"]
        WtHftOptimizer["WtHftOptimizer<br/>(HFT Strategy Optimizer)"]
        WtCtaGAOptimizer["WtCtaGAOptimizer<br/>(Genetic Algorithm Optimizer)"]
        WtHotPicker["WtHotPicker<br/>(Hot Contract Selector)"]
    end
    
    subgraph "Backtesting System"
        WtBtEngine["WtBtEngine<br/>(Backtesting Engine)"]
        WtBtAnalyst["WtBtAnalyst<br/>(Backtest Analyzer)"]
    end
    
    subgraph "Data Sources"
        ExchangeData["Exchange Data<br/>(CFFEX/SHFE/DCE/CZCE/INE)"]
        LocalSnapshots["Local Snapshot Files"]
    end
    
    WtCtaOptimizer --> WtBtEngine
    WtHftOptimizer --> WtBtEngine
    WtCtaGAOptimizer --> WtBtEngine
    
    WtBtEngine --> WtBtAnalyst
    WtBtAnalyst --> WtCtaOptimizer
    WtBtAnalyst --> WtHftOptimizer
    WtBtAnalyst --> WtCtaGAOptimizer
    
    ExchangeData --> WtHotPicker
    LocalSnapshots --> WtHotPicker
```

Sources: [wtpy/apps/__init__.py:1-10]()

## Strategy Parameter Optimizers

### Common Functionality

All strategy optimizers share a similar interface and core functionality:

```mermaid
classDiagram
    class ParamInfo {
        +name: str
        +start_val: float
        +end_val: float
        +step_val: float
        +ndigits: int
        +val_list: list
        +gen_array()
    }
    
    class BaseOptimizer {
        +worker_num: int
        +mutable_params: dict
        +fixed_params: dict
        +env_params: dict
        +add_mutable_param()
        +add_listed_param()
        +add_fixed_param()
        +set_strategy()
        +config_backtest_env()
        +config_backtest_time()
        +go()
        +analyze()
    }
    
    BaseOptimizer --> ParamInfo: uses
    
    class WtCtaOptimizer {
        +set_cpp_strategy()
        +__gen_tasks__()
        +__ayalyze_result__()
    }
    
    class WtHftOptimizer {
        +set_cpp_strategy()
        +__gen_tasks__()
        +__ayalyze_result__()
    }
    
    class WtCtaGAOptimizer {
        +population_size: int
        +ngen_size: int
        +cx_prb: float
        +mut_prb: float
        +set_optimizing_target()
        +set_optimizing_func()
        +run_ga_optimizer()
    }
    
    BaseOptimizer <|-- WtCtaOptimizer
    BaseOptimizer <|-- WtHftOptimizer
    BaseOptimizer <|-- WtCtaGAOptimizer
```

Sources: [wtpy/apps/WtCtaOptimizer.py:17-23](), [wtpy/apps/WtHftOptimizer.py:28-56](), [wtpy/apps/WtCtaGAOptimizer.py:30-58]()

### Parameter Definition

The optimizers allow you to define three types of parameters:

1. **Mutable parameters**: Parameters that vary within a range (start value, end value, step size)
2. **Listed parameters**: Parameters with specific discrete values
3. **Fixed parameters**: Parameters that remain constant across all optimization runs

For example, to define a mutable parameter:

```python
optimizer.add_mutable_param("atrWindow", 10, 30, 2)  # name, start, end, step
```

Sources: [wtpy/apps/WtCtaOptimizer.py:259-269](), [wtpy/apps/WtHftOptimizer.py:77-87](), [wtpy/apps/WtCtaGAOptimizer.py:104-115]()

### CTA Strategy Optimizer (WtCtaOptimizer)

The `WtCtaOptimizer` is designed for optimizing Commodity Trading Advisor (CTA) strategy parameters. It generates all possible combinations of parameter values and runs backtests in parallel to find the optimal parameters.

Key features:

- **Parallel processing**: Uses multiple worker processes for faster optimization
- **Notification system**: Optional notification of optimization progress
- **Comprehensive analysis**: Generates detailed performance metrics for each parameter set
- **CSV export**: Outputs results to CSV for further analysis

Usage workflow:

```mermaid
sequenceDiagram
    participant User
    participant Optimizer as WtCtaOptimizer
    participant Engine as WtBtEngine
    participant Analyst as WtBtAnalyst
    
    User->>Optimizer: Create optimizer(worker_num)
    User->>Optimizer: add_mutable_param(name, start, end, step)
    User->>Optimizer: add_fixed_param(name, value)
    User->>Optimizer: set_strategy(StrategyClass, name_prefix)
    User->>Optimizer: config_backtest_env(deps_dir, cfg_file)
    User->>Optimizer: config_backtest_time(start_time, end_time)
    
    User->>Optimizer: go()
    activate Optimizer
    
    Optimizer->>Optimizer: __gen_tasks__(marker_file)
    
    loop For each parameter combination
        Optimizer->>Engine: Create engine
        Optimizer->>Engine: init(deps_dir, cfg_file)
        Optimizer->>Engine: configBacktest(start_time, end_time)
        Optimizer->>Engine: set_cta_strategy(strategy)
        Optimizer->>Engine: run_backtest()
        Engine->>Engine: Execute backtest
        Optimizer->>Analyst: Analyze results
    end
    
    Optimizer->>User: Return optimization summary
    deactivate Optimizer
```

Sources: [wtpy/apps/WtCtaOptimizer.py:236-544]()

### HFT Strategy Optimizer (WtHftOptimizer)

The `WtHftOptimizer` is specifically designed for High-Frequency Trading (HFT) strategies. It works similarly to the CTA optimizer but has specific metrics relevant to HFT strategies, such as holding periods measured in seconds rather than bars.

Key differences from the CTA optimizer:

- Analysis metrics tailored for HFT strategies
- Measures trade durations in seconds rather than bars
- Incorporates volatility and Sharpe/Calmar ratios in the analysis

Sources: [wtpy/apps/WtHftOptimizer.py:57-502]()

### Genetic Algorithm Optimizer (WtCtaGAOptimizer)

The `WtCtaGAOptimizer` uses genetic algorithms to efficiently search the parameter space instead of exhaustively testing all combinations. This can be much more efficient for strategies with many parameters or large parameter ranges.

Key features:

- **Evolutionary optimization**: Uses genetic algorithms from the DEAP library
- **Customizable fitness function**: Allows setting specific optimization targets
- **Population-based search**: Maintains a population of parameter sets that evolve over iterations
- **Selection, crossover, and mutation**: Uses these genetic operations to explore the parameter space

GA optimization process:

```mermaid
graph TD
    Start["Initialize Population<br/>(Random Parameter Sets)"] --> Evaluate["Evaluate Fitness<br/>(Run Backtests)"]
    Evaluate --> Selection["Selection<br/>(Choose Best Individuals)"]
    Selection --> Crossover["Crossover<br/>(Combine Parameters)"]
    Crossover --> Mutation["Mutation<br/>(Random Parameter Changes)"]
    Mutation --> NewGen["Create New Generation"]
    NewGen --> Converged{"Converged or<br/>Max Generations?"}
    Converged -->|No| Evaluate
    Converged -->|Yes| Result["Return Best Parameters"]
```

Sources: [wtpy/apps/WtCtaGAOptimizer.py:65-596]()

## Hot Contract Selection (WtHotPicker)

`WtHotPicker` is a tool for automatically selecting the most actively traded futures contracts (hot contracts) based on trading volume and open interest data. This is particularly useful for continuous backtesting and trading of futures contracts that expire periodically.

Features:

- **Multiple data sources**: Can fetch data from exchange websites or local snapshot files
- **Multiple exchanges**: Supports major Chinese futures exchanges (CFFEX, SHFE, CZCE, DCE, INE)
- **Automatic switching**: Determines when to switch between contracts based on volume/open interest
- **Email notification**: Can notify users when hot contracts change

Hot contract selection process:

```mermaid
graph TD
    subgraph "Data Collection"
        D1["Fetch Exchange Data<br/>(Volume & Open Interest)"] --> D2["Cache Data by Exchange"]
    end
    
    subgraph "Hot Contract Selection"
        H1["Sort Contracts by<br/>Volume/Open Interest"] --> H2["Identify Current Hot<br/>and Second Hot Contracts"]
        H2 --> H3["Determine Switch<br/>Conditions"]
        H3 --> H4["Generate Switch Rules"]
    end
    
    subgraph "Output & Notification"
        O1["Update Hot Contract Files"] --> O2["Update Mapping Files"]
        O2 --> O3["Send Email Notifications<br/>(Optional)"]
    end
    
    D2 --> H1
    H4 --> O1
```

Usage example:

```python
# Create hot picker with file paths
picker = WtHotPicker(markerFile="marker.json", hotFile="hots.json", secFile="seconds.json")

# Set cache monitor (data source)
cache_monitor = WtCacheMonExchg()  # or WtCacheMonSS for snapshot files
picker.set_cacher(cache_monitor)

# Execute hot contract selection
picker.execute_rebuild(beginDate=datetime(2020, 1, 1), endDate=datetime.now())
```

Sources: [wtpy/apps/WtHotPicker.py:617-912]()

## Detailed Workflow: Parameter Optimization

The parameter optimization process consists of these key steps:

1. **Parameter space definition**: Define mutable and fixed parameters
2. **Task generation**: Generate all parameter combinations to test
3. **Parallel execution**: Run backtests with different parameters in parallel
4. **Analysis**: Analyze backtest results for each parameter set
5. **Summary**: Generate a comprehensive summary of optimization results

```mermaid
flowchart TD
    subgraph "1. Parameter Definition"
        P1["Define Parameter Ranges"] --> P2["Set Strategy Type"]
        P2 --> P3["Configure Backtest Environment"]
    end
    
    subgraph "2. Task Generation"
        T1["Generate All Parameter Combinations"] --> T2["Create Named Strategy Instances"]
        T2 --> T3["Partition Tasks for Workers"]
    end
    
    subgraph "3. Parallel Execution"
        E1["Initialize Worker Processes"] --> E2["Execute Backtests"]
        E2 --> E3["Store Individual Results"]
    end
    
    subgraph "4. Result Analysis"
        A1["Collect All Results"] --> A2["Calculate Performance Metrics"]
        A2 --> A3["Rank Parameter Sets"]
    end
    
    P3 --> T1
    T3 --> E1
    E3 --> A1
    A3 --> Output["Export to CSV"]
```

Sources: [wtpy/apps/WtCtaOptimizer.py:430-508](), [wtpy/apps/WtHftOptimizer.py:419-465](), [wtpy/apps/WtCtaGAOptimizer.py:442-543]()

## Integration with Backtesting System

The optimization tools integrate tightly with the WonderTrader backtesting system, specifically:

1. They use `WtBtEngine` to execute backtests for each parameter set
2. They use `WtBtAnalyst` or custom analysis functions to evaluate backtest results
3. They share configuration with the backtesting system (directories, files, etc.)

```mermaid
graph TB
    subgraph "Optimization Tools"
        WtCtaOptimizer --> BacktestConfig
        WtHftOptimizer --> BacktestConfig
        WtCtaGAOptimizer --> BacktestConfig
    end
    
    subgraph "Backtesting System"
        BacktestConfig["Backtest Configuration"] --> WtBtEngine
        WtBtEngine --> BacktestResults["Backtest Results<br/>(CSV Files)"]
    end
    
    subgraph "Analysis"
        BacktestResults --> WtBtAnalyst
        WtBtAnalyst --> PerformanceMetrics["Performance Metrics"]
    end
    
    PerformanceMetrics --> OptimizationResult["Optimization Results<br/>(Parameter Rankings)"]
```

Sources: [wtpy/apps/WtCtaOptimizer.py:60-144](), [wtpy/apps/WtHftOptimizer.py:339-417](), [wtpy/apps/WtCtaGAOptimizer.py:224-439]()

## Performance Metrics

The optimization tools calculate and compare various performance metrics to rank parameter sets:

| Metric Category | CTA Metrics | HFT Metrics |
|-----------------|-------------|-------------|
| Return Metrics | Total Return, Annual Return | Total Return, Annual Return |
| Risk Metrics | Maximum Drawdown, Calmar Ratio, Sharpe Ratio | Maximum Drawdown, Volatility, Calmar Ratio, Sharpe Ratio |
| Trade Metrics | Win Rate, Win/Loss Ratio, Average Profit | Win Rate, Win/Loss Ratio, Average Profit |
| Holding Metrics | Average Winning Bars, Average Losing Bars | Average Winning Duration (s), Average Losing Duration (s) |
| Consistency Metrics | Max Consecutive Wins, Max Consecutive Losses | Max Consecutive Wins, Max Consecutive Losses |

Sources: [wtpy/apps/WtCtaOptimizer.py:110-143](), [wtpy/apps/WtHftOptimizer.py:224-317](), [wtpy/apps/WtCtaGAOptimizer.py:352-434]()

## Usage Examples

### Basic CTA Optimization Example

```python
from wtpy.apps import WtCtaOptimizer
from Strategies.DualThrust import StraDualThrust

# Create optimizer with 8 worker processes
optimizer = WtCtaOptimizer(worker_num=8)

# Define parameters
optimizer.add_mutable_param("k1", 0.1, 1.0, 0.1, ndigits=1)
optimizer.add_mutable_param("k2", 0.1, 1.0, 0.1, ndigits=1)
optimizer.add_fixed_param("days", 10)

# Set strategy
optimizer.set_strategy(StraDualThrust, "dt_")

# Configure backtest environment
optimizer.config_backtest_env(deps_dir="./common/", cfgfile="configbt.yaml")
optimizer.config_backtest_time(202101010930, 202112311500)

# Run optimization
optimizer.go()
```

### Hot Contract Selection Example

```python
from wtpy.apps import WtHotPicker, WtCacheMonExchg
import datetime

# Create hot picker
picker = WtHotPicker(markerFile="marker.json", hotFile="hots.json", secFile="seconds.json")

# Set cache monitor
cache_monitor = WtCacheMonExchg()
picker.set_cacher(cache_monitor)

# Execute rebuild for all exchanges
exchanges = ["CFFEX", "SHFE", "CZCE", "DCE", "INE"]
picker.execute_rebuild(
    beginDate=datetime.datetime(2020, 1, 1),
    endDate=datetime.datetime.now(),
    exchanges=exchanges
)
```

Sources: [wtpy/apps/WtCtaOptimizer.py:430-435](), [wtpy/apps/WtHotPicker.py:833-912]()

## Conclusion

The optimization tools in wtpy provide powerful capabilities for systematically improving trading strategies through parameter optimization and efficient contract selection. These tools integrate seamlessly with the backtesting engine to create a complete workflow from strategy development to optimization to deployment.

For detailed information on backtesting, see [Backtesting](#5).
For information on strategy development, see [Strategy Development](#4).

---

