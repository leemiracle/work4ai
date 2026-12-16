<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/batch_rl · page 6 Agent Implementations · fetched 2026-11-24 -->

# Agent Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py](batch_rl/fixed_replay/agents/multi_network_dqn_agent.py)
- [batch_rl/multi_head/multi_head_dqn_agent.py](batch_rl/multi_head/multi_head_dqn_agent.py)
- [batch_rl/multi_head/multi_network_dqn_agent.py](batch_rl/multi_head/multi_network_dqn_agent.py)
- [batch_rl/multi_head/quantile_agent.py](batch_rl/multi_head/quantile_agent.py)
- [online/configs/quantile.gin](online/configs/quantile.gin)

</details>



This document provides a comprehensive reference for all agent implementations in the batch_rl repository. It covers the agent taxonomy, inheritance relationships, and how different agent variants support the three operational modes: data collection, offline training, and online training.

For detailed documentation on specific agent types, see:
- Multi-Head DQN agents: [6.1](#6.1)
- Multi-Network DQN agents: [6.2](#6.2)
- Quantile/distributional agents: [6.3](#6.3)
- Fixed replay variants for batch RL: [6.4](#6.4)

For information about network architectures used by these agents, see [Network Architectures](#7). For replay buffer integration, see [Replay Buffer Infrastructure](#5).

---

## Agent Taxonomy Overview

The repository implements a hierarchical agent taxonomy with two orthogonal extension dimensions:

1. **Algorithmic Extensions**: Add capabilities like ensemble learning (multi-head, multi-network) or distributional value estimation (quantile regression)
2. **Operational Variants**: Specialize agents for different operational modes (logged for data collection, fixed replay for batch RL)

**Agent Categories**:

| Category | Purpose | Base Class | Key Agents |
|----------|---------|------------|------------|
| Base Agents | Standard DQN/Rainbow | `dqn_agent.DQNAgent`, `rainbow_agent.RainbowAgent` | DQN, Rainbow |
| Multi-Head Agents | Multiple Q-heads sharing features | `dqn_agent.DQNAgent` | `MultiHeadDQNAgent` |
| Multi-Network Agents | Multiple independent Q-networks | `dqn_agent.DQNAgent` | `MultiNetworkDQNAgent` |
| Distributional Agents | Quantile regression | `rainbow_agent.RainbowAgent` | `QuantileAgent` |
| Fixed Replay Agents | Batch RL with frozen datasets | Various base agents | `FixedReplayDQNAgent`, `FixedReplayMultiHeadDQNAgent`, etc. |
| Logged Agents | Data collection with persistence | Various base agents | `LoggedDQNAgent`, `LoggedQuantileAgent` |

**Sources**: [batch_rl/multi_head/multi_head_dqn_agent.py:1-137](), [batch_rl/multi_head/multi_network_dqn_agent.py:1-212](), [batch_rl/multi_head/quantile_agent.py:1-221](), [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py:1-83]()

---

## Agent Inheritance Hierarchy

```mermaid
graph TB
    subgraph "Dopamine Base Classes"
        DQNAgent["dqn_agent.DQNAgent"]
        RainbowAgent["rainbow_agent.RainbowAgent"]
    end
    
    subgraph "Algorithmic Extensions"
        MultiHeadDQNAgent["MultiHeadDQNAgent<br/>batch_rl.multi_head.multi_head_dqn_agent"]
        MultiNetworkDQNAgent["MultiNetworkDQNAgent<br/>batch_rl.multi_head.multi_network_dqn_agent"]
        QuantileAgent["QuantileAgent<br/>batch_rl.multi_head.quantile_agent"]
        
        DQNAgent -->|"extends"| MultiHeadDQNAgent
        DQNAgent -->|"extends"| MultiNetworkDQNAgent
        RainbowAgent -->|"extends"| QuantileAgent
    end
    
    subgraph "Fixed Replay Variants"
        FixedReplayDQNAgent["FixedReplayDQNAgent<br/>batch_rl.fixed_replay.agents"]
        FixedReplayMultiHeadDQNAgent["FixedReplayMultiHeadDQNAgent<br/>batch_rl.fixed_replay.agents"]
        FixedReplayMultiNetworkDQNAgent["FixedReplayMultiNetworkDQNAgent<br/>batch_rl.fixed_replay.agents"]
        FixedReplayQuantileAgent["FixedReplayQuantileAgent<br/>batch_rl.fixed_replay.agents"]
        
        DQNAgent -.->|"specializes"| FixedReplayDQNAgent
        MultiHeadDQNAgent -->|"extends"| FixedReplayMultiHeadDQNAgent
        MultiNetworkDQNAgent -->|"extends"| FixedReplayMultiNetworkDQNAgent
        QuantileAgent -->|"extends"| FixedReplayQuantileAgent
    end
    
    subgraph "Logged Variants"
        LoggedDQNAgent["LoggedDQNAgent<br/>batch_rl.baselines.agents"]
        LoggedQuantileAgent["LoggedQuantileAgent<br/>batch_rl.baselines.agents"]
        
        DQNAgent -.->|"adds logging"| LoggedDQNAgent
        QuantileAgent -.->|"adds logging"| LoggedQuantileAgent
    end
```

**Inheritance Patterns**:

- **Solid arrows**: Direct class inheritance via Python `super()`
- **Dashed arrows**: Specialization through method overrides without inheritance
- Base Dopamine agents provide core RL functionality
- Algorithmic extensions add ensemble or distributional capabilities
- Operational variants override specific methods for different data flow patterns

**Sources**: [batch_rl/multi_head/multi_head_dqn_agent.py:27-28](), [batch_rl/multi_head/multi_network_dqn_agent.py:29-30](), [batch_rl/multi_head/quantile_agent.py:34-35](), [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py:26-27]()

---

## Core Agent Classes

### MultiHeadDQNAgent

**Purpose**: Implements ensemble learning by maintaining multiple Q-value heads that share convolutional features but have independent output layers.

**Key Characteristics**:
- **Location**: [batch_rl/multi_head/multi_head_dqn_agent.py:27-137]()
- **Base Class**: `dqn_agent.DQNAgent`
- **Network**: Uses `atari_helpers.MultiHeadQNetwork`
- **Configuration Parameters**:
  - `num_heads`: Number of Q-heads per action (default: 1)
  - `transform_strategy`: 'IDENTITY' or 'STOCHASTIC'
  - `num_convex_combinations`: Number of random combinations for REM
  - `init_checkpoint_dir`: Optional checkpoint initialization

**Critical Methods**:

| Method | Purpose | Location |
|--------|---------|----------|
| `_create_network()` | Builds multi-head Q-network with optional transformation matrix | [batch_rl/multi_head/multi_head_dqn_agent.py:78-101]() |
| `_build_target_q_op()` | Computes target Q-values for each head independently | [batch_rl/multi_head/multi_head_dqn_agent.py:103-116]() |
| `_build_train_op()` | Trains all heads simultaneously with Huber loss | [batch_rl/multi_head/multi_head_dqn_agent.py:118-136]() |

**Sources**: [batch_rl/multi_head/multi_head_dqn_agent.py:1-137]()

---

### MultiNetworkDQNAgent

**Purpose**: Implements Random Ensemble Mixture (REM) using multiple fully independent Q-networks, providing maximum diversity for ensemble learning.

**Key Characteristics**:
- **Location**: [batch_rl/multi_head/multi_network_dqn_agent.py:29-212]()
- **Base Class**: `dqn_agent.DQNAgent`
- **Network**: Uses `atari_helpers.MulitNetworkQNetwork`
- **Configuration Parameters**:
  - `num_networks`: Number of independent Q-networks
  - `transform_strategy`: 'IDENTITY' or 'STOCHASTIC'
  - `num_convex_combinations`: Number of random combinations
  - `use_deep_exploration`: Enables Bootstrapped DQN-style exploration

**Critical Methods**:

| Method | Purpose | Location |
|--------|---------|----------|
| `_create_network()` | Creates multiple independent networks with device placement | [batch_rl/multi_head/multi_network_dqn_agent.py:86-110]() |
| `_build_networks()` | Sets up separate Q-functions for training and evaluation | [batch_rl/multi_head/multi_network_dqn_agent.py:143-177]() |
| `begin_episode()` | Randomly selects Q-function for deep exploration | [batch_rl/multi_head/multi_network_dqn_agent.py:127-141]() |
| `_build_train_op()` | Creates separate optimizers for each network | [batch_rl/multi_head/multi_network_dqn_agent.py:186-211]() |

**Deep Exploration**: When `use_deep_exploration=True`, the agent randomly selects one Q-network per episode for action selection during training, implementing the Bootstrapped DQN exploration strategy.

**Sources**: [batch_rl/multi_head/multi_network_dqn_agent.py:1-212]()

---

### QuantileAgent

**Purpose**: Implements distributional reinforcement learning using quantile regression (QR-DQN), modeling the full distribution of returns rather than just expected values.

**Key Characteristics**:
- **Location**: [batch_rl/multi_head/quantile_agent.py:34-221]()
- **Base Class**: `rainbow_agent.RainbowAgent`
- **Network**: Uses `atari_helpers.QuantileNetwork`
- **Configuration Parameters**:
  - `num_atoms`: Number of quantile samples (default: 200)
  - `kappa`: Huber loss cutoff (default: 1.0)
  - `replay_scheme`: 'uniform' or 'prioritized'
  - Standard DQN hyperparameters (gamma, epsilon, learning rate)

**Critical Methods**:

| Method | Purpose | Location |
|--------|---------|----------|
| `_create_network()` | Builds quantile network outputting distributions per action | [batch_rl/multi_head/quantile_agent.py:117-131]() |
| `_build_target_distribution()` | Constructs target quantile distributions using Bellman updates | [batch_rl/multi_head/quantile_agent.py:133-156]() |
| `_build_train_op()` | Implements quantile Huber loss with optional prioritized replay | [batch_rl/multi_head/quantile_agent.py:158-220]() |

**Loss Computation**: The agent implements the quantile Huber loss from "Distributional Reinforcement Learning with Quantile Regression" (Dabney et al., 2017), handling asymmetric penalties based on quantile positions.

**Sources**: [batch_rl/multi_head/quantile_agent.py:1-221]()

---

## Agent Initialization and Configuration

### Initialization Pattern

All agents follow a consistent initialization pattern inherited from Dopamine:

```mermaid
graph LR
    GinConfig["Gin Config File<br/>.gin"]
    CreateAgent["create_agent()<br/>train.py"]
    Constructor["Agent.__init__()"]
    BuildNetworks["_build_networks()"]
    BuildReplay["_build_replay_buffer()"]
    BuildTrainOp["_build_train_op()"]
    
    GinConfig -->|"@gin.configurable"| CreateAgent
    CreateAgent -->|"instantiates"| Constructor
    Constructor -->|"calls"| BuildNetworks
    Constructor -->|"calls"| BuildReplay
    Constructor -->|"calls"| BuildTrainOp
```

**Sources**: [batch_rl/multi_head/multi_head_dqn_agent.py:26-76](), [batch_rl/multi_head/multi_network_dqn_agent.py:28-84](), [batch_rl/multi_head/quantile_agent.py:33-115]()

---

### Configuration via Gin

Agents are configured declaratively using Gin. Example configuration for `QuantileAgent`:

**Configuration Structure** ([online/configs/quantile.gin:1-32]()):

| Parameter Category | Example Parameters | Purpose |
|-------------------|-------------------|---------|
| Network Architecture | `num_atoms = 200` | Distributional representation size |
| Learning Parameters | `gamma = 0.99`, `update_period = 4` | Temporal difference learning |
| Exploration | `epsilon_train = 0.01`, `epsilon_decay_period = 250000` | Epsilon-greedy exploration schedule |
| Replay Buffer | `replay_scheme = 'uniform'`, `min_replay_history = 20000` | Experience replay configuration |
| Optimization | `learning_rate = 0.00005`, `epsilon = 0.0003125` | Adam optimizer parameters |
| Device Placement | `tf_device = '/gpu:0'` | TensorFlow device specification |

**Sources**: [online/configs/quantile.gin:1-32]()

---

## Transform Strategies for Ensemble Agents

Multi-head and multi-network agents support different strategies for combining Q-value estimates:

```mermaid
graph TB
    subgraph "Transform Strategy Selection"
        Strategy{"transform_strategy"}
        Strategy -->|"IDENTITY"| Identity["No Transformation<br/>Independent Estimates"]
        Strategy -->|"STOCHASTIC"| Stochastic["Random Convex Combination<br/>REM Algorithm"]
    end
    
    subgraph "IDENTITY Mode"
        Identity --> ID1["Each head/network<br/>produces independent<br/>Q-values"]
        ID1 --> ID2["Action selection:<br/>Average or vote"]
        ID2 --> ID3["Training:<br/>All heads trained<br/>independently"]
    end
    
    subgraph "STOCHASTIC Mode"
        Stochastic --> ST1["Generate random<br/>stochastic matrix<br/>_q_heads_transform"]
        ST1 --> ST2["Compute convex<br/>combinations<br/>of Q-values"]
        ST2 --> ST3["Action selection:<br/>Use combined values"]
        ST3 --> ST4["Training:<br/>All heads contribute<br/>to each combination"]
    end
```

### Transform Matrix Creation

**STOCHASTIC Strategy** ([batch_rl/multi_head/multi_head_dqn_agent.py:89-92]()):
- Creates a random left stochastic matrix via `atari_helpers.random_stochastic_matrix()`
- Matrix dimensions: `[num_heads, num_convex_combinations]`
- Each column sums to 1.0, forming a convex combination
- Matrix is shared between online and target networks

**IDENTITY Strategy**:
- No transformation matrix created (`_q_heads_transform = None`)
- Each head operates independently
- Suitable for standard ensemble methods like Ensemble-DQN

**Sources**: [batch_rl/multi_head/multi_head_dqn_agent.py:78-101](), [batch_rl/multi_head/multi_network_dqn_agent.py:98-103]()

---

## Operational Variants

### Fixed Replay Agents

**Purpose**: Specialized agents for batch RL that train on pre-collected, frozen datasets without environment interaction.

**Key Modifications**:

| Modification | Purpose | Implementation |
|-------------|---------|----------------|
| Replay Buffer | Uses `FixedReplayBuffer` instead of standard buffers | [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py:71-82]() |
| `step()` Method | Only records observations, no reward processing | [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py:53-65]() |
| `end_episode()` | Asserts eval mode, prevents training during episodes | [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py:67-69]() |
| Data Loading | Loads replay data from `replay_data_dir` with optional suffix filtering | Constructor parameters |

**Example: FixedReplayMultiNetworkDQNAgent**

The fixed replay variant inherits algorithmic behavior but changes data flow:

```mermaid
graph LR
    Agent["FixedReplayMultiNetworkDQNAgent"]
    Parent["MultiNetworkDQNAgent"]
    Buffer["FixedReplayBuffer"]
    Dataset["Pre-collected Dataset<br/>replay_data_dir"]
    
    Agent -->|"extends"| Parent
    Agent -->|"uses"| Buffer
    Buffer -->|"loads from"| Dataset
    
    Agent -.->|"overrides"| StepMethod["step()<br/>No reward processing"]
    Agent -.->|"overrides"| BuildReplay["_build_replay_buffer()<br/>Creates FixedReplayBuffer"]
```

**Sources**: [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py:26-83]()

### Logged Agents

**Purpose**: Agents for data collection that periodically persist experiences to disk for later batch RL training.

**Key Modifications**:
- Use `LoggedReplayBuffer` or `LoggedPrioritizedReplayBuffer`
- Buffers automatically save to disk when full
- Otherwise identical to base agent behavior
- Used in baseline data collection pipeline

**Data Flow**:
1. Agent interacts with environment normally
2. Transitions stored in `LoggedReplayBuffer`
3. Buffer periodically serializes to `replay_logs/` directory
4. Creates DQN Replay Dataset for offline training

For detailed information on logged replay buffers, see [Logged Replay Buffers](#5.1).

**Sources**: Architecture diagrams, repository structure

---

## Agent-Network Integration

Agents and networks have a clean separation of concerns:

```mermaid
graph TB
    subgraph "Agent Responsibilities"
        Agent["Agent Class"]
        Training["Training Logic<br/>_build_train_op()"]
        Targets["Target Computation<br/>_build_target_q_op()"]
        Action["Action Selection<br/>_select_action()"]
        
        Agent --> Training
        Agent --> Targets
        Agent --> Action
    end
    
    subgraph "Network Responsibilities"
        Network["Network Class"]
        Features["Feature Extraction<br/>Convolutional layers"]
        Heads["Value Heads<br/>Q-value outputs"]
        
        Network --> Features
        Network --> Heads
    end
    
    Agent -->|"_create_network()<br/>instantiates"| Network
    Training -->|"uses outputs"| Network
    Targets -->|"uses outputs"| Network
    Action -->|"uses outputs"| Network
```

### Network Selection by Agent Type

| Agent Type | Default Network | Network Output | Key Feature |
|-----------|----------------|----------------|-------------|
| `MultiHeadDQNAgent` | `MultiHeadQNetwork` | `q_heads: [batch, actions, heads]` | Shared features, multiple heads |
| `MultiNetworkDQNAgent` | `MulitNetworkQNetwork` | `q_networks: [batch, actions, networks]` | Independent networks |
| `QuantileAgent` | `QuantileNetwork` | `logits: [batch, actions, atoms]` | Distributional outputs |
| Fixed Replay Variants | Same as base | Same as base | No network changes |

**Network Specification**: Agents receive network class as constructor parameter, enabling flexible network swapping via Gin configuration.

**Sources**: [batch_rl/multi_head/multi_head_dqn_agent.py:36](), [batch_rl/multi_head/multi_network_dqn_agent.py:38](), [batch_rl/multi_head/quantile_agent.py:41]()

---

## Agent Training Flow

### Standard Training Cycle

```mermaid
graph TB
    Start["Training Iteration Starts"]
    SampleBatch["_sample_batch()<br/>Sample from replay buffer"]
    BuildTarget["_build_target_q_op()<br/>Compute target Q-values"]
    BuildTrain["_build_train_op()<br/>Compute loss and gradients"]
    UpdateWeights["optimizer.minimize()<br/>Update network weights"]
    UpdateTarget["_sync_qt_ops<br/>Periodic target network sync"]
    
    Start --> SampleBatch
    SampleBatch --> BuildTarget
    BuildTarget --> BuildTrain
    BuildTrain --> UpdateWeights
    UpdateWeights --> UpdateTarget
    UpdateTarget --> Start
```

### Multi-Head Training Details

**Target Computation** ([batch_rl/multi_head/multi_head_dqn_agent.py:103-116]()):
- Computes `max_a Q(s', a)` independently for each head
- Broadcasts rewards and terminals across head dimension
- Returns: `[batch_size, num_heads]` target tensor

**Loss Computation** ([batch_rl/multi_head/multi_head_dqn_agent.py:118-136]()):
- Gathers Q-values for chosen actions per head
- Applies Huber loss independently per head
- Final loss: mean across all heads and batch samples

### Multi-Network Training Details

**Independent Optimizer Per Network** ([batch_rl/multi_head/multi_network_dqn_agent.py:204-211]()):
```python
self.optimizers = [copy.deepcopy(self.optimizer) for _ in range(self.num_networks)]
train_ops = []
for i in range(self.num_networks):
    var_list = tf.trainable_variables(scope='Online/subnet_{}'.format(i))
    train_op = self.optimizers[i].minimize(final_loss, var_list=var_list)
    train_ops.append(train_op)
return tf.group(*train_ops, name='merged_train_op')
```

Each network maintains its own optimizer state, allowing independent learning rates and momentum.

**Sources**: [batch_rl/multi_head/multi_head_dqn_agent.py:103-136](), [batch_rl/multi_head/multi_network_dqn_agent.py:186-211]()

---

## Checkpoint and Initialization

### Checkpoint Loading

Agents support initialization from pre-trained checkpoints via `init_checkpoint_dir`:

**Loading Strategy**:
1. Check if current checkpoint exists in agent directory
2. If not, and `init_checkpoint_dir` is specified, load from that location
3. Enables transfer learning and warm-starting experiments

**Configuration** ([batch_rl/multi_head/multi_head_dqn_agent.py:67-71]()):
```python
if init_checkpoint_dir is not None:
    self._init_checkpoint_dir = os.path.join(init_checkpoint_dir, 'checkpoints')
else:
    self._init_checkpoint_dir = None
```

**Use Cases**:
- Initialize fixed replay agents from logged agent checkpoints
- Transfer learning across games
- Curriculum learning scenarios

**Sources**: [batch_rl/multi_head/multi_head_dqn_agent.py:37-71](), [batch_rl/multi_head/multi_network_dqn_agent.py:39-76]()

---

## Deep Exploration Strategy

`MultiNetworkDQNAgent` supports deep exploration when `use_deep_exploration=True`:

### Exploration Mechanism

```mermaid
graph LR
    BeginEpisode["begin_episode()"]
    SelectQFunc{"use_deep_exploration?"}
    RandomSelect["Randomly select<br/>one Q-network or<br/>random combination"]
    UseAverage["Use averaged<br/>Q-values"]
    Episode["Use selected Q-function<br/>for entire episode"]
    
    BeginEpisode --> SelectQFunc
    SelectQFunc -->|"True"| RandomSelect
    SelectQFunc -->|"False"| UseAverage
    RandomSelect --> Episode
```

### Implementation Details

**STOCHASTIC Transform** ([batch_rl/multi_head/multi_network_dqn_agent.py:148-161]()):
- Generates new random convex combination each episode
- Updates `_q_episode_transform` variable
- Computes episode Q-function: `Q_episode = Σ w_i * Q_i`

**IDENTITY Transform** ([batch_rl/multi_head/multi_network_dqn_agent.py:163-175]()):
- Randomly selects one network index per episode
- Uses only that network's Q-values for action selection
- Mimics Bootstrapped DQN exploration

**Training vs Evaluation**:
- Training mode (`eval_mode=False`): Uses episode-specific Q-function
- Evaluation mode (`eval_mode=True`): Uses averaged Q-values across all networks

**Sources**: [batch_rl/multi_head/multi_network_dqn_agent.py:127-184]()

---

## Summary of Agent Capabilities

| Agent | Ensemble | Distributional | Fixed Replay | Logged | Deep Exploration | Transform Strategy |
|-------|----------|---------------|--------------|--------|------------------|-------------------|
| `MultiHeadDQNAgent` | ✓ (shared features) | ✗ | See 6.4 | ✗ | ✗ | IDENTITY, STOCHASTIC |
| `MultiNetworkDQNAgent` | ✓ (independent nets) | ✗ | See 6.4 | ✗ | ✓ | IDENTITY, STOCHASTIC |
| `QuantileAgent` | ✗ | ✓ (quantile) | See 6.4 | See 6.3 | ✗ | N/A |
| Fixed Replay Variants | Inherits from base | Inherits from base | ✓ | ✗ | N/A | Same as base |
| Logged Variants | Inherits from base | Inherits from base | ✗ | ✓ | N/A | Same as base |

For detailed information on each agent variant:
- Multi-Head agents: [6.1](#6.1)
- Multi-Network agents: [6.2](#6.2)
- Quantile agents: [6.3](#6.3)
- Fixed Replay variants: [6.4](#6.4)

**Sources**: All agent implementation files

---

