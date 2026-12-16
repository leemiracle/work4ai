<!-- source: DeepWiki mcp.deepwiki.com · repo Albert-Z-Guo/Deep-Reinforcement-Stock-Trading · extra page DDQN Agent · fetched 2026-11-13 -->

# DDQN Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/DDQN.py](agents/DDQN.py)

</details>



This document covers the Double Deep Q-Network (DDQN) agent implementation used for stock trading decisions. The DDQN agent extends the standard DQN approach by using two separate neural networks to reduce overestimation bias in Q-value learning.

For information about the standard DQN agent, see [DQN Agent](#3.1.1). For the actor-critic DDPG agent, see [DDPG Agent](#3.1.2).

## Architecture Overview

The DDQN agent implements the Double Q-Learning algorithm using two neural networks: a main model for action selection and a target model for Q-value estimation. This dual-network approach addresses the overestimation problem inherent in standard Q-learning.

### DDQN Dual Network Architecture

```mermaid
graph TB
    subgraph "DDQN Agent Structure"
        STATE["State Input<br/>(13 dimensions)"]
        
        subgraph "Main Network"
            MAIN_MODEL["model()<br/>Sequential Network"]
            MAIN_DENSE1["Dense(64, relu)"]
            MAIN_DENSE2["Dense(32, relu)"]
            MAIN_DENSE3["Dense(8, relu)"]
            MAIN_OUTPUT["Dense(3, softmax)<br/>Hold/Buy/Sell"]
        end
        
        subgraph "Target Network"
            TARGET_MODEL["model_target<br/>Delayed Copy"]
            TARGET_DENSE1["Dense(64, relu)"]
            TARGET_DENSE2["Dense(32, relu)"]
            TARGET_DENSE3["Dense(8, relu)"]
            TARGET_OUTPUT["Dense(3, softmax)<br/>Q-value Estimation"]
        end
        
        subgraph "Memory System"
            MEMORY["deque(maxlen=100)<br/>Experience Buffer"]
            REPLAY["experience_replay()<br/>Sample & Train"]
        end
        
        STATE --> MAIN_MODEL
        STATE --> TARGET_MODEL
        
        MAIN_MODEL --> MAIN_DENSE1
        MAIN_DENSE1 --> MAIN_DENSE2
        MAIN_DENSE2 --> MAIN_DENSE3
        MAIN_DENSE3 --> MAIN_OUTPUT
        
        TARGET_MODEL --> TARGET_DENSE1
        TARGET_DENSE1 --> TARGET_DENSE2
        TARGET_DENSE2 --> TARGET_DENSE3
        TARGET_DENSE3 --> TARGET_OUTPUT
        
        MAIN_OUTPUT --> MEMORY
        TARGET_OUTPUT --> REPLAY
        REPLAY --> MAIN_MODEL
    end
```

Sources: [agents/DDQN.py:18-87]()

## Class Structure and Inheritance

The DDQN agent extends the `Portfolio` class to inherit portfolio management capabilities while implementing the DDQN algorithm.

### Agent Class Hierarchy

```mermaid
graph TB
    PORTFOLIO["Portfolio<br/>(from utils)"]
    DDQN_AGENT["Agent<br/>(DDQN Implementation)"]
    
    PORTFOLIO --> DDQN_AGENT
    
    subgraph "Portfolio Methods"
        PORTFOLIO_BALANCE["balance tracking"]
        PORTFOLIO_INVENTORY["inventory management"]
        PORTFOLIO_RESET["reset_portfolio()"]
    end
    
    subgraph "DDQN Methods"
        MODEL_MAIN["model()"]
        MODEL_TARGET["model_target"]
        ACT["act()"]
        REMEMBER["remember()"]
        REPLAY_METHOD["experience_replay()"]
        UPDATE_TARGET["update_model_target()"]
    end
    
    PORTFOLIO --> PORTFOLIO_BALANCE
    PORTFOLIO --> PORTFOLIO_INVENTORY
    PORTFOLIO --> PORTFOLIO_RESET
    
    DDQN_AGENT --> MODEL_MAIN
    DDQN_AGENT --> MODEL_TARGET
    DDQN_AGENT --> ACT
    DDQN_AGENT --> REMEMBER
    DDQN_AGENT --> REPLAY_METHOD
    DDQN_AGENT --> UPDATE_TARGET
```

Sources: [agents/DDQN.py:18-20](), [utils.py:Portfolio]()

## Neural Network Architecture

The DDQN agent uses a sequential neural network with four dense layers for both the main and target networks.

| Layer | Units | Activation | Purpose |
|-------|-------|------------|---------|
| Input | 64 | ReLU | Feature extraction |
| Hidden 1 | 32 | ReLU | Pattern recognition |
| Hidden 2 | 8 | ReLU | Decision abstraction |
| Output | 3 | Softmax | Action probabilities |

The network is compiled with Mean Squared Error loss and Adam optimizer with learning rate 0.001.

Sources: [agents/DDQN.py:48-55]()

## Key Parameters and Configuration

The DDQN agent uses several hyperparameters that control learning behavior:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `state_dim` | Variable | Input state dimensions |
| `action_dim` | 3 | Hold, Buy, Sell actions |
| `memory` maxlen | 100 | Experience replay buffer size |
| `buffer_size` | 60 | Mini-batch size for training |
| `tau` | 0.0001 | Soft update rate for target network |
| `gamma` | 0.95 | Discount factor for future rewards |
| `epsilon` | 1.0 → 0.01 | Exploration rate (decaying) |
| `epsilon_decay` | 0.995 | Exploration decay rate |

Sources: [agents/DDQN.py:22-31]()

## Double Q-Learning Implementation

The core innovation of DDQN is the separation of action selection and Q-value estimation using two networks.

### Experience Replay Process

```mermaid
graph TD
    START["experience_replay()"] --> SAMPLE["Sample mini_batch<br/>from memory"]
    SAMPLE --> LOOP["For each experience<br/>(state, action, reward, next_state, done)"]
    
    LOOP --> TARGET_Q["Calculate Q_expected<br/>reward + gamma * max(target_model.predict())"]
    TARGET_Q --> MAIN_Q["Get current Q-values<br/>main_model.predict(state)"]
    MAIN_Q --> UPDATE_Q["Update Q-value<br/>next_actions[action] = Q_expected"]
    
    UPDATE_Q --> FIT["model.fit(state, next_actions)"]
    FIT --> SOFT_UPDATE["update_model_target()<br/>Soft update with tau=0.0001"]
    
    SOFT_UPDATE --> DECAY_EPSILON["Decay epsilon<br/>epsilon *= epsilon_decay"]
    DECAY_EPSILON --> RETURN_LOSS["Return training loss"]
    
    RETURN_LOSS --> CONTINUE{"More experiences?"}
    CONTINUE -->|Yes| LOOP
    CONTINUE -->|No| END["Experience replay complete"]
```

Sources: [agents/DDQN.py:70-86]()

## Action Selection Strategy

The agent uses an epsilon-greedy strategy that balances exploration and exploitation:

```python
# Epsilon-greedy action selection
if not self.is_eval and np.random.rand() <= self.epsilon:
    return random.randrange(self.action_dim)  # Explore
options = self.model.predict(state)
return np.argmax(options[0])  # Exploit
```

During evaluation (`is_eval=True`), the agent always exploits by selecting the action with highest predicted Q-value.

Sources: [agents/DDQN.py:64-68]()

## Target Network Updates

The DDQN agent uses soft updates to gradually transfer learned parameters from the main network to the target network:

```python
# Soft update mechanism
model_weights = self.model.get_weights()
model_target_weights = self.model_target.get_weights()
for i in range(len(model_weights)):
    model_target_weights[i] = self.tau * model_weights[i] + (1 - self.tau) * model_target_weights[i]
```

This approach with `tau=0.0001` provides more stable learning compared to hard updates.

Sources: [agents/DDQN.py:41-46]()

## Model Persistence and Loading

The DDQN agent supports both training and evaluation modes with automatic model loading:

- **Training mode**: Creates new networks initialized randomly
- **Evaluation mode**: Loads pre-trained models from `saved_models/` directory

```python
self.model = load_model(f'saved_models/{model_name}.h5') if is_eval else self.model()
self.model_target = load_model(f'saved_models/{model_name}_target.h5') if is_eval else self.model
```

Both main and target networks are saved separately to preserve the training state.

Sources: [agents/DDQN.py:34-36]()

## TensorBoard Integration

The agent includes TensorBoard logging for training visualization:

```python
self.tensorboard = TensorBoard(log_dir='./logs/DDQN_tensorboard', update_freq=90)
self.tensorboard.set_model(self.model)
```

Training metrics are logged every 90 steps to the `./logs/DDQN_tensorboard` directory.

Sources: [agents/DDQN.py:38-39]()

## Differences from Standard DQN

The DDQN agent differs from standard DQN in several key ways:

1. **Dual Networks**: Uses separate main and target networks updated via soft updates
2. **Overestimation Bias Reduction**: Target network provides more stable Q-value estimates
3. **Soft Updates**: Gradual parameter transfer instead of periodic hard copies
4. **Model Persistence**: Saves both networks to maintain training state

These improvements generally lead to more stable training and better convergence properties compared to standard DQN implementations.

Sources: [agents/DDQN.py:14-17]()

---

