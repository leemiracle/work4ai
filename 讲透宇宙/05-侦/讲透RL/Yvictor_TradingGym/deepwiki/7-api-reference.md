<!-- source: DeepWiki mcp.deepwiki.com · repo Yvictor/TradingGym · page 7 API Reference · fetched 2026-12-07 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trading_env/__init__.py](trading_env/__init__.py)
- [trading_env/envs/training_v1.py](trading_env/envs/training_v1.py)

</details>



This document provides complete API documentation for all public functions, classes, and methods in TradingGym. This reference covers the factory functions for creating environments and the core trading environment interface that implements the standard reinforcement learning environment protocol.

For getting started guides and examples, see [Getting Started](#2). For detailed explanations of environment behavior and concepts, see [Core Trading Environment](#3).

## Factory Functions

### trading_env.make()

Creates and returns a trading environment instance based on the specified environment ID and configuration parameters.

```python
def make(env_id, obs_data_len, step_len, df, fee, 
         deal_col_name='price', feature_names=['price', 'volume'], 
         *args, **kwargs)
```

**Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `env_id` | str | Yes | - | Environment identifier (e.g., 'training_v1', 'backtest_v1') |
| `obs_data_len` | int | Yes | - | Length of observation window in timesteps |
| `step_len` | int | Yes | - | Number of timesteps to advance on each step |
| `df` | pandas.DataFrame | Yes | - | Market data with required columns |
| `fee` | float | Yes | - | Transaction fee per trade |
| `deal_col_name` | str | No | 'price' | Column name for calculating rewards |
| `feature_names` | list[str] | No | ['price', 'volume'] | List of column names to use as features |
| `max_position` | int | No | 5 | Maximum position size (long or short) |
| `return_transaction` | bool | No | True | Whether to include transaction details in observations |
| `fluc_div` | float | No | 100.0 | Scaling factor for fluctuation rewards |
| `gameover_limit` | int | No | 5 | Limit for gameover conditions |

**Returns:**
- `trading_env`: Configured trading environment instance

**Raises:**
- `AssertionError`: If `env_id` is not available, or required DataFrame columns are missing

**Data Requirements:**
The DataFrame `df` must contain:
- `serial_number`: Integer column identifying trading days (resets to 0 each day)
- Column specified by `deal_col_name`: Price data for reward calculation
- All columns listed in `feature_names`: Feature data for observations

```mermaid
graph TD
    MAKE["make()"] --> VALIDATE["Validate Parameters"]
    VALIDATE --> CHECK_ENV["Check env_id in available_envs()"]
    VALIDATE --> CHECK_COLS["Check DataFrame columns"]
    CHECK_ENV --> GET_CLASS["Get environment class"]
    CHECK_COLS --> GET_CLASS
    GET_CLASS --> INSTANTIATE["Instantiate trading_env"]
    INSTANTIATE --> RETURN["Return environment"]
    
    CHECK_ENV --> ERROR1["AssertionError: Invalid env_id"]
    CHECK_COLS --> ERROR2["AssertionError: Missing columns"]
```

**Example:**
```python
import pandas as pd
import trading_env

# Load data with required columns
df = pd.read_csv('market_data.csv')

# Create training environment
env = trading_env.make(
    env_id='training_v1',
    obs_data_len=60,
    step_len=1,
    df=df,
    fee=0.01,
    max_position=3
)
```

Sources: [trading_env/__init__.py:8-26]()

### trading_env.available_envs()

Returns a list of available environment identifiers that can be used with `make()`.

```python
def available_envs()
```

**Returns:**
- `list[str]`: List of available environment IDs

**Example:**
```python
import trading_env

envs = trading_env.available_envs()
print(envs)  # ['training_v0', 'training_v1', 'backtest_v0', 'backtest_v1']
```

Sources: [trading_env/__init__.py:3-6]()

## Trading Environment Interface

### trading_env Class

The core trading environment class that implements the standard reinforcement learning environment interface. All environment versions follow this interface pattern.

```mermaid
graph TD
    INIT["__init__()"] --> RESET["reset()"]
    RESET --> STEP["step(action)"]
    STEP --> DONE{Episode Done?}
    DONE -->|No| STEP
    DONE -->|Yes| RESET
    STEP --> RENDER["render()"]
    
    subgraph "Internal State"
        POSITION["position tracking"]
        REWARDS["reward calculation"] 
        TRANSACTIONS["transaction recording"]
    end
    
    STEP --> POSITION
    STEP --> REWARDS
    STEP --> TRANSACTIONS
```

Sources: [trading_env/envs/training_v1.py:12-67]()

### \_\_init\_\_()

Initializes a new trading environment instance with specified configuration.

```python
def __init__(self, env_id, obs_data_len, step_len, df, fee, 
             max_position=5, deal_col_name='price', 
             feature_names=['price', 'volume'], 
             return_transaction=True, fluc_div=100.0, 
             gameover_limit=5, *args, **kwargs)
```

**Key Instance Variables:**
- `action_space`: Integer (3) - Number of available actions
- `action_describe`: Dict mapping actions to descriptions (0:'do nothing', 1:'long', 2:'short')
- `observation_space`: numpy.ndarray - Shape of observation space
- `using_feature`: List of feature column names
- `max_position`: Maximum position size in either direction

Sources: [trading_env/envs/training_v1.py:13-66]()

### reset()

Resets the environment to initial state and returns the first observation.

```python
def reset()
```

**Returns:**
- `numpy.ndarray`: Initial observation array

**Behavior:**
1. Randomly selects a trading day segment from the data
2. Initializes all position and reward tracking arrays to zero
3. Sets up observation window at the beginning of the selected segment
4. Returns concatenated observation features based on `return_transaction` setting

**Observation Structure:**
When `return_transaction=True`, observations include:
- Market features (specified by `feature_names`)
- Current position
- Position variation
- Position entry/cover status
- Current price
- Average price
- Fluctuation rewards
- Realized rewards
- Total rewards

```mermaid
graph TD
    RESET["reset()"] --> SELECT["_random_choice_section()"]
    SELECT --> INIT_ARRAYS["Initialize tracking arrays"]
    INIT_ARRAYS --> ZERO_POS["Set positions to zero"]
    ZERO_POS --> CALC_OBS["Calculate initial observations"]
    CALC_OBS --> CONCAT{return_transaction?}
    CONCAT -->|True| FULL_OBS["Concatenate all features"]
    CONCAT -->|False| BASIC_OBS["Return basic features only"]
    FULL_OBS --> RETURN_OBS["Return observation"]
    BASIC_OBS --> RETURN_OBS
```

Sources: [trading_env/envs/training_v1.py:78-126]()

### step()

Executes one step in the environment using the provided action.

```python
def step(action)
```

**Parameters:**
- `action` (int): Action to take (0=hold, 1=long/buy, 2=short/sell)

**Returns:**
- `tuple`: (observation, reward, done, info)
  - `observation` (numpy.ndarray): Next state observation
  - `reward` (float): Sum of rewards for the current step
  - `done` (bool): Whether the episode has ended
  - `info` (pandas.DataFrame or None): Transaction details if episode ended

**Action Processing Logic:**

| Current Position | Action | Result |
|------------------|--------|--------|
| 0 (neutral) | 1 (long) | Open long position |
| 0 (neutral) | 2 (short) | Open short position |
| > 0 (long) | 1 (long) | Increase long position (if under max) |
| > 0 (long) | 2 (short) | Close long position |
| < 0 (short) | 1 (long) | Close short position |
| < 0 (short) | 2 (short) | Increase short position (if under max) |
| Any | 0 (hold) | Maintain current position |

**Episode Termination:**
Episode ends when there are insufficient timesteps remaining for the next observation window. At termination, all positions are automatically closed and final transaction details are recorded.

```mermaid
graph TD
    STEP_START["step(action)"] --> UPDATE_OBS["Update observations"]
    UPDATE_OBS --> CHECK_DONE{Sufficient data remaining?}
    CHECK_DONE -->|No| FORCE_CLOSE["Close all positions"]
    CHECK_DONE -->|Yes| PROCESS_ACTION["Process action"]
    
    PROCESS_ACTION --> ACTION_TYPE{Action type}
    ACTION_TYPE -->|0| HOLD["_stayon()"]
    ACTION_TYPE -->|1| LONG_LOGIC["Long logic"]
    ACTION_TYPE -->|2| SHORT_LOGIC["Short logic"]
    
    LONG_LOGIC --> CUR_POS{Current position}
    CUR_POS -->|0| OPEN_LONG["_long() - open"]
    CUR_POS -->|>0| INC_LONG["_long() - increase"]
    CUR_POS -->|<0| COVER_SHORT["_short_cover()"]
    
    SHORT_LOGIC --> CUR_POS2{Current position}
    CUR_POS2 -->|0| OPEN_SHORT["_short() - open"]
    CUR_POS2 -->|<0| INC_SHORT["_short() - increase"]
    CUR_POS2 -->|>0| COVER_LONG["_long_cover()"]
    
    HOLD --> CALC_REWARD["Calculate rewards"]
    OPEN_LONG --> CALC_REWARD
    INC_LONG --> CALC_REWARD
    COVER_SHORT --> CALC_REWARD
    OPEN_SHORT --> CALC_REWARD
    INC_SHORT --> CALC_REWARD
    COVER_LONG --> CALC_REWARD
    FORCE_CLOSE --> CALC_REWARD
    
    CALC_REWARD --> RETURN_STEP["Return (obs, reward, done, info)"]
```

Sources: [trading_env/envs/training_v1.py:177-271]()

### render()

Visualizes the current trading state using matplotlib.

```python
def render(save=False)
```

**Parameters:**
- `save` (bool): Whether to save the plot as PNG file

**Visualization Components:**
1. **Price Chart**: Main candlestick/line plot of market prices
2. **Observation Window**: Highlighted rectangle showing current observation range
3. **Position Tracking**: Area plots showing long/short positions over time
4. **Reward Visualization**: Cumulative reward progression
5. **Trade Markers**: Scatter points indicating buy/sell transactions
6. **Feature Plots**: Additional subplot showing feature data

**Display Setup:**
- Uses dark background matplotlib style
- Three subplots: main price chart, position/rewards, features
- Interactive display with real-time updates during training
- Optional PNG export to 'fig/' directory

```mermaid
graph TD
    RENDER["render(save)"] --> FIRST_CALL{First render call?}
    FIRST_CALL -->|Yes| SETUP_PLOT["Setup matplotlib figures"]
    FIRST_CALL -->|No| UPDATE_PLOT["Remove previous plots"]
    
    SETUP_PLOT --> DARK_STYLE["Set dark_background style"]
    DARK_STYLE --> CREATE_SUBPLOTS["Create 3 subplots"]
    CREATE_SUBPLOTS --> PLOT_COMPONENTS["_plot_trading()"]
    
    UPDATE_PLOT --> REMOVE_OLD["Remove old plot elements"]
    REMOVE_OLD --> PLOT_COMPONENTS
    
    PLOT_COMPONENTS --> PRICE_PLOT["Plot price line"]
    PLOT_COMPONENTS --> POSITION_PLOT["Plot positions"]
    PLOT_COMPONENTS --> REWARD_PLOT["Plot rewards"]
    PLOT_COMPONENTS --> TRADE_MARKERS["Plot trade markers"]
    PLOT_COMPONENTS --> OBSERVATION_BOX["Highlight observation window"]
    
    PRICE_PLOT --> SAVE_CHECK{save parameter?}
    POSITION_PLOT --> SAVE_CHECK
    REWARD_PLOT --> SAVE_CHECK
    TRADE_MARKERS --> SAVE_CHECK
    OBSERVATION_BOX --> SAVE_CHECK
    
    SAVE_CHECK -->|True| SAVE_PNG["Save to fig/ directory"]
    SAVE_CHECK -->|False| DISPLAY["Show interactive plot"]
    
    SAVE_PNG --> DISPLAY
```

Sources: [trading_env/envs/training_v1.py:333-381]()

## Internal Methods

The trading environment includes several internal methods that handle position management and reward calculation. These are not part of the public API but are important for understanding environment behavior.

### Position Management

- `_long()`: Opens or increases long positions
- `_short()`: Opens or increases short positions  
- `_long_cover()`: Closes long positions
- `_short_cover()`: Closes short positions
- `_stayon()`: Maintains current position without changes

### Visualization Helpers

- `_plot_trading()`: Creates all plot components for rendering
- `_gen_trade_color()`: Generates colors for trade markers based on trade type
- `_random_choice_section()`: Randomly selects a trading day segment for episodes

Sources: [trading_env/envs/training_v1.py:68-77](), [trading_env/envs/training_v1.py:129-176](), [trading_env/envs/training_v1.py:273-331]()

## Usage Patterns

```mermaid
sequenceDiagram
    participant "User Code" as User
    participant "trading_env.make" as Factory
    participant "Environment" as Env
    
    User->>Factory: make(env_id, params...)
    Factory->>Env: __init__(params...)
    Factory-->>User: env instance
    
    User->>Env: reset()
    Env-->>User: initial_observation
    
    loop "Training Episode"
        User->>Env: step(action)
        Env->>Env: Process action & update state
        Env-->>User: (obs, reward, done, info)
        
        opt "Visualization"
            User->>Env: render()
        end
        
        alt "Episode continues"
            Note over User,Env: Continue loop
        else "Episode done"
            User->>Env: reset()
            Env-->>User: new_initial_observation
        end
    end
```

Sources: [trading_env/__init__.py:8-26](), [trading_env/envs/training_v1.py:78-271]()

---

