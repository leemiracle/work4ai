<!-- source: DeepWiki mcp.deepwiki.com · repo Albert-Z-Guo/Deep-Reinforcement-Stock-Trading · page 4 Training System · fetched 2026-11-13 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train.py](train.py)

</details>



## Purpose and Scope

The training system is the core component responsible for training reinforcement learning agents to make stock trading decisions. It orchestrates the complete training pipeline from data loading and state generation to model optimization and performance evaluation. The system supports multiple RL algorithms (DQN, DDPG, DDQN) through a unified command-line interface and provides comprehensive logging, monitoring, and model persistence capabilities.

For information about evaluating trained models, see [Evaluation System](#5). For details about the specific RL agent implementations, see [Reinforcement Learning Agents](#3.1).

## Command-Line Interface

The training system is invoked through [train.py:1-148]() which provides a comprehensive argument parser for configuring training parameters.

### Training Parameters

| Parameter | Default | Type | Description |
|-----------|---------|------|-------------|
| `model_name` | `DQN` | string | RL algorithm to use (`DQN`, `DDPG`, `DDQN`) |
| `stock_name` | `^GSPC_2010-2015` | string | Stock dataset for training |
| `window_size` | `10` | int | Number of days for price history observation |
| `num_episode` | `10` | int | Number of training episodes |
| `initial_balance` | `50000` | int | Starting portfolio balance |

### Usage Examples

```bash
# Train DQN agent on S&P 500 data
python3 train.py --model_name=DQN --stock_name=^GSPC_2010-2015

# Train DDPG agent with custom parameters
python3 train.py --model_name=DDPG --window_size=20 --num_episode=50
```

Sources: [train.py:10-22](), [README.md:29-38]()

## Training Architecture Overview

### Training System Flow

```mermaid
flowchart TD
    CLI["train.py CLI Parser"] --> LOAD["stock_close_prices()"]
    LOAD --> AGENT["model.Agent() instantiation"]
    AGENT --> EPISODE_LOOP["Episode Loop (1 to num_episode)"]
    
    EPISODE_LOOP --> RESET["agent.reset()"]
    RESET --> STATE_GEN["generate_combined_state()"]
    STATE_GEN --> TRADING_LOOP["Trading Period Loop"]
    
    TRADING_LOOP --> PREDICT["agent.act() / agent.model.predict()"]
    PREDICT --> EXECUTE["hold() / buy() / sell()"]
    EXECUTE --> REWARD_CALC["Reward Calculation"]
    REWARD_CALC --> REMEMBER["agent.remember()"]
    REMEMBER --> REPLAY_CHECK{"len(agent.memory) > agent.buffer_size"}
    
    REPLAY_CHECK -->|"Yes"| EXPERIENCE["agent.experience_replay()"]
    REPLAY_CHECK -->|"No"| NEXT_STEP["Next Trading Step"]
    EXPERIENCE --> TENSORBOARD["agent.tensorboard.on_batch_end()"]
    TENSORBOARD --> NEXT_STEP
    
    NEXT_STEP --> EPISODE_CHECK{"Trading Period Complete?"}
    EPISODE_CHECK -->|"No"| STATE_GEN
    EPISODE_CHECK -->|"Yes"| EVAL["evaluate_portfolio_performance()"]
    
    EVAL --> SAVE_CHECK{"Episode % 5 == 0"}
    SAVE_CHECK -->|"Yes"| SAVE_MODEL["agent.model.save() / save_weights()"]
    SAVE_CHECK -->|"No"| MORE_EPISODES{"More Episodes?"}
    SAVE_MODEL --> MORE_EPISODES
    MORE_EPISODES -->|"Yes"| EPISODE_LOOP
    MORE_EPISODES -->|"No"| PLOT["plot_portfolio_returns_across_episodes()"]
```

Sources: [train.py:71-148]()

## State Generation and Action Execution

### State Management System

The training system uses a sophisticated state representation that combines price history with portfolio information through the `generate_combined_state()` function.

```mermaid
graph TB
    subgraph "State Components"
        PRICE["Price History (window_size days)"]
        BALANCE["agent.balance"]
        INVENTORY["len(agent.inventory)"]
    end
    
    subgraph "Action Execution Functions"
        HOLD_FUNC["hold(actions)"]
        BUY_FUNC["buy(t)"]
        SELL_FUNC["sell(t)"]
    end
    
    subgraph "Agent Decision Process"
        DDPG_PATH["DDPG: agent.act(state, t)"]
        DQN_PATH["DQN/DDQN: agent.model.predict(state)"]
        ACTION_SELECT["np.argmax(actions)"]
    end
    
    PRICE --> STATE_COMBINED["generate_combined_state()"]
    BALANCE --> STATE_COMBINED
    INVENTORY --> STATE_COMBINED
    
    STATE_COMBINED --> DDPG_PATH
    STATE_COMBINED --> DQN_PATH
    
    DDPG_PATH --> ACTION_SELECT
    DQN_PATH --> ACTION_SELECT
    
    ACTION_SELECT --> HOLD_FUNC
    ACTION_SELECT --> BUY_FUNC
    ACTION_SELECT --> SELL_FUNC
```

### Trading Actions Implementation

The system implements three core trading actions with specific business logic:

- **Hold (`action == 0`)**: Calls `hold(actions)` which may trigger profitable selling opportunities [train.py:34-42]()
- **Buy (`action == 1`)**: Executes `buy(t)` if sufficient balance exists [train.py:44-48]()
- **Sell (`action == 2`)**: Executes `sell(t)` if inventory is available [train.py:50-57]()

Sources: [train.py:76-83](), [train.py:94-102]()

## Experience Replay and Learning

### Memory and Learning Cycle

```mermaid
sequenceDiagram
    participant TL as "Trading Loop"
    participant AG as "Agent"
    participant MEM as "agent.memory"
    participant NN as "Neural Network"
    participant TB as "TensorBoard"
    
    TL->>AG: "agent.remember(state, actions, reward, next_state, done)"
    AG->>MEM: "Store experience tuple"
    
    TL->>AG: "Check len(agent.memory) > agent.buffer_size"
    AG->>AG: "agent.experience_replay()"
    AG->>MEM: "Sample batch from memory"
    MEM->>NN: "Train on sampled experiences"
    NN->>AG: "Return loss value"
    AG->>TB: "agent.tensorboard.on_batch_end()"
    TB->>TB: "Log loss and portfolio_value"
```

The experience replay mechanism is triggered when the agent's memory buffer exceeds the `buffer_size` threshold. Each replay operation:

1. Samples a batch of experiences from `agent.memory`
2. Performs neural network training via `agent.experience_replay()`
3. Returns loss value for monitoring
4. Logs metrics to TensorBoard via `agent.tensorboard.on_batch_end()`

Sources: [train.py:127-132]()

## Reward Mechanism

The training system implements a comprehensive reward calculation that considers both realized and unrealized profits:

### Reward Components

| Component | Calculation | Purpose |
|-----------|-------------|---------|
| **Missed Opportunity Penalty** | `-treasury_bond_daily_return_rate() * agent.balance` | Penalizes inaction when holding cash |
| **Realized Profit** | `stock_prices[t] - bought_price` | Direct profit from sell transactions |
| **Unrealized Profit** | `current_portfolio_value - agent.initial_portfolio_value` | Total portfolio appreciation |

The final reward combines immediate transaction profits with overall portfolio performance: `reward += unrealized_profit` [train.py:115]().

Sources: [train.py:105](), [train.py:113-115](), [train.py:56]()

## Model Persistence During Training

The training system implements periodic model saving every 5 episodes with algorithm-specific persistence strategies:

### Model Saving Strategy

```mermaid
flowchart LR
    EPISODE_CHECK["Episode % 5 == 0"] --> MODEL_TYPE{"model_name"}
    
    MODEL_TYPE -->|"DQN"| DQN_SAVE["agent.model.save('saved_models/DQN_ep{e}.h5')"]
    MODEL_TYPE -->|"DDPG"| DDPG_SAVE_ACTOR["agent.actor.model.save_weights('saved_models/DDPG_ep{e}_actor.h5')"]
    MODEL_TYPE -->|"DDPG"| DDPG_SAVE_CRITIC["agent.critic.model.save_weights('saved_models/DDPG_ep{e}_critic.h5')"]
    
    DQN_SAVE --> LOG["logging.info('model saved')"]
    DDPG_SAVE_ACTOR --> LOG
    DDPG_SAVE_CRITIC --> LOG
```

- **DQN**: Saves complete model as single `.h5` file
- **DDPG**: Saves separate actor and critic network weights
- **File naming**: Includes episode number for version tracking

Sources: [train.py:138-144]()

## Logging and Monitoring System

### Comprehensive Logging Infrastructure

The training system provides multi-layered logging and monitoring:

#### File-based Logging Configuration
```python
logging.basicConfig(filename=f'logs/{model_name}_training_{stock_name}.log', 
                   filemode='w', format='[%(asctime)s.%(msecs)03d %(filename)s:%(lineno)3s] %(message)s')
```

#### Key Logged Metrics
- **Training Parameters**: Trading object, period, window size, episodes, model name
- **Step-by-step Actions**: Hold/Buy/Sell signals with confidence scores
- **Execution Results**: Transaction details with prices and profits  
- **Learning Progress**: Loss values, rewards, balance, inventory count
- **Portfolio Performance**: Return rates and final portfolio evaluation

#### TensorBoard Integration
Real-time monitoring through `agent.tensorboard.on_batch_end()` logging:
- Training loss progression
- Portfolio value fluctuations
- Custom metrics per experience replay

Sources: [train.py:60-69](), [train.py:94-95](), [train.py:130-131]()

## Performance Tracking and Evaluation

### Episode-level Performance Management

The training system tracks performance across episodes using several key mechanisms:

#### Portfolio Tracking Variables
- `agent.portfolio_values`: Time series of portfolio values
- `agent.return_rates`: Daily return rate calculations  
- `returns_across_episodes`: Cross-episode performance comparison

#### Final Evaluation and Visualization
At the end of each episode:
1. `evaluate_portfolio_performance(agent, logging)` computes comprehensive metrics
2. Results stored in `returns_across_episodes` list
3. `plot_portfolio_returns_across_episodes(model_name, returns_across_episodes)` generates visualization

Sources: [train.py:117-118](), [train.py:134-135](), [train.py:147]()

## Training Time and Resource Management

The system provides training time tracking and resource monitoring:

- **Total Training Time**: Measured from start to completion with `time.time()` 
- **Periodic Progress Logging**: Every 100 trading steps within episodes
- **Memory Management**: Automatic experience replay triggering based on buffer size
- **Scalable Episode Management**: Configurable episode count via command-line parameters

The training concludes with a comprehensive summary: `logging.info('total training time: {0:.2f} min'.format((time.time() - start_time)/60))` and portfolio performance visualization.

Sources: [train.py:71](), [train.py:79-80](), [train.py:146-147]()

---

