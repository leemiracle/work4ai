<!-- source: DeepWiki mcp.deepwiki.com · repo ClementPerroud/Gym-Trading-Env · page 5 Training RL Agents · fetched 2026-11-13 -->

# Training RL Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/rl_tutorial.rst](docs/source/rl_tutorial.rst)
- [src/gym_trading_env/environments.py](src/gym_trading_env/environments.py)

</details>



## Purpose and Scope

This page provides a comprehensive guide to training reinforcement learning agents using Gym-Trading-Env. It covers the complete training workflow from environment creation through the training loop to performance evaluation. This page serves as the main entry point for understanding how to use the trading environments for RL applications.

For specific configuration parameters, see [Environment Configuration](#5.1). For details on the position-based trading system, see [Position System](#5.2). For custom reward design, see [Reward Functions](#5.3). For tracking and logging performance, see [Performance Metrics](#5.4).

## Overview

Gym-Trading-Env implements the Gymnasium API standard, making it compatible with any RL framework. The environment follows a position-based action paradigm where agents select target portfolio positions rather than discrete buy/sell actions. This design enables complex trading strategies including long positions, short selling, and leveraged trading through a simple discrete action space.

The training process involves:
1. Creating an environment with market data and configuration parameters
2. Resetting the environment to start an episode
3. Iteratively stepping through the environment with agent actions
4. Receiving observations, rewards, and termination signals
5. Tracking performance metrics and logging results

Sources: [src/gym_trading_env/environments.py:26-78](), [docs/source/rl_tutorial.rst:1-11]()

## Training Workflow

```mermaid
flowchart TD
    START([Start Training]) --> LOAD_DATA["Load Market Data<br/>(pd.DataFrame)"]
    LOAD_DATA --> FEATURES["Create Features<br/>(columns with 'feature' keyword)"]
    FEATURES --> CREATE_ENV["Create Environment<br/>gym.make('TradingEnv', df=df, ...)"]
    
    CREATE_ENV --> RESET["env.reset()<br/>Returns: observation, info"]
    RESET --> INIT_STATE["Initialize Episode State<br/>- random/fixed initial position<br/>- portfolio value<br/>- history tracking"]
    
    INIT_STATE --> AGENT_ACTION["Agent Selects Action<br/>position_index = policy(observation)"]
    AGENT_ACTION --> STEP["env.step(position_index)<br/>Returns: obs, reward, done, truncated, info"]
    
    STEP --> EXECUTE["Execute Trading Logic<br/>- Trade to target position<br/>- Apply fees & interest<br/>- Update portfolio value"]
    EXECUTE --> LIMIT_ORDERS["Process Limit Orders<br/>_take_action_order_limit()"]
    LIMIT_ORDERS --> CALC_REWARD["Calculate Reward<br/>reward_function(history)"]
    
    CALC_REWARD --> UPDATE_HISTORY["Update History<br/>- portfolio valuation<br/>- position<br/>- reward"]
    
    UPDATE_HISTORY --> CHECK_DONE{Episode Done?}
    CHECK_DONE -->|"portfolio_value <= 0"| TERM_DONE["done = True"]
    CHECK_DONE -->|"idx >= len(df) - 1"| TERM_TRUNC["truncated = True"]
    CHECK_DONE -->|"step >= max_duration"| TERM_TRUNC
    CHECK_DONE -->|Continue| AGENT_ACTION
    
    TERM_DONE --> METRICS["Calculate Metrics<br/>calculate_metrics()"]
    TERM_TRUNC --> METRICS
    
    METRICS --> LOG["Log Results<br/>log()"]
    LOG --> NEXT{Continue Training?}
    NEXT -->|Yes| RESET
    NEXT -->|No| END([End Training])
```

Sources: [src/gym_trading_env/environments.py:163-272](), [docs/source/rl_tutorial.rst:146-165]()

## Environment Creation

Environments are created using the standard Gymnasium `gym.make()` API. The `TradingEnv` class requires a DataFrame with market data and accepts numerous configuration parameters.

### Basic Environment Setup

```python
import gymnasium as gym
import gym_trading_env

env = gym.make("TradingEnv",
    name="BTCUSD",
    df=df,  # DataFrame with market data and features
    positions=[-1, 0, 1],  # Available positions
    trading_fees=0.01/100,  # 0.01% per trade
    borrow_interest_rate=0.0003/100,  # Interest for margin positions
    portfolio_initial_value=1000,  # Starting portfolio value
    max_episode_duration='max'  # Episode length
)
```

### Environment Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `df` | pd.DataFrame | Required | Market data with features |
| `positions` | list | `[0, 1]` | Allowed portfolio positions |
| `reward_function` | function | `basic_reward_function` | Reward calculation function |
| `trading_fees` | float | `0` | Transaction fees (0.01 = 1%) |
| `borrow_interest_rate` | float | `0` | Interest rate per step for margin |
| `portfolio_initial_value` | float | `1000` | Initial portfolio value |
| `initial_position` | float or 'random' | `'random'` | Starting position |
| `max_episode_duration` | int or 'max' | `'max'` | Maximum steps per episode |
| `windows` | int or None | `None` | Observation window size |
| `verbose` | int | `1` | Logging verbosity |

For detailed parameter documentation, see [Environment Configuration](#5.1).

Sources: [src/gym_trading_env/environments.py:79-127](), [docs/source/rl_tutorial.rst:127-144]()

## The Training Loop

The training loop follows the standard Gymnasium pattern: reset the environment, then repeatedly step until termination.

### Episode Initialization (reset)

The `reset()` method initializes a new episode:

```python
observation, info = env.reset()
```

**Reset Process:**

```mermaid
flowchart LR
    RESET["reset(seed, options)"] --> SELECT_POS["Select Initial Position<br/>random or fixed"]
    SELECT_POS --> SELECT_IDX["Select Starting Index<br/>- 0 if max_episode_duration='max'<br/>- random if max_episode_duration is int"]
    SELECT_IDX --> INIT_PORT["Initialize Portfolio<br/>TargetPortfolio(position, value, price)"]
    INIT_PORT --> INIT_HIST["Initialize History<br/>History(max_size=len(df))"]
    INIT_HIST --> RECORD["Record Initial State<br/>- date, position, valuation<br/>- portfolio distribution"]
    RECORD --> RETURN["Return observation, info"]
```

**Key Classes Initialized:**
- `TargetPortfolio`: Manages portfolio assets and valuations [src/gym_trading_env/environments.py:179-183]()
- `History`: Tracks all episode state over time [src/gym_trading_env/environments.py:185-197]()

Sources: [src/gym_trading_env/environments.py:163-199]()

### Episode Step

The `step()` method executes one timestep:

```python
observation, reward, done, truncated, info = env.step(position_index)
```

**Step Execution Flow:**

```mermaid
flowchart TD
    STEP["step(position_index)"] --> ACTION{"position_index<br/>provided?"}
    ACTION -->|Yes| TRADE["_take_action()<br/>Trade to positions[position_index]"]
    ACTION -->|No| SKIP_TRADE["Skip trading"]
    
    TRADE --> INCREMENT
    SKIP_TRADE --> INCREMENT["Increment _idx and _step"]
    
    INCREMENT --> LIMIT["_take_action_order_limit()<br/>Process pending limit orders"]
    LIMIT --> INTEREST["Update Interest<br/>portfolio.update_interest()"]
    INTEREST --> VALUATION["Calculate Portfolio Value<br/>portfolio.valorisation(price)"]
    
    VALUATION --> CHECK_TERM{"Check Termination"}
    CHECK_TERM -->|"value <= 0"| SET_DONE["done = True"]
    CHECK_TERM -->|"idx >= len(df)-1"| SET_TRUNC["truncated = True"]
    CHECK_TERM -->|"step >= max_duration"| SET_TRUNC
    CHECK_TERM -->|Continue| SET_CONT["done, truncated = False"]
    
    SET_DONE --> UPDATE_HIST
    SET_TRUNC --> UPDATE_HIST
    SET_CONT --> UPDATE_HIST["Update History<br/>Add current state"]
    
    UPDATE_HIST --> CALC_REW["Calculate Reward<br/>reward_function(history)"]
    CALC_REW --> FINAL{"Episode<br/>Ended?"}
    FINAL -->|Yes| METRICS["calculate_metrics()<br/>log()"]
    FINAL -->|No| RETURN
    METRICS --> RETURN["Return obs, reward,<br/>done, truncated, info"]
```

Sources: [src/gym_trading_env/environments.py:233-272]()

## Action Space

The environment uses a `Discrete` action space where each action corresponds to a target portfolio position by index.

```python
# From environments.py
self.action_space = spaces.Discrete(len(positions))
```

### Position-Based Actions

Unlike traditional buy/sell actions, agents select target portfolio positions. The environment automatically executes the necessary trades to reach the target position.

| Position Value | Meaning | Trading Operation |
|----------------|---------|-------------------|
| `0` | 0% in asset, 100% in cash | Full exit / sell all |
| `1` | 100% in asset, 0% in cash | Full long position |
| `0.5` | 50% in asset, 50% in cash | Partial long position |
| `-1` | Short position (100% borrowed) | Short selling |
| `2` | Leveraged long (100% borrowed) | Margin long |

**Example:**
```python
env = gym.make("TradingEnv", 
    df=df,
    positions=[-1, 0, 0.5, 1]  # 4 discrete actions
)
# action_space = Discrete(4)
# action 0 -> position -1 (short)
# action 1 -> position 0 (exit)
# action 2 -> position 0.5 (half long)
# action 3 -> position 1 (full long)
```

For detailed explanation of position mechanics, margin trading, and short selling, see [Position System](#5.2).

Sources: [src/gym_trading_env/environments.py:98-112](), [docs/source/rl_tutorial.rst:11-44]()

## Observation Space

The observation space is a `Box` space containing feature values at the current timestep.

```python
# From environments.py
self.observation_space = spaces.Box(-np.inf, np.inf, shape=[self._nb_features])
```

### Feature Types

**Static Features:** Columns in the DataFrame containing the keyword `"feature"` in their names. These are pre-computed before training.

```python
# Example feature engineering
df["feature_close"] = df["close"].pct_change()
df["feature_open"] = df["open"] / df["close"]
df["feature_high"] = df["high"] / df["close"]
df["feature_volume"] = df["volume"] / df["volume"].rolling(24).max()
```

**Dynamic Features:** Computed at each step using functions that access the `History` object. Two default dynamic features are included:

1. `dynamic_feature_last_position_taken`: The agent's most recent position [src/gym_trading_env/environments.py:20-21]()
2. `dynamic_feature_real_position`: The actual portfolio position after price changes [src/gym_trading_env/environments.py:23-24]()

### Windowed Observations

When `windows` parameter is set, observations return the past N timesteps:

```python
env = gym.make("TradingEnv", df=df, windows=10)
# observation.shape = (10, num_features)
```

For more details on feature engineering, see [Feature Engineering](#4.3).

Sources: [src/gym_trading_env/environments.py:113-161](), [docs/source/rl_tutorial.rst:88-124]()

## Reward Mechanism

The default reward function calculates the log return of portfolio valuation between consecutive steps:

```python
def basic_reward_function(history: History):
    return np.log(history["portfolio_valuation", -1] / 
                  history["portfolio_valuation", -2])
```

### Reward Calculation Timing

```mermaid
flowchart LR
    STEP["env.step()"] --> TRADE["Execute Trade"]
    TRADE --> UPDATE["Update Portfolio<br/>Apply fees & interest"]
    UPDATE --> RECORD["Record State<br/>in History"]
    RECORD --> CHECK{"done?"}
    CHECK -->|No| CALC["reward = reward_function(history)"]
    CHECK -->|Yes| ZERO["reward = 0<br/>(terminal state)"]
    CALC --> STORE["Store reward in history"]
    ZERO --> METRICS["calculate_metrics()"]
    STORE --> RETURN["Return reward"]
    METRICS --> RETURN
```

The reward is calculated after all portfolio updates but before returning from `step()`. When the episode terminates (`done=True`), the reward is set to 0 at the terminal state.

For creating custom reward functions, see [Reward Functions](#5.3).

Sources: [src/gym_trading_env/environments.py:17-18](), [src/gym_trading_env/environments.py:265-268]()

## Episode Termination

Episodes terminate under three conditions:

### Termination Conditions

| Condition | Variable | Trigger | Description |
|-----------|----------|---------|-------------|
| **Bankruptcy** | `done = True` | `portfolio_value <= 0` | Agent loses all capital |
| **Data Exhausted** | `truncated = True` | `self._idx >= len(df) - 1` | Reached end of dataset |
| **Duration Limit** | `truncated = True` | `self._step >= max_episode_duration - 1` | Exceeded maximum steps |

```python
# From step() method
if portfolio_value <= 0:
    done = True
if self._idx >= len(self.df) - 1:
    truncated = True
if isinstance(self.max_episode_duration, int) and \
   self._step >= self.max_episode_duration - 1:
    truncated = True
```

### Post-Termination Processing

When an episode ends (either `done` or `truncated`), the environment:
1. Calculates performance metrics via `calculate_metrics()` [src/gym_trading_env/environments.py:279-286]()
2. Logs results via `log()` [src/gym_trading_env/environments.py:289-294]()

Sources: [src/gym_trading_env/environments.py:244-272]()

## Performance Tracking

The environment automatically tracks and logs performance metrics at the end of each episode.

### Built-in Metrics

| Metric | Calculation | Description |
|--------|-------------|-------------|
| Market Return | `(close[-1] / close[0] - 1) * 100` | Passive buy-and-hold return |
| Portfolio Return | `(portfolio_value[-1] / portfolio_value[0] - 1) * 100` | Agent's portfolio return |

### Adding Custom Metrics

Use `add_metric()` to track additional performance indicators:

```python
# Example: Track maximum drawdown
def max_drawdown(history):
    portfolio_values = history["portfolio_valuation"]
    peak = np.maximum.accumulate(portfolio_values)
    drawdown = (portfolio_values - peak) / peak
    return f"{drawdown.min() * 100:.2f}%"

env.add_metric("Max Drawdown", max_drawdown)
```

For detailed information on metrics and logging, see [Performance Metrics](#5.4).

Sources: [src/gym_trading_env/environments.py:274-294]()

## State Tracking with History Object

The `History` object provides access to all historical state information during an episode.

### History Access Patterns

```python
# Access current state
current_value = history["portfolio_valuation", -1]

# Access previous state
previous_value = history["portfolio_valuation", -2]

# Access by step offset
value_5_steps_ago = history["portfolio_valuation", -5]

# Get all values for a metric
all_values = history["portfolio_valuation"]
```

### Available State Variables

| Variable | Type | Description |
|----------|------|-------------|
| `idx` | int | Current index in DataFrame |
| `step` | int | Step number in episode |
| `date` | datetime | Current timestamp |
| `position` | float | Target position |
| `real_position` | float | Actual position after price changes |
| `portfolio_valuation` | float | Total portfolio value |
| `portfolio_distribution` | dict | Asset distribution |
| `reward` | float | Reward received |
| `data_*` | various | All DataFrame info columns |

The `History` object is essential for:
- Calculating custom rewards
- Computing dynamic features
- Implementing custom metrics
- Analyzing episode performance

For detailed information on the History API, see [History Object](#8.4).

Sources: [src/gym_trading_env/environments.py:185-197](), [src/gym_trading_env/environments.py:253-264]()

## Integration with RL Frameworks

Gym-Trading-Env is compatible with any RL framework that supports the Gymnasium API.

### Framework Compatibility

```mermaid
graph TD
    ENV["TradingEnv /<br/>MultiDatasetTradingEnv<br/>(Gymnasium API)"]
    
    SB3["Stable-Baselines3<br/>PPO, A2C, DQN, SAC"]
    RLLIB["Ray RLlib<br/>Distributed Training"]
    CUSTOM["Custom Algorithms<br/>Direct gym API usage"]
    TORCH["PyTorch-based<br/>Implementations"]
    TF["TensorFlow-based<br/>Implementations"]
    
    SB3 --> ENV
    RLLIB --> ENV
    CUSTOM --> ENV
    TORCH --> ENV
    TF --> ENV
    
    ENV --> VECTOR["Vectorized Envs<br/>gym.vector.SyncVectorEnv"]
```

### Basic Training Examples

**Random Agent:**
```python
done, truncated = False, False
observation, info = env.reset()
while not done and not truncated:
    position_index = env.action_space.sample()  # Random action
    observation, reward, done, truncated, info = env.step(position_index)
```

**With Stable-Baselines3:**
```python
from stable_baselines3 import PPO

env = gym.make("TradingEnv", df=df, positions=[-1, 0, 1])
model = PPO("MlpPolicy", env, verbose=1)
model.learn(total_timesteps=10000)
```

**Vectorized Environments:**
```python
from gymnasium.vector import SyncVectorEnv

def make_env():
    return gym.make("TradingEnv", df=df)

vec_env = SyncVectorEnv([make_env for _ in range(4)])
# Train 4 environments in parallel
```

For framework-specific integration guides, see:
- [Stable-Baselines3](#12.1)
- [Ray RLlib](#12.2)
- [Custom RL Algorithms](#12.3)

For parallel training with vectorized environments, see [Vectorized Environments](#6.2).

Sources: [docs/source/rl_tutorial.rst:146-165]()

## Multi-Dataset Training

The `MultiDatasetTradingEnv` class extends `TradingEnv` to train across multiple datasets, improving generalization and preventing overfitting.

```mermaid
flowchart LR
    RESET["reset()"] --> CHECK["Episode Counter<br/>% switch_interval == 0?"]
    CHECK -->|Yes| SELECT["Select Least-Used<br/>Dataset"]
    CHECK -->|No| KEEP["Keep Current<br/>Dataset"]
    SELECT --> LOAD["Load & Preprocess<br/>DataFrame"]
    LOAD --> PARENT["Call TradingEnv.reset()"]
    KEEP --> PARENT
    PARENT --> RETURN["Return obs, info"]
```

**Key Features:**
- Automatically rotates between datasets
- Balances dataset usage to ensure uniform exploration
- Supports dataset-specific preprocessing functions
- Configurable switch intervals for performance

```python
env = gym.make("MultiDatasetTradingEnv",
    dataset_dir="data/*.pkl",  # Glob pattern for datasets
    preprocess=preprocess_function,  # Applied to each dataset
    episodes_between_dataset_switch=1  # Switch every N episodes
)
```

For comprehensive multi-dataset training guidance, see [Multi-Dataset Training](#6.1).

Sources: [src/gym_trading_env/environments.py:309-401]()

## Complete Training Example

```python
import gymnasium as gym
import gym_trading_env
import pandas as pd
import numpy as np

# 1. Load and prepare data
df = pd.read_pickle("data/BTC_USD.pkl")

# 2. Engineer features
df["feature_close"] = df["close"].pct_change()
df["feature_volume"] = df["volume"] / df["volume"].rolling(24).max()
df.dropna(inplace=True)

# 3. Create environment
env = gym.make("TradingEnv",
    name="BTCUSD",
    df=df,
    positions=[-1, 0, 1],
    trading_fees=0.01/100,
    borrow_interest_rate=0.0003/100,
    portfolio_initial_value=1000,
    max_episode_duration=252  # One year of trading days
)

# 4. Add custom metric
def sharpe_ratio(history):
    returns = np.diff(history["portfolio_valuation"]) / history["portfolio_valuation"][:-1]
    return f"{returns.mean() / returns.std() * np.sqrt(252):.2f}"

env.add_metric("Sharpe Ratio", sharpe_ratio)

# 5. Train agent (example with random policy)
num_episodes = 100
for episode in range(num_episodes):
    observation, info = env.reset()
    done, truncated = False, False
    
    while not done and not truncated:
        action = env.action_space.sample()
        observation, reward, done, truncated, info = env.step(action)
    
    # Results automatically logged at episode end
    # Output: Market Return: X% | Portfolio Return: Y% | Sharpe Ratio: Z

# 6. Save episode for visualization
env.save_for_render(dir="render_logs")
```

Sources: [docs/source/rl_tutorial.rst:1-170](), [src/gym_trading_env/environments.py:26-308]()

---

