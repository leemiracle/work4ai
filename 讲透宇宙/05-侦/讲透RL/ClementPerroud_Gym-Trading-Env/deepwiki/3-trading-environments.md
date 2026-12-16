<!-- source: DeepWiki mcp.deepwiki.com · repo ClementPerroud/Gym-Trading-Env · page 3 Trading Environments · fetched 2026-11-13 -->

# Trading Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/environment_desc.rst](docs/source/environment_desc.rst)
- [src/gym_trading_env/environments.py](src/gym_trading_env/environments.py)

</details>



## Purpose and Scope

This page provides a comprehensive overview of the core trading environment classes in Gym-Trading-Env. It covers the architecture, relationships, and responsibilities of `TradingEnv` and `MultiDatasetTradingEnv`, which implement the Gymnasium interface for reinforcement learning-based trading simulation.

For detailed parameter documentation and usage examples, see [TradingEnv](#3.1) and [MultiDatasetTradingEnv](#3.2). For information about configuring environments during training, see [Environment Configuration](#5.1). For specific details about action and observation spaces, see [Action and Observation Spaces](#3.3).

**Sources:** [src/gym_trading_env/environments.py:1-402](), [docs/source/environment_desc.rst:1-129]()

---

## Core Environment Classes

The codebase provides two main environment classes, both located in [src/gym_trading_env/environments.py]():

### TradingEnv

`TradingEnv` is the base environment class that implements a single-dataset trading simulation. It inherits from `gym.Env` and provides a complete Gymnasium-compliant interface for training RL agents on financial market data.

**Class Definition:** [src/gym_trading_env/environments.py:26-308]()

**Key Responsibilities:**
- Managing episode lifecycle (reset, step, termination)
- Processing agent actions and updating portfolio state
- Calculating rewards based on portfolio performance
- Tracking historical state through the `History` object
- Managing portfolio valuation through the `Portfolio` and `TargetPortfolio` objects
- Supporting complex trading operations (margin, short selling, limit orders)
- Providing observations from static and dynamic features

### MultiDatasetTradingEnv

`MultiDatasetTradingEnv` extends `TradingEnv` to support training on multiple datasets with automatic rotation. This design helps prevent overfitting by exposing the agent to diverse market conditions across different datasets.

**Class Definition:** [src/gym_trading_env/environments.py:309-401]()

**Key Responsibilities:**
- Loading and managing multiple datasets from a directory
- Rotating between datasets across episodes
- Applying preprocessing functions to each dataset
- Balancing dataset usage to ensure even exploration
- Delegating all trading logic to the parent `TradingEnv` class

**Sources:** [src/gym_trading_env/environments.py:26-401](), [docs/source/environment_desc.rst:9-28]()

---

## Class Hierarchy and Architecture

The following diagram illustrates the inheritance relationship and key components:

```mermaid
classDiagram
    class gym_Env {
        <<interface>>
        +reset()
        +step()
        +render()
        +action_space
        +observation_space
    }
    
    class TradingEnv {
        -df: DataFrame
        -positions: list
        -_idx: int
        -_step: int
        -_position: float
        -_portfolio: TargetPortfolio
        -historical_info: History
        -_limit_orders: dict
        +__init__(df, positions, ...)
        +reset(seed, options)
        +step(position_index)
        +render()
        +_trade(position, price)
        +_take_action(position)
        +_get_obs()
        +add_limit_order(position, limit, persistent)
        +add_metric(name, function)
        +save_for_render(dir)
    }
    
    class MultiDatasetTradingEnv {
        -dataset_dir: str
        -preprocess: function
        -dataset_pathes: list
        -dataset_nb_uses: ndarray
        -_episodes_on_this_dataset: int
        +__init__(dataset_dir, preprocess, ...)
        +next_dataset()
        +reset(seed, options)
    }
    
    class History {
        +set(...)
        +add(...)
        +__getitem__(key)
    }
    
    class TargetPortfolio {
        +trade_to_position(position, price, fees)
        +valorisation(price)
        +update_interest(rate)
        +get_portfolio_distribution()
        +real_position(price)
    }
    
    gym_Env <|-- TradingEnv
    TradingEnv <|-- MultiDatasetTradingEnv
    TradingEnv --> History: uses
    TradingEnv --> TargetPortfolio: uses
```

**Sources:** [src/gym_trading_env/environments.py:1-11, 26-401]()

---

## Gymnasium Interface Implementation

Both environment classes implement the standard Gymnasium interface. The following diagram shows the data flow during the typical RL training loop:

```mermaid
flowchart TB
    subgraph "External RL Agent"
        AGENT["RL Agent<br/>(SB3, RLlib, etc)"]
    end
    
    subgraph "TradingEnv / MultiDatasetTradingEnv"
        RESET["reset()<br/>[environments.py:163-199]"]
        STEP["step(position_index)<br/>[environments.py:233-272]"]
        GETOBS["_get_obs()<br/>[environments.py:152-160]"]
        ACTION["_take_action(position)<br/>[environments.py:213-215]"]
        TRADE["_trade(position, price)<br/>[environments.py:204-211]"]
        LIMITORDER["_take_action_order_limit()<br/>[environments.py:217-223]"]
    end
    
    subgraph "State Management"
        HISTORY["History Object<br/>historical_info"]
        PORTFOLIO["TargetPortfolio Object<br/>_portfolio"]
        DATAFRAME["DataFrame<br/>df with features"]
    end
    
    subgraph "Spaces"
        ACTION_SPACE["action_space<br/>Discrete(len(positions))"]
        OBS_SPACE["observation_space<br/>Box(-inf, +inf)"]
    end
    
    AGENT -->|"gym.make() / reset()"| RESET
    RESET -->|"obs, info"| AGENT
    AGENT -->|"step(action)"| STEP
    STEP -->|"obs, reward, done, truncated, info"| AGENT
    
    RESET --> HISTORY
    RESET --> PORTFOLIO
    RESET --> GETOBS
    
    STEP --> ACTION
    STEP --> LIMITORDER
    STEP --> GETOBS
    ACTION --> TRADE
    TRADE --> PORTFOLIO
    STEP --> HISTORY
    
    GETOBS --> DATAFRAME
    DATAFRAME -->|"static features"| GETOBS
    HISTORY -->|"dynamic features"| GETOBS
    
    ACTION_SPACE -.->|"defines"| AGENT
    OBS_SPACE -.->|"defines"| GETOBS
```

**Key Interface Methods:**

| Method | Description | Returns |
|--------|-------------|---------|
| `reset(seed, options)` | Initialize new episode, reset state | `(observation, info)` |
| `step(position_index)` | Execute action, advance environment | `(obs, reward, done, truncated, info)` |
| `render()` | Visualization (pass-through, actual rendering via Renderer) | `None` |

**Spaces Definition:** [src/gym_trading_env/environments.py:112-123]()

**Sources:** [src/gym_trading_env/environments.py:112-123, 163-272](), [docs/source/environment_desc.rst:12-21]()

---

## Core Component Integration

The trading environments rely on several utility classes to manage state and portfolio operations:

```mermaid
graph TB
    subgraph "TradingEnv Core State"
        ENV["TradingEnv Instance"]
        DF["self.df<br/>pandas DataFrame<br/>[environments.py:140]"]
        IDX["self._idx<br/>Current timestep<br/>[environments.py:171-177]"]
        POS["self._position<br/>Target position<br/>[environments.py:167]"]
        LIMIT["self._limit_orders<br/>Limit order dict<br/>[environments.py:168]"]
    end
    
    subgraph "History Tracking"
        HIST["self.historical_info<br/>History Object<br/>[environments.py:185]"]
        HIST_DATA["Stored Data:<br/>- idx, step, date<br/>- position, real_position<br/>- portfolio_valuation<br/>- portfolio_distribution<br/>- reward, data_*"]
    end
    
    subgraph "Portfolio Management"
        PORT["self._portfolio<br/>TargetPortfolio Object<br/>[environments.py:179-183]"]
        PORT_OPS["Operations:<br/>- trade_to_position()<br/>- valorisation()<br/>- update_interest()<br/>- get_portfolio_distribution()"]
    end
    
    subgraph "Feature Arrays"
        OBS_ARR["self._obs_array<br/>numpy array<br/>[environments.py:141]"]
        INFO_ARR["self._info_array<br/>numpy array<br/>[environments.py:142]"]
        PRICE_ARR["self._price_array<br/>numpy array<br/>[environments.py:143]"]
    end
    
    ENV --> DF
    ENV --> IDX
    ENV --> POS
    ENV --> LIMIT
    ENV --> HIST
    ENV --> PORT
    
    DF --> OBS_ARR
    DF --> INFO_ARR
    DF --> PRICE_ARR
    
    HIST --> HIST_DATA
    PORT --> PORT_OPS
    
    PORT_OPS -.->|"updates valuation"| HIST_DATA
    IDX -.->|"indexes into"| OBS_ARR
    IDX -.->|"indexes into"| PRICE_ARR
```

**Component Initialization:**

The environment initializes these components during `reset()`:

1. **History Object** [environments.py:185]() - Created with `max_size=len(df)` to store complete episode trajectory
2. **TargetPortfolio Object** [environments.py:179-183]() - Initialized with starting position, value, and price
3. **Feature Arrays** [environments.py:141-143]() - Pre-computed numpy arrays for efficient indexing

**Sources:** [src/gym_trading_env/environments.py:128-143, 163-199]()

---

## Dataset Management in MultiDatasetTradingEnv

`MultiDatasetTradingEnv` implements a dataset rotation strategy to ensure balanced exploration:

```mermaid
flowchart LR
    subgraph "Initialization"
        GLOB["glob.glob(dataset_dir)<br/>[environments.py:375]"]
        PATHS["self.dataset_pathes<br/>List of file paths"]
        USES["self.dataset_nb_uses<br/>Usage counter array<br/>[environments.py:377]"]
    end
    
    subgraph "Dataset Selection Logic"
        RESET["reset() called"]
        CHECK{"Episode count %<br/>episodes_between_<br/>dataset_switch == 0?"}
        NEXT["next_dataset()<br/>[environments.py:380-391]"]
        MIN["Find min(dataset_nb_uses)"]
        RANDOM["Random selection from<br/>least-used datasets"]
        LOAD["pd.read_pickle(path)"]
        PREPROC["self.preprocess(df)<br/>[environments.py:391]"]
        SETDF["self._set_df(df)<br/>[environments.py:396-397]"]
    end
    
    subgraph "Episode Counter"
        COUNTER["self._episodes_on_this_dataset<br/>[environments.py:394]"]
    end
    
    GLOB --> PATHS
    PATHS --> USES
    
    RESET --> COUNTER
    COUNTER --> CHECK
    CHECK -->|"Yes"| NEXT
    CHECK -->|"No"| SETDF
    NEXT --> MIN
    MIN --> RANDOM
    RANDOM --> LOAD
    LOAD --> PREPROC
    PREPROC --> SETDF
    NEXT -.->|"Increment"| USES
```

**Dataset Selection Algorithm:**

1. Track number of times each dataset has been used in `dataset_nb_uses` array
2. On reset, check if `_episodes_on_this_dataset % episodes_between_dataset_switch == 0`
3. If switching, find all datasets with minimum usage count
4. Randomly select one of the least-used datasets
5. Load dataset, apply preprocessing function, and update environment

**Key Parameters:**

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `dataset_dir` | str | Glob pattern for dataset files | Required |
| `preprocess` | function | Transform function applied to each dataset | `lambda df: df` |
| `episodes_between_dataset_switch` | int | Episodes before switching datasets | `1` |

**Sources:** [src/gym_trading_env/environments.py:365-401]()

---

## Reward Function System

The environment uses a pluggable reward function system to allow customization:

```mermaid
flowchart TB
    subgraph "Default Reward"
        BASIC["basic_reward_function(history)<br/>[environments.py:17-18]"]
        FORMULA["ln(portfolio_valuation[-1] /<br/>portfolio_valuation[-2])"]
    end
    
    subgraph "Environment Step"
        STEP["step(position_index)"]
        DONE_CHECK{"Portfolio value <= 0<br/>or episode ended?"}
        CALC_REWARD["reward = self.reward_function(<br/>self.historical_info)<br/>[environments.py:266]"]
        STORE["self.historical_info['reward', -1] = reward<br/>[environments.py:267]"]
    end
    
    subgraph "Custom Reward"
        CUSTOM["User-defined reward_function"]
        HISTORY_ACCESS["Access to History object:<br/>- All past states<br/>- Portfolio valuations<br/>- Positions<br/>- Custom metrics"]
    end
    
    BASIC -->|"Default"| CALC_REWARD
    CUSTOM -->|"Optional"| CALC_REWARD
    
    STEP --> DONE_CHECK
    DONE_CHECK -->|"Not done"| CALC_REWARD
    DONE_CHECK -->|"Done"| STORE
    CALC_REWARD --> STORE
    
    CALC_REWARD --> HISTORY_ACCESS
```

**Reward Calculation:** [src/gym_trading_env/environments.py:17-18, 265-267]()

The default reward function computes the log return of portfolio valuation between consecutive steps. This provides a normalized measure of portfolio growth that is suitable for RL training.

**Sources:** [src/gym_trading_env/environments.py:17-18, 233-272](), [docs/source/environment_desc.rst:107-110]()

---

## Dynamic Feature System

The environment supports dynamic features that are computed at each step based on the current state:

```mermaid
flowchart LR
    subgraph "Feature Types"
        STATIC["Static Features<br/>From DataFrame columns<br/>with 'feature' in name<br/>[environments.py:130]"]
        DYNAMIC["Dynamic Features<br/>Computed from History<br/>[environments.py:135-138]"]
    end
    
    subgraph "Default Dynamic Features"
        LAST_POS["dynamic_feature_last_position_taken<br/>history['position', -1]<br/>[environments.py:20-21]"]
        REAL_POS["dynamic_feature_real_position<br/>history['real_position', -1]<br/>[environments.py:23-24]"]
    end
    
    subgraph "Observation Construction"
        GETOBS["_get_obs()<br/>[environments.py:152-160]"]
        COMPUTE["Compute dynamic features:<br/>for i, func in enumerate(<br/>dynamic_feature_functions)<br/>[environments.py:153-154]"]
        ARRAY["obs_array[_idx,<br/>_nb_static_features + i]"]
        RETURN["Return observation array<br/>(optionally windowed)"]
    end
    
    STATIC --> GETOBS
    DYNAMIC --> GETOBS
    LAST_POS --> DYNAMIC
    REAL_POS --> DYNAMIC
    
    GETOBS --> COMPUTE
    COMPUTE --> ARRAY
    ARRAY --> RETURN
```

**Feature Column Identification:** [src/gym_trading_env/environments.py:130-138]()

The environment automatically identifies static features by searching for columns containing the substring `"feature"` in their names. Dynamic features are appended as columns with names like `"dynamic_feature__0"`, `"dynamic_feature__1"`, etc.

**Sources:** [src/gym_trading_env/environments.py:20-24, 82-99, 130-160](), [docs/source/environment_desc.rst:76-106]()

---

## Environment Registration

Both environment classes are registered with Gymnasium for easy instantiation:

```mermaid
flowchart TB
    subgraph "User Code"
        IMPORT["import gymnasium as gym<br/>import gym_trading_env"]
        MAKE["gym.make('TradingEnv', df=df, ...)<br/>OR<br/>gym.make('MultiDatasetTradingEnv',<br/>dataset_dir='data/*.pkl', ...)"]
    end
    
    subgraph "Gymnasium Registry"
        REGISTRY["Gymnasium Environment Registry"]
        LOOKUP["Look up 'TradingEnv' or<br/>'MultiDatasetTradingEnv'"]
    end
    
    subgraph "Environment Instantiation"
        INIT_SINGLE["TradingEnv.__init__(...)<br/>[environments.py:79-125]"]
        INIT_MULTI["MultiDatasetTradingEnv.__init__(...)<br/>[environments.py:365-378]"]
        INSTANCE["Environment Instance"]
    end
    
    IMPORT --> MAKE
    MAKE --> REGISTRY
    REGISTRY --> LOOKUP
    LOOKUP -->|"'TradingEnv'"| INIT_SINGLE
    LOOKUP -->|"'MultiDatasetTradingEnv'"| INIT_MULTI
    INIT_SINGLE --> INSTANCE
    INIT_MULTI --> INSTANCE
```

**Registration Location:** Environment registration occurs when the `gym_trading_env` package is imported, making the environments available through `gym.make()`.

**Usage Pattern:**

```python
# Single dataset
env = gym.make('TradingEnv', 
               df=dataframe,
               positions=[0, 0.5, 1],
               trading_fees=0.001)

# Multiple datasets
env = gym.make('MultiDatasetTradingEnv',
               dataset_dir='data/*.pkl',
               preprocess=preprocess_func,
               positions=[0, 1])
```

**Sources:** [src/gym_trading_env/environments.py:26-93, 309-378](), [docs/source/environment_desc.rst:20, 320-326]()

---

## Episode Termination Conditions

The environment implements two types of episode termination:

| Condition | Type | Trigger | Return Value |
|-----------|------|---------|--------------|
| Portfolio bankruptcy | `done=True` | `portfolio_value <= 0` | [environments.py:246-247]() |
| End of data | `truncated=True` | `_idx >= len(df) - 1` | [environments.py:248-249]() |
| Max duration reached | `truncated=True` | `_step >= max_episode_duration - 1` | [environments.py:250-251]() |

**Termination Logic:** [src/gym_trading_env/environments.py:244-251]()

When termination occurs, the environment calculates performance metrics [environments.py:270]() and logs results if `verbose > 0` [environments.py:271]().

**Sources:** [src/gym_trading_env/environments.py:233-272](), [docs/source/environment_desc.rst:117-124]()

---

## Summary

The trading environment system provides a flexible, Gymnasium-compliant framework for RL-based trading research:

- **TradingEnv** implements core trading simulation logic with position management, portfolio tracking, and reward calculation
- **MultiDatasetTradingEnv** extends this with multi-dataset support to improve generalization
- Both classes integrate with standard RL frameworks through the Gymnasium interface
- The architecture separates concerns: `History` for state tracking, `TargetPortfolio` for portfolio operations, and the environment for coordination
- Customization is supported through pluggable reward functions, dynamic features, and preprocessing pipelines

For implementation details of specific features, refer to the child pages: [TradingEnv](#3.1), [MultiDatasetTradingEnv](#3.2), [Action and Observation Spaces](#3.3), and [Episode Lifecycle](#3.4).

**Sources:** [src/gym_trading_env/environments.py:1-402](), [docs/source/environment_desc.rst:1-129]()

---

