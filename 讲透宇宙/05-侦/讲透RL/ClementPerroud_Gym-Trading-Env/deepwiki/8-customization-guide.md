<!-- source: DeepWiki mcp.deepwiki.com · repo ClementPerroud/Gym-Trading-Env · page 8 Customization Guide · fetched 2026-11-13 -->

# Customization Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/customization.rst](docs/source/customization.rst)
- [src/gym_trading_env/environments.py](src/gym_trading_env/environments.py)

</details>



## Purpose and Scope

This guide provides a comprehensive overview of customizing Gym-Trading-Env to meet specific research and trading requirements. The framework is designed with extensibility as a core principle, allowing users to modify reward calculation, tracking metrics, feature engineering, and data preprocessing without altering core environment behavior.

For specific implementation details, see:
- Custom reward functions: [8.1](#8.1)
- Custom metrics and logging: [8.2](#8.2)  
- Dynamic and static features: [8.3](#8.3)
- History object usage: [8.4](#8.4)
- Environment configuration parameters: [5.1](#5.1)

## Customization Architecture

The framework provides five primary customization points that integrate into the environment lifecycle:

```mermaid
graph TB
    subgraph "Environment Initialization"
        INIT["TradingEnv.__init__()"]
        PARAMS["Configuration Parameters"]
    end
    
    subgraph "Customization Points"
        REWARD["reward_function"]
        DYNAMIC["dynamic_feature_functions"]
        METRICS["log_metrics"]
        PREPROCESS["preprocess (Multi-Dataset)"]
        POSITIONS["positions"]
    end
    
    subgraph "Core Systems"
        HISTORY["History Object"]
        PORTFOLIO["Portfolio/TargetPortfolio"]
        OBS["Observation Space"]
        STEP["step() Method"]
    end
    
    subgraph "Episode Lifecycle"
        RESET["reset()"]
        STEP_LOOP["step() Loop"]
        CALC_METRICS["calculate_metrics()"]
        LOG["log()"]
    end
    
    INIT --> REWARD
    INIT --> DYNAMIC
    INIT --> METRICS
    INIT --> POSITIONS
    INIT --> PREPROCESS
    
    REWARD --> STEP
    DYNAMIC --> OBS
    METRICS --> CALC_METRICS
    PREPROCESS --> INIT
    POSITIONS --> STEP
    
    RESET --> HISTORY
    STEP_LOOP --> HISTORY
    STEP_LOOP --> PORTFOLIO
    STEP_LOOP --> STEP
    
    HISTORY --> REWARD
    HISTORY --> DYNAMIC
    HISTORY --> METRICS
    
    STEP --> CALC_METRICS
    CALC_METRICS --> LOG
```

**Sources:** [src/gym_trading_env/environments.py:79-125]()

## Customization Points Overview

| Customization Type | Parameter/Method | When Applied | Input | Output | Page Reference |
|-------------------|------------------|--------------|-------|--------|----------------|
| Reward Function | `reward_function` | Every `step()` | `History` object | `float` | [8.1](#8.1) |
| Dynamic Features | `dynamic_feature_functions` | Observation generation | `History` object | `float` or numeric | [8.3](#8.3) |
| Metrics | `add_metric()` | End of episode | `History` object | Any (preferably `str`) | [8.2](#8.2) |
| Data Preprocessing | `preprocess` | Dataset loading | `pd.DataFrame` | `pd.DataFrame` | [6.1](#6.1) |
| Position Space | `positions` | Initialization | N/A | `list[float]` | [5.2](#5.2) |

**Sources:** [src/gym_trading_env/environments.py:40-106](), [docs/source/customization.rst:1-70]()

## Core Customization Components

### History Object

The `History` object is the central interface for all customization functions. It provides indexed access to episode state data including portfolio valuations, positions, prices, and custom data fields.

```mermaid
flowchart LR
    subgraph "History Object Interface"
        HISTORY["History Instance<br/>(historical_info)"]
        ACCESS["Indexed Access<br/>history[key, index]"]
    end
    
    subgraph "Data Storage"
        PORTFOLIO_VAL["portfolio_valuation"]
        POSITION["position"]
        REAL_POS["real_position"]
        DATA["data_* (OHLCV)"]
        REWARD["reward"]
        CUSTOM["Custom Fields"]
    end
    
    subgraph "Consumers"
        REWARD_FN["reward_function"]
        DYNAMIC_FN["dynamic_feature_functions"]
        METRIC_FN["metric functions"]
    end
    
    HISTORY --> ACCESS
    
    ACCESS --> PORTFOLIO_VAL
    ACCESS --> POSITION
    ACCESS --> REAL_POS
    ACCESS --> DATA
    ACCESS --> REWARD
    ACCESS --> CUSTOM
    
    PORTFOLIO_VAL --> REWARD_FN
    PORTFOLIO_VAL --> METRIC_FN
    POSITION --> DYNAMIC_FN
    REAL_POS --> DYNAMIC_FN
    DATA --> REWARD_FN
    DATA --> METRIC_FN
```

**Sources:** [src/gym_trading_env/environments.py:10](), [src/gym_trading_env/environments.py:185-197](), [src/gym_trading_env/environments.py:253-264]()

The `History` object is instantiated at `reset()` and updated at each `step()`, providing negative indexing (-1 for most recent, -2 for previous, etc.) for temporal data access.

**Sources:** [src/gym_trading_env/environments.py:185]()

### Reward Function Customization

The `reward_function` parameter accepts any callable that takes a `History` object and returns a float. This function is invoked at every step after portfolio valuation is updated.

**Default Implementation:**
```python
def basic_reward_function(history : History):
    return np.log(history["portfolio_valuation", -1] / history["portfolio_valuation", -2])
```

**Sources:** [src/gym_trading_env/environments.py:17-18]()

The default reward is the log return of portfolio valuation between consecutive steps. This function is called at line 266 within the `step()` method, only when the episode is not done (portfolio value > 0).

**Sources:** [src/gym_trading_env/environments.py:265-267]()

For detailed examples and best practices, see [8.1](#8.1).

### Dynamic Feature Functions

Dynamic feature functions generate observation components that change based on environment state, complementing static features from the input DataFrame. Each function receives the `History` object and returns a numeric value appended to the observation vector.

```mermaid
flowchart TB
    subgraph "Feature Generation Pipeline"
        DF["Input DataFrame"]
        STATIC["Static Features<br/>(columns with 'feature')"]
        DYNAMIC_LIST["dynamic_feature_functions"]
    end
    
    subgraph "Default Dynamic Features"
        LAST_POS["dynamic_feature_last_position_taken<br/>history['position', -1]"]
        REAL_POS["dynamic_feature_real_position<br/>history['real_position', -1]"]
    end
    
    subgraph "Observation Assembly"
        OBS_ARRAY["_obs_array"]
        GET_OBS["_get_obs()"]
    end
    
    DF --> STATIC
    DYNAMIC_LIST --> LAST_POS
    DYNAMIC_LIST --> REAL_POS
    
    STATIC --> OBS_ARRAY
    LAST_POS --> OBS_ARRAY
    REAL_POS --> OBS_ARRAY
    
    OBS_ARRAY --> GET_OBS
    
    GET_OBS --> AGENT["RL Agent"]
```

**Sources:** [src/gym_trading_env/environments.py:20-24](), [src/gym_trading_env/environments.py:82](), [src/gym_trading_env/environments.py:135-138](), [src/gym_trading_env/environments.py:152-160]()

The framework adds placeholder columns for dynamic features during initialization and populates them during observation generation. The number of dynamic features determines the observation space dimensionality alongside static features.

**Sources:** [src/gym_trading_env/environments.py:135-138]()

For comprehensive feature engineering guidance, see [8.3](#8.3).

### Custom Metrics

The `add_metric()` method registers custom logging functions that execute at episode termination. These metrics appear in verbose output and are accessible via `get_metrics()`.

**Method Signature:**
```python
def add_metric(self, name, function):
    self.log_metrics.append({
        'name': name,
        'function': function
    })
```

**Sources:** [src/gym_trading_env/environments.py:274-278]()

Metrics are calculated in `calculate_metrics()` which iterates through `log_metrics` and invokes each function with the `History` object:

**Sources:** [src/gym_trading_env/environments.py:279-288]()

The results are stored in `self.results_metrics` dictionary and displayed if `verbose > 0`:

**Sources:** [src/gym_trading_env/environments.py:289-294]()

For detailed metric implementation patterns, see [8.2](#8.2).

### Data Preprocessing

For `MultiDatasetTradingEnv`, the `preprocess` parameter accepts a function that transforms DataFrames before environment initialization. This enables consistent feature engineering across multiple datasets.

```mermaid
flowchart LR
    subgraph "Multi-Dataset Loading"
        GLOB["glob.glob(dataset_dir)"]
        PATHS["Dataset Paths"]
    end
    
    subgraph "Dataset Selection"
        SELECT["next_dataset()"]
        LEAST_USED["Select least-used dataset"]
    end
    
    subgraph "Preprocessing"
        READ["pd.read_pickle()"]
        PREPROCESS["preprocess function"]
        PROCESSED["Processed DataFrame"]
    end
    
    subgraph "Environment Setup"
        SET_DF["_set_df()"]
        FEATURES["Extract feature columns"]
        OBS_SPACE["Observation Space"]
    end
    
    GLOB --> PATHS
    PATHS --> SELECT
    SELECT --> LEAST_USED
    LEAST_USED --> READ
    READ --> PREPROCESS
    PREPROCESS --> PROCESSED
    PROCESSED --> SET_DF
    SET_DF --> FEATURES
    FEATURES --> OBS_SPACE
```

**Sources:** [src/gym_trading_env/environments.py:365-401]()

The preprocessing function is applied at line 391 when loading each dataset:

**Sources:** [src/gym_trading_env/environments.py:380-391]()

The `preprocess` function must return a DataFrame with the required structure (OHLCV columns, DatetimeIndex, feature columns). See [4.2](#4.2) for data format requirements.

**Sources:** [src/gym_trading_env/environments.py:332-359]()

## Integration Flow

The following diagram illustrates how custom components integrate with the environment's execution flow:

```mermaid
sequenceDiagram
    participant Agent
    participant TradingEnv
    participant History
    participant Portfolio
    participant CustomFunctions
    
    Agent->>TradingEnv: reset()
    TradingEnv->>History: Create new History instance
    TradingEnv->>Portfolio: Initialize TargetPortfolio
    TradingEnv->>History: Set initial state
    TradingEnv->>CustomFunctions: Call dynamic_feature_functions
    CustomFunctions-->>TradingEnv: Feature values
    TradingEnv-->>Agent: Initial observation
    
    loop Episode Steps
        Agent->>TradingEnv: step(action)
        TradingEnv->>Portfolio: Update positions & interest
        TradingEnv->>History: Add step data
        TradingEnv->>CustomFunctions: Call reward_function(History)
        CustomFunctions-->>TradingEnv: Reward value
        TradingEnv->>History: Store reward
        TradingEnv->>CustomFunctions: Call dynamic_feature_functions
        CustomFunctions-->>TradingEnv: Feature values
        TradingEnv-->>Agent: observation, reward, done, info
    end
    
    Note over TradingEnv,CustomFunctions: Episode Termination
    TradingEnv->>CustomFunctions: Call all metric functions
    CustomFunctions-->>TradingEnv: Metric values
    TradingEnv->>TradingEnv: log() metrics
```

**Sources:** [src/gym_trading_env/environments.py:163-272]()

## Customization Best Practices

### Function Signatures

All custom functions follow consistent interfaces:

| Function Type | Signature | Return Type |
|--------------|-----------|-------------|
| Reward Function | `f(history: History) -> float` | `float` |
| Dynamic Feature | `f(history: History) -> numeric` | `float` or `int` |
| Metric Function | `f(history: History) -> any` | Any (prefer `str` for display) |
| Preprocess | `f(df: pd.DataFrame) -> pd.DataFrame` | `pd.DataFrame` |

**Sources:** [src/gym_trading_env/environments.py:17-24](), [docs/source/customization.rst:13-14](), [docs/source/customization.rst:38]()

### State Access Patterns

Custom functions access historical state through the `History` object using tuple indexing:

- `history[key, -1]` - Most recent value
- `history[key, -2]` - Previous value  
- `history[key]` - All values as array

Common keys include:
- `"portfolio_valuation"` - Total portfolio value
- `"position"` - Target position taken
- `"real_position"` - Actual position after price changes
- `"data_close"` - Close price (and other OHLCV: `data_open`, `data_high`, `data_low`)
- `"reward"` - Reward at each step

**Sources:** [src/gym_trading_env/environments.py:186-197](), [src/gym_trading_env/environments.py:253-264]()

### Error Handling

The framework includes warnings-as-errors for numerical operations:

**Sources:** [src/gym_trading_env/environments.py:14-15]()

Custom functions should handle edge cases (division by zero, NaN values) to prevent environment failures during training.

## Parameter Reference

### TradingEnv Customization Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `positions` | `list[float]` | `[0, 1]` | Allowed position values |
| `dynamic_feature_functions` | `list[callable]` | `[last_position, real_position]` | Functions generating dynamic observations |
| `reward_function` | `callable` | `basic_reward_function` | Reward calculation function |
| `windows` | `int` or `None` | `None` | Historical window size for observations |
| `trading_fees` | `float` | `0` | Transaction cost percentage |
| `borrow_interest_rate` | `float` | `0` | Per-step interest rate for leverage |
| `portfolio_initial_value` | `float` | `1000` | Starting portfolio value |
| `initial_position` | `float` or `"random"` | `"random"` | Initial position |
| `max_episode_duration` | `int` or `"max"` | `"max"` | Episode length in steps |
| `verbose` | `int` | `1` | Logging verbosity (0, 1, 2) |

**Sources:** [src/gym_trading_env/environments.py:79-93]()

### MultiDatasetTradingEnv Additional Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dataset_dir` | `str` | Required | Glob pattern for dataset files |
| `preprocess` | `callable` | `lambda df: df` | DataFrame preprocessing function |
| `episodes_between_dataset_switch` | `int` | `1` | Episodes before switching datasets |

**Sources:** [src/gym_trading_env/environments.py:365-374]()

## Related Documentation

- **Detailed Customization Guides:**
  - Custom reward functions: [8.1](#8.1)
  - Custom metrics: [8.2](#8.2)
  - Dynamic and static features: [8.3](#8.3)
  - History object API: [8.4](#8.4)

- **Related Topics:**
  - Environment configuration: [5.1](#5.1)
  - Position system: [5.2](#5.2)
  - Feature engineering: [4.3](#4.3)
  - Multi-dataset training: [6.1](#6.1)

**Sources:** [docs/source/customization.rst:1-70]()

---

