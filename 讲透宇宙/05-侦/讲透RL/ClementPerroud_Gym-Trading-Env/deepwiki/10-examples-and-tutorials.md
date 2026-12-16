<!-- source: DeepWiki mcp.deepwiki.com · repo ClementPerroud/Gym-Trading-Env · page 10 Examples and Tutorials · fetched 2026-11-13 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/example_environnement.py](examples/example_environnement.py)
- [examples/example_multi_environnement.py](examples/example_multi_environnement.py)

</details>



This page provides an overview of the working code examples included in the Gym-Trading-Env repository. These examples demonstrate practical implementation patterns for common use cases, from basic single-dataset trading environments to advanced multi-dataset training workflows.

**Scope**: This page covers the structure, patterns, and execution flow of the example scripts. For detailed explanations of specific components used in these examples, see:
- Environment configuration: [Environment Configuration](#5.1)
- Multi-dataset training concepts: [Multi-Dataset Training](#6.1)
- Vectorized environments: [Vectorized Environments](#6.2)
- Rendering saved episodes: [Renderer System](#7.1)

For step-by-step walkthroughs of individual examples, see pages [10.1](#10.1), [10.2](#10.2), and [10.3](#10.3).

## Available Examples

The repository includes three primary example scripts that demonstrate progressively advanced usage patterns:

| Example File | Purpose | Key Features Demonstrated |
|--------------|---------|---------------------------|
| `example_environnement.py` | Single-dataset trading | Basic environment setup, custom rewards, metrics, random agent |
| `example_multi_environnement.py` | Multi-dataset training | Dataset rotation, preprocessing functions, overfitting prevention |
| `example_vectorized_environnement.py` | Parallel execution | Multiple environments running in parallel for faster training |

All examples are located in the `examples/` directory and follow a consistent structure that makes them easy to understand and adapt.

**Sources**: [examples/example_environnement.py:1-56](), [examples/example_multi_environnement.py:1-52]()

## Example Architecture and Workflow

The following diagram illustrates how the example scripts interact with core library components:

```mermaid
flowchart TB
    subgraph "Example Script"
        IMPORT["Import Libraries<br/>pandas, numpy, gym"]
        LOAD["Load/Download Data<br/>pd.read_csv() or dataset_dir"]
        PREPROCESS["Feature Engineering<br/>feature_* columns"]
        CREATE["Create Environment<br/>gym.make()"]
        CONFIG["Configure Parameters<br/>positions, fees, rewards"]
        LOOP["Execution Loop<br/>reset() → step()"]
        SAVE["Save Episode<br/>env.save_for_render()"]
    end
    
    subgraph "Gym-Trading-Env Core"
        TRADINGENV["TradingEnv"]
        MULTIENV["MultiDatasetTradingEnv"]
        HISTORY["History Object"]
        PORTFOLIO["Portfolio Object"]
    end
    
    subgraph "Data Files"
        CSV["CSV Files<br/>BTC_USD-Hourly.csv"]
        PKL["Pickle Files<br/>*.pkl"]
    end
    
    IMPORT --> LOAD
    LOAD --> CSV
    LOAD --> PKL
    LOAD --> PREPROCESS
    PREPROCESS --> CREATE
    CREATE --> CONFIG
    CONFIG --> TRADINGENV
    CONFIG --> MULTIENV
    TRADINGENV --> LOOP
    MULTIENV --> LOOP
    LOOP --> HISTORY
    LOOP --> PORTFOLIO
    LOOP --> SAVE
```

**Diagram**: Example Script Execution Flow

This workflow is consistent across all examples, with variations in the data loading and environment selection steps.

**Sources**: [examples/example_environnement.py:1-56](), [examples/example_multi_environnement.py:1-52]()

## Code Entity Mapping

The following diagram maps high-level concepts to specific code entities used in the examples:

```mermaid
graph TB
    subgraph "Natural Language Concepts"
        DATA_CONCEPT["Market Data"]
        FEATURES_CONCEPT["Technical Features"]
        ENV_CONCEPT["Trading Environment"]
        REWARD_CONCEPT["Reward Function"]
        METRICS_CONCEPT["Performance Metrics"]
        AGENT_CONCEPT["Trading Agent"]
    end
    
    subgraph "Code Entities"
        DF["pd.DataFrame<br/>with OHLCV columns"]
        FEATURE_COLS["Columns containing<br/>'feature' keyword"]
        GYM_MAKE["gym.make()<br/>'TradingEnv' or<br/>'MultiDatasetTradingEnv'"]
        REWARD_FUNC["reward_function()<br/>def reward_function(history)"]
        ADD_METRIC["env.add_metric()<br/>lambda history: ..."]
        ACTION_SPACE["env.action_space.sample()<br/>or custom action"]
    end
    
    subgraph "Parameters"
        POSITIONS["positions parameter<br/>[-1, -0.5, 0, 0.5, 1, ...]"]
        FEES["trading_fees parameter<br/>0.01/100"]
        INTEREST["borrow_interest_rate<br/>0.0003/100"]
        INITIAL["portfolio_initial_value<br/>1000"]
        WINDOWS["windows parameter<br/>5"]
    end
    
    DATA_CONCEPT --> DF
    FEATURES_CONCEPT --> FEATURE_COLS
    ENV_CONCEPT --> GYM_MAKE
    REWARD_CONCEPT --> REWARD_FUNC
    METRICS_CONCEPT --> ADD_METRIC
    AGENT_CONCEPT --> ACTION_SPACE
    
    GYM_MAKE --> POSITIONS
    GYM_MAKE --> FEES
    GYM_MAKE --> INTEREST
    GYM_MAKE --> INITIAL
    GYM_MAKE --> WINDOWS
```

**Diagram**: Mapping Concepts to Code Entities

**Sources**: [examples/example_environnement.py:11-43](), [examples/example_multi_environnement.py:13-41]()

## Common Code Patterns

### Data Loading and Preparation

The examples demonstrate two primary data loading patterns:

**Pattern 1: Direct CSV Loading** (used in single-environment example)
```
df = pd.read_csv("examples/data/BTC_USD-Hourly.csv", ...)
df.sort_index(inplace=True)
df.dropna(inplace=True)
df.drop_duplicates(inplace=True)
```

Reference: [examples/example_environnement.py:11-14]()

**Pattern 2: Pickle File Wildcards** (used in multi-environment example)
```
dataset_dir='./examples/data/*.pkl'
```

Reference: [examples/example_multi_environnement.py:29]()

### Feature Engineering Convention

All examples follow a strict naming convention: feature columns must contain the keyword `"feature"`:

```
df["feature_close"] = df["close"].pct_change()
df["feature_open"] = df["open"]/df["close"]
df["feature_high"] = df["high"]/df["close"]
df["feature_low"] = df["low"]/df["close"]
df["feature_volume"] = df["volume"] / df["volume"].rolling(7*24).max()
```

This convention is enforced by the environment and allows automatic detection of observation features.

**Sources**: [examples/example_environnement.py:16-23](), [examples/example_multi_environnement.py:13-20]()

### Custom Reward Functions

Both examples implement identical logarithmic return reward functions:

```python
def reward_function(history):
    return np.log(history["portfolio_valuation", -1] / history["portfolio_valuation", -2])
```

The `history` object provides array-like access using `[key, index]` syntax, where negative indices refer to recent timesteps.

**Sources**: [examples/example_environnement.py:27-28](), [examples/example_multi_environnement.py:23-24]()

### Environment Creation

The following table shows the common parameters used across examples:

| Parameter | Single Env Value | Multi Env Value | Purpose |
|-----------|------------------|-----------------|---------|
| `name` | `"BTCUSD"` | Not used | Environment identifier |
| `df` | DataFrame object | Not used | Single dataset source |
| `dataset_dir` | Not used | `'./examples/data/*.pkl'` | Multi-dataset source |
| `preprocess` | Not used | Function | Preprocessing function for datasets |
| `windows` | `5` | `5` | Observation window size |
| `positions` | `[-1, -0.5, 0, 0.5, 1, 1.5, 2]` | Same | Discrete position space |
| `initial_position` | `'random'` | `0` | Starting position |
| `trading_fees` | `0.01/100` | `0.01/100` | 0.01% per trade |
| `borrow_interest_rate` | `0.0003/100` | `0.0003/100` | Borrowing cost per timestep |
| `portfolio_initial_value` | `1000` | `1000` | Initial portfolio value in FIAT |
| `max_episode_duration` | `500` | `500` | Maximum steps per episode |
| `episodes_between_dataset_switch` | Not used | `10` | Dataset rotation frequency |

**Sources**: [examples/example_environnement.py:30-43](), [examples/example_multi_environnement.py:27-41]()

### Adding Custom Metrics

The single environment example demonstrates adding custom metrics using `env.add_metric()`:

```python
env.add_metric('Position Changes', lambda history : np.sum(np.diff(history['position']) != 0))
env.add_metric('Episode Lenght', lambda history : len(history['position']))
```

Metrics are calculated from the `history` object and logged during episode execution.

**Sources**: [examples/example_environnement.py:45-46]()

## Execution Patterns

The following diagram shows the two main execution patterns used in the examples:

```mermaid
flowchart LR
    subgraph "Single Episode Pattern<br/>(example_environnement.py)"
        RESET1["observation, info = env.reset()"]
        LOOP1["while not done and not truncated:"]
        STEP1["env.step(action)"]
        
        RESET1 --> LOOP1
        LOOP1 --> STEP1
        STEP1 --> LOOP1
    end
    
    subgraph "Continuous Training Pattern<br/>(example_multi_environnement.py)"
        OUTER["while True:"]
        RESET2["observation, info = env.reset()"]
        INNER["while not truncated:"]
        STEP2["env.step(action)"]
        
        OUTER --> RESET2
        RESET2 --> INNER
        INNER --> STEP2
        STEP2 --> INNER
        INNER --> OUTER
    end
```

**Diagram**: Episode Execution Patterns

**Pattern 1 (Single Episode)**: Executes one episode then terminates. Suitable for testing and debugging.

Reference: [examples/example_environnement.py:48-54]()

**Pattern 2 (Continuous Training)**: Continuously resets and runs episodes. Suitable for long training runs with dataset rotation.

Reference: [examples/example_multi_environnement.py:44-49]()

**Sources**: [examples/example_environnement.py:48-54](), [examples/example_multi_environnement.py:44-49]()

## Action Selection

The examples demonstrate random action selection using the Gymnasium API:

```python
action = env.action_space.sample()
```

This is suitable for testing the environment. In practice, this would be replaced with:
- RL agent policy: `action = agent.predict(observation)`
- Manual input: `action = int(input("Action: "))`
- Custom algorithm: custom decision logic

**Sources**: [examples/example_environnement.py:52](), [examples/example_multi_environnement.py:48]()

## Rendering Episodes

Both examples include commented-out rendering functionality:

```python
# env.save_for_render()
```

When uncommented, this saves episode data to a `.pkl` file that can be visualized using the `Renderer` system. The rendering is decoupled from training to avoid performance overhead.

**Sources**: [examples/example_environnement.py:56](), [examples/example_multi_environnement.py:52]()

## Running the Examples

### Prerequisites

Before running the examples, ensure the following:

1. **Install the library**: `pip install gym-trading-env`
2. **Prepare data**:
   - For single environment: CSV data at `examples/data/BTC_USD-Hourly.csv`
   - For multi-environment: PKL files at `examples/data/*.pkl` (use `example_download.py` script)

### Execution Command

From the repository root:

```bash
# Single environment
python examples/example_environnement.py

# Multi-environment
python examples/example_multi_environnement.py
```

### Expected Output

The examples print observations and info dictionaries during execution:

- **Observations**: NumPy arrays containing feature values from the observation window
- **Info dictionaries**: Episode metrics, portfolio state, and custom metric values
- **Printed at each step**: Observation array showing the current market state

**Sources**: [examples/example_environnement.py:50-54](), [examples/example_multi_environnement.py:44-49]()

## Integration with RL Frameworks

While the examples use random action selection, they demonstrate the standard Gymnasium interface that works with any RL framework:

```
observation, info = env.reset()
action = <policy decision>  # Replace with RL agent
observation, reward, done, truncated, info = env.step(action)
```

For framework-specific integration examples, see:
- Stable-Baselines3: [Stable-Baselines3](#12.1)
- Ray RLlib: [Ray RLlib](#12.2)
- Custom algorithms: [Custom RL Algorithms](#12.3)

**Sources**: [examples/example_environnement.py:48-54](), [examples/example_multi_environnement.py:44-49]()

## Summary

The example scripts demonstrate:

1. **Data Management**: CSV loading with preprocessing, or wildcard PKL file loading
2. **Feature Engineering**: Convention-based feature naming with `"feature"` keyword
3. **Environment Configuration**: Comprehensive parameter setup for trading simulation
4. **Custom Components**: Reward functions and metrics using the `history` object
5. **Execution Patterns**: Single episode testing and continuous training loops
6. **Framework Compatibility**: Standard Gymnasium API for RL framework integration

These patterns provide templates that can be adapted for custom trading environments and strategies.

**Sources**: [examples/example_environnement.py:1-56](), [examples/example_multi_environnement.py:1-52]()

---

