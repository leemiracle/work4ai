<!-- source: DeepWiki mcp.deepwiki.com · repo Yvictor/TradingGym · page 8 Examples and Use Cases · fetched 2026-12-07 -->

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [trading_env/test/__main__.py](trading_env/test/__main__.py)

</details>



This page provides practical examples demonstrating how to use TradingGym for different trading scenarios. It covers basic training setups, backtesting workflows, rule-based agents, and advanced integration patterns. For installation and setup details, see [Getting Started](#2). For detailed API documentation, see [API Reference](#7).

## Basic Training Environment

The most common use case involves creating a training environment for reinforcement learning agents. This example shows the fundamental workflow using the `training_v1` environment.

### Simple Random Agent Training

```mermaid
flowchart TD
    DATA["`Market Data DataFrame
    (CSV/HDF5 source)`"] --> MAKE["`trading_env.make()
    env_id='training_v1'`"]
    MAKE --> ENV["`Training Environment
    Instance`"]
    ENV --> RESET["`env.reset()
    Initialize episode`"]
    RESET --> LOOP{"`Training Loop
    Until done=True`"}
    LOOP --> ACTION["`Generate Action
    0=hold, 1=buy, 2=sell`"]
    ACTION --> STEP["`env.step(action)
    Returns obs, reward, done, info`"]
    STEP --> RENDER["`env.render()
    Optional visualization`"]
    RENDER --> LOOP
    STEP --> DONE["`Episode Complete
    Extract transaction_details`"]
```

The basic training pattern follows the standard reinforcement learning interface:

**Environment Creation:**
- Load market data into a pandas DataFrame
- Call `trading_env.make()` with training parameters
- Specify observation window, features, and trading constraints

**Training Loop:**
- Reset environment to start new episode
- Generate actions (0=hold, 1=buy, 2=sell) 
- Execute actions using `env.step()`
- Process rewards and observations
- Render trading visualization (optional)

**Key Parameters:**
- `obs_data_len`: Length of observation window (e.g., 256 ticks)
- `step_len`: Number of ticks to advance per step (e.g., 128)
- `feature_names`: List of columns to include in observations
- `max_position`: Maximum position size allowed
- `fee`: Transaction cost per trade

Sources: [README.md:17-46](), [trading_env/test/__main__.py:9-28]()

## Backtesting Environment

Backtesting environments enable systematic evaluation of trading strategies across historical data segments. Unlike training environments, backtesting processes data in sequential chunks representing trading days.

### Backtesting Workflow

```mermaid
sequenceDiagram
    participant User
    participant Factory as "trading_env.make"
    participant BacktestEnv as "backtest_v1"
    participant Agent as "Custom Agent"
    
    User->>Factory: "make(env_id='backtest_v1', ...)"
    Factory->>BacktestEnv: "Create backtest environment"
    Factory-->>User: "Return env instance"
    
    loop "Until env.backtest_done"
        User->>BacktestEnv: "env.backtest()"
        BacktestEnv-->>User: "segment_state"
        
        loop "Process segment until done"
            User->>Agent: "choice_action(state)"
            Agent-->>User: "action (0/1/2)"
            User->>BacktestEnv: "env.step(action)"
            BacktestEnv-->>User: "(state, reward, done, info)"
            
            alt "Episode done"
                User->>User: "transactions.append(info)"
            end
        end
    end
    
    User->>User: "pd.concat(transactions)"
```

**Agent Implementation Pattern:**
The backtesting workflow requires a custom agent class with a `choice_action()` method:

```python
class YourAgent:
    def __init__(self):
        # Initialize model, parameters, etc.
        pass
    
    def choice_action(self, state):
        # Implement trading logic
        # Return 0 (hold), 1 (buy), or 2 (sell)
        return action
```

**Transaction Recording:**
Backtesting automatically collects detailed transaction records including:
- Timestamp and step number
- Transaction type (buy/sell, new/cover)
- Price, volume, and position changes
- Reward calculations (fluctuating and realized)
- Position tracking metrics

Sources: [README.md:82-122]()

## Rule-Based Agent Example

Rule-based agents implement deterministic trading strategies using technical indicators. This example demonstrates a moving average crossover strategy.

### Moving Average Crossover Strategy

```mermaid
flowchart TD
    STATE["`Observation State
    [Price, MA] features`"] --> CHECK{"`Compare MA Values
    state[-1] vs state[-2]`"}
    
    CHECK --> CROSSOVER{"`Price > MA?
    (Current vs Previous)`"}
    CHECK --> CROSSUNDER{"`Price < MA?
    (Current vs Previous)`"}
    CHECK --> NOCHANGE["`No Signal
    Return action=0`"]
    
    CROSSOVER --> BUY["`Generate Buy Signal
    Return action=1`"]
    CROSSUNDER --> SELL["`Generate Sell Signal
    Return action=2`"]
    
    BUY --> EXECUTE["`env.step(action)
    Execute trade`"]
    SELL --> EXECUTE
    NOCHANGE --> EXECUTE
```

**Implementation Pattern:**
```python
class MaAgent:
    def choice_action(self, state):
        # Crossover: price moves above MA
        if state[-1][0] > state[-1][1] and state[-2][0] <= state[-2][1]:
            return 1  # Buy
        # Crossunder: price moves below MA  
        elif state[-1][0] < state[-1][1] and state[-2][0] >= state[-2][1]:
            return 2  # Sell
        else:
            return 0  # Hold
```

**Environment Configuration:**
Rule-based strategies typically use shorter observation windows and single-step advances for precise signal detection:

- `obs_data_len=10`: Short window for indicator calculation
- `step_len=1`: Single-tick advancement for signal precision
- `feature_names=['Price', 'MA']`: Minimal feature set

Sources: [README.md:312-331]()

## Advanced Use Cases

### Multi-Feature Technical Analysis

For complex technical analysis, configure environments with comprehensive feature sets:

**Feature Configuration Examples:**
- Price data: `['Price', 'Volume']`
- Order book: `['Ask_price', 'Bid_price', 'Ask_deal_vol', 'Bid_deal_vol']`
- Market microstructure: `['Bid/Ask_deal', 'Updown']`
- Technical indicators: Custom calculated columns

### Performance Optimization

**Training Optimization:**
- Use longer `step_len` values (e.g., 128) for faster training
- Reduce rendering frequency during batch training
- Configure appropriate `obs_data_len` based on strategy requirements

**Memory Management:**
- Process large datasets in segments using backtesting mode
- Limit observation window size for memory efficiency
- Use appropriate data types in DataFrame preprocessing

### Integration Patterns

```mermaid
graph TB
    subgraph "Data Pipeline"
        SOURCE["`Data Sources
        CSV/HDF5/Real-time`"] --> PREPROCESS["`Data Preprocessing
        Feature engineering`"]
        PREPROCESS --> VALIDATE["`Data Validation
        Required columns`"]
    end
    
    subgraph "Environment Layer"
        VALIDATE --> FACTORY["`trading_env.make()
        Environment factory`"]
        FACTORY --> TRAIN["`training_v1
        RL training`"]
        FACTORY --> BACKTEST["`backtest_v1
        Strategy evaluation`"]
    end
    
    subgraph "Agent Layer"
        TRAIN --> RLAGENT["`RL Agent
        Neural networks`"]
        BACKTEST --> RULEAGENT["`Rule Agent
        Technical analysis`"]
        BACKTEST --> HYBRIDAGENT["`Hybrid Agent
        Combined approaches`"]
    end
    
    subgraph "Analysis Layer"
        RLAGENT --> METRICS["`Performance Metrics
        Sharpe, returns, etc.`"]
        RULEAGENT --> METRICS
        HYBRIDAGENT --> METRICS
        METRICS --> VISUALIZATION["`Results Visualization
        matplotlib plots`"]
    end
```

**Common Integration Patterns:**

1. **Pipeline Integration:** Chain data preprocessing, training, and evaluation
2. **A/B Testing:** Compare multiple agents using identical backtesting setups
3. **Parameter Sweeping:** Test different environment configurations systematically
4. **Cross-Validation:** Use temporal splits for robust strategy validation

### Error Handling and Debugging

**Common Issues:**
- Data format validation: Ensure required columns exist
- Position limits: Monitor `max_position` constraints
- Feature alignment: Verify `feature_names` match DataFrame columns
- Episode termination: Handle `done=True` conditions properly

**Debugging Tools:**
- Use `env.render()` for visual inspection
- Examine `env.transaction_details` for trade analysis
- Monitor reward components (fluctuating vs realized)
- Validate data ranges and distributions

Sources: [README.md:17-337](), [trading_env/test/__main__.py:1-28]()

---

