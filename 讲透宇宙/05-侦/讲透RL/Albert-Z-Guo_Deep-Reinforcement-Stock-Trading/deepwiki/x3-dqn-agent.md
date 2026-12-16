<!-- source: DeepWiki mcp.deepwiki.com · repo Albert-Z-Guo/Deep-Reinforcement-Stock-Trading · extra page DQN Agent · fetched 2026-11-13 -->

# DQN Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/DQN.py](agents/DQN.py)

</details>



The DQN (Deep Q-Network) Agent is a reinforcement learning agent that uses deep neural networks to learn optimal trading strategies through Q-learning. This agent implements the DQN algorithm for discrete action spaces in stock trading environments, where actions consist of hold, buy, or sell decisions.

For information about other reinforcement learning agents in the system, see [DDPG Agent](#3.1.2) and [DDQN Agent](#3.1.3). For details about the training pipeline that uses this agent, see [Training System](#4).

## Architecture Overview

The DQN Agent inherits from the `Portfolio` class and implements a Deep Q-Network with experience replay and epsilon-greedy exploration. The agent maintains an internal neural network that maps market states to Q-values for each possible action.

### DQN Agent Class Structure

```mermaid
graph TB
    subgraph "Inheritance Hierarchy"
        Portfolio["Portfolio Class<br/>Balance & Inventory Management"]
        Agent["Agent Class<br/>DQN Implementation"]
        Portfolio --> Agent
    end
    
    subgraph "Core Components"
        Model["Neural Network Model<br/>Sequential Architecture"]
        Memory["Experience Memory<br/>deque(maxlen=100)"]
        TensorBoard["TensorBoard Logger<br/>Training Metrics"]
    end
    
    subgraph "Key Parameters"
        StateAction["state_dim: Input dimension<br/>action_dim: 3 (hold/buy/sell)"]
        Hyperparams["gamma: 0.95<br/>epsilon: 1.0 → 0.01<br/>epsilon_decay: 0.995"]
        BufferSize["buffer_size: 60<br/>memory maxlen: 100"]
    end
    
    Agent --> Model
    Agent --> Memory  
    Agent --> TensorBoard
    Agent --> StateAction
    Agent --> Hyperparams
    Agent --> BufferSize
```

Sources: [agents/DQN.py:16-33]()

## Neural Network Architecture

The DQN Agent uses a sequential neural network with four dense layers. The network takes market state as input and outputs Q-values for each possible action.

### Network Structure

```mermaid
graph LR
    Input["State Input<br/>Dimension: state_dim"] --> Layer1["Dense Layer 1<br/>64 units<br/>ReLU activation"]
    Layer1 --> Layer2["Dense Layer 2<br/>32 units<br/>ReLU activation"] 
    Layer2 --> Layer3["Dense Layer 3<br/>8 units<br/>ReLU activation"]
    Layer3 --> Output["Output Layer<br/>3 units<br/>Softmax activation"]
    
    Output --> Actions["Action Q-Values<br/>0: Hold<br/>1: Buy<br/>2: Sell"]
```

The network is compiled with Mean Squared Error loss and Adam optimizer with learning rate 0.01.

Sources: [agents/DQN.py:35-42]()

## Key Methods and Functionality

### Action Selection (`act`)

The agent uses epsilon-greedy policy for action selection during training and greedy policy during evaluation.

| Mode | Behavior | Epsilon Value |
|------|----------|---------------|
| Training | Epsilon-greedy exploration | Starts at 1.0, decays to 0.01 |
| Evaluation | Greedy (no exploration) | N/A |

### Experience Replay Flow

```mermaid
flowchart TD
    Experience["New Experience<br/>(state, action, reward, next_state, done)"] --> Remember["remember()<br/>Add to Memory Buffer"]
    Remember --> CheckBuffer{"Memory Size ≥<br/>buffer_size (60)?"}
    CheckBuffer -->|No| Wait["Wait for More<br/>Experiences"]
    CheckBuffer -->|Yes| ExtractBatch["Extract Mini-Batch<br/>Last 60 experiences"]
    
    ExtractBatch --> CalculateTarget["Calculate Q-Target<br/>reward + γ * max(Q(next_state))"]
    CalculateTarget --> UpdateQ["Update Q-Values<br/>Q(state, action) = target"]
    UpdateQ --> TrainNetwork["model.fit()<br/>Single Epoch"]
    TrainNetwork --> DecayEpsilon["Decay Epsilon<br/>ε *= 0.995"]
    DecayEpsilon --> ReturnLoss["Return Training Loss"]
    
    Wait --> End["Continue Training"]
    ReturnLoss --> End
```

Sources: [agents/DQN.py:48-49](), [agents/DQN.py:57-73]()

## Training vs Evaluation Modes

The agent operates in two distinct modes based on the `is_eval` parameter:

| Aspect | Training Mode | Evaluation Mode |
|--------|---------------|-----------------|
| Model Loading | Creates new model via `model()` | Loads from `saved_models/{model_name}.h5` |
| Exploration | Epsilon-greedy (ε=1.0→0.01) | Greedy only (no exploration) |
| Learning | Experience replay enabled | No learning |
| TensorBoard | Logging enabled | Logging enabled |

```mermaid
graph TB
    Init["Agent Initialization"] --> CheckMode{"is_eval parameter"}
    CheckMode -->|False| TrainingMode["Training Mode"]
    CheckMode -->|True| EvalMode["Evaluation Mode"]
    
    TrainingMode --> CreateModel["Create New Model<br/>model() method"]
    TrainingMode --> SetEpsilon["Set epsilon = 1.0<br/>Enable exploration"]
    
    EvalMode --> LoadModel["Load Saved Model<br/>from saved_models/"]
    EvalMode --> NoExploration["No exploration<br/>Greedy policy only"]
    
    CreateModel --> CommonSetup["Common Setup<br/>TensorBoard logging"]
    LoadModel --> CommonSetup
    SetEpsilon --> CommonSetup
    NoExploration --> CommonSetup
```

Sources: [agents/DQN.py:17](), [agents/DQN.py:29-30]()

## Integration with Portfolio Management

The DQN Agent inherits portfolio management capabilities from the `Portfolio` class, enabling it to:

- Track current balance and stock inventory
- Execute buy/sell/hold actions
- Calculate portfolio performance metrics
- Reset portfolio state between episodes

### Action Execution Integration

```mermaid
graph LR
    StateInput["Market State<br/>Price + Portfolio Data"] --> DQNModel["DQN Neural Network<br/>Q-Value Prediction"]
    DQNModel --> ActionSelection["Action Selection<br/>ε-greedy or greedy"]
    ActionSelection --> PortfolioUpdate["Portfolio Class Methods<br/>Execute trade action"]
    PortfolioUpdate --> StateUpdate["Updated Portfolio State<br/>New balance/inventory"]
    StateUpdate --> RewardCalc["Reward Calculation<br/>For next training step"]
```

The `reset()` method resets both the portfolio state and the exploration parameter epsilon to 1.0 for new training episodes.

Sources: [agents/DQN.py:44-46](), [agents/DQN.py:11](), [agents/DQN.py:18]()

## Hyperparameters and Configuration

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `gamma` | 0.95 | Discount factor for future rewards |
| `epsilon` | 1.0 (initial) | Exploration rate |
| `epsilon_min` | 0.01 | Minimum exploration rate |
| `epsilon_decay` | 0.995 | Exploration decay rate per experience replay |
| `buffer_size` | 60 | Number of experiences used in each replay |
| `memory.maxlen` | 100 | Maximum size of experience buffer |
| Learning rate | 0.01 | Adam optimizer learning rate |

Sources: [agents/DQN.py:22-28](), [agents/DQN.py:41]()

---

