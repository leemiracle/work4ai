<!-- source: DeepWiki mcp.deepwiki.com · repo carpedm20/deep-rl-tensorflow · page 4 Deep Q-Network Implementation · fetched 2026-12-07 -->

# Deep Q-Network Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/agent.py](agents/agent.py)
- [agents/deep_q.py](agents/deep_q.py)

</details>



This document covers the core Deep Q-Network (DQN) implementation in the `DeepQ` agent class. The `DeepQ` class extends the base `Agent` class to provide a complete DQN algorithm with TensorFlow computation graphs, experience replay, and support for both standard DQN and Double DQN variants.

For information about the base agent architecture and training infrastructure, see [Agent System](#3.1). For details about DQN variants and extensions, see [DQN Variants and Extensions](#4.1).

## DeepQ Agent Architecture

The `DeepQ` class serves as the main implementation of the Deep Q-Network algorithm, building upon the base `Agent` class with TensorFlow-specific computation graphs and optimization routines.

```mermaid
graph TD
    subgraph "DeepQ Agent Structure"
        DeepQ["DeepQ Class<br/>(agents/deep_q.py)"]
        Agent["Agent Base Class<br/>(agents/agent.py)"]
        
        subgraph "TensorFlow Components"
            Placeholders["TF Placeholders<br/>targets, actions"]
            LossCalc["Loss Calculation<br/>Huber Loss"]
            Optimizer["RMSProp Optimizer<br/>with Gradient Clipping"]
        end
        
        subgraph "Training Methods"
            Observe["observe()<br/>Experience Collection"]
            QMinibatch["q_learning_minibatch()<br/>Batch Training"]
        end
        
        subgraph "Q-Learning Variants"
            StandardDQN["Standard DQN<br/>Target Network Max Q"]
            DoubleDQN["Double DQN<br/>Action Selection Decoupling"]
        end
    end
    
    DeepQ --> Agent
    DeepQ --> Placeholders
    DeepQ --> LossCalc
    DeepQ --> Optimizer
    DeepQ --> Observe
    DeepQ --> QMinibatch
    
    QMinibatch --> StandardDQN
    QMinibatch --> DoubleDQN
```

Sources: [agents/deep_q.py:11-13](), [agents/agent.py:17-18]()

## TensorFlow Computation Graph Setup

The `DeepQ` class initializes a TensorFlow computation graph in its constructor to handle Q-value prediction, loss calculation, and optimization. The graph is built using several key components:

### Placeholders and Input Processing

The computation graph begins with TensorFlow placeholders that accept training data:

| Placeholder | Type | Shape | Purpose |
|-------------|------|-------|---------|
| `targets` | float32 | [None] | Target Q-values for training |
| `actions` | int64 | [None] | Actions taken in experiences |

The actions are converted to one-hot encoding to extract the Q-values for the specific actions taken:

```mermaid
graph LR
    Actions["actions<br/>[batch_size]"] --> OneHot["tf.one_hot()<br/>[batch_size, action_size]"]
    PredQ["pred_network.outputs<br/>[batch_size, action_size]"] --> Multiply["Element-wise Multiply"]
    OneHot --> Multiply
    Multiply --> ReduceSum["tf.reduce_sum()<br/>[batch_size]"]
    ReduceSum --> PredQActed["pred_q<br/>Q-values for taken actions"]
```

Sources: [agents/deep_q.py:17-21]()

### Loss Function Implementation

The DeepQ implementation uses a Huber loss (clipped error) function that provides more stable training than mean squared error:

```mermaid
graph TD
    Targets["targets<br/>Target Q-values"] --> Delta["delta = targets - pred_q"]
    PredQ["pred_q<br/>Predicted Q-values"] --> Delta
    
    Delta --> AbsCheck["tf.where(|delta| < 1.0)"]
    AbsCheck --> SquaredLoss["0.5 * delta²<br/>for small errors"]
    AbsCheck --> LinearLoss["abs(delta) - 0.5<br/>for large errors"]
    
    SquaredLoss --> ClippedError["clipped_error"]
    LinearLoss --> ClippedError
    ClippedError --> Loss["tf.reduce_mean()<br/>Final Loss"]
```

Sources: [agents/deep_q.py:23-28]()

## Training Process and Minibatch Learning

The training process in `DeepQ` follows the standard DQN algorithm with experience replay and periodic target network updates:

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant DeepQ as "DeepQ Agent"
    participant Experience as "Experience Replay"
    participant PredNet as "Prediction Network" 
    participant TargetNet as "Target Network"
    participant TFSess as "TensorFlow Session"
    
    Env->>DeepQ: "observation, reward, terminal"
    DeepQ->>DeepQ: "observe()"
    DeepQ->>Experience: "add(observation, reward, action, terminal)"
    
    alt "Training Frequency Reached"
        DeepQ->>Experience: "sample() minibatch"
        Experience-->>DeepQ: "s_t, action, reward, s_t_plus_1, terminal"
        
        alt "Double Q-Learning"
            DeepQ->>PredNet: "calc_actions(s_t_plus_1)"
            DeepQ->>TargetNet: "calc_outputs_with_idx()"
        else "Standard DQN"
            DeepQ->>TargetNet: "calc_max_outputs(s_t_plus_1)"
        end
        
        DeepQ->>DeepQ: "Calculate target_q_t"
        DeepQ->>TFSess: "Run optimization step"
        TFSess-->>DeepQ: "q_t, loss"
    end
    
    alt "Target Update Frequency"
        DeepQ->>TargetNet: "Copy weights from PredNet"
    end
```

Sources: [agents/deep_q.py:50-66](), [agents/deep_q.py:68-93]()

## Optimization Configuration

The `DeepQ` agent uses RMSProp optimization with several important configuration options:

### Learning Rate Scheduling

The learning rate decays exponentially over training steps:

| Parameter | Default Configuration |
|-----------|----------------------|
| Base Learning Rate | `learning_rate` from config |
| Minimum Learning Rate | `learning_rate_minimum` |
| Decay Rate | `learning_rate_decay` |
| Decay Steps | `learning_rate_decay_step` |

### Gradient Clipping

When `max_grad_norm` is specified, gradients are clipped to prevent exploding gradients:

```mermaid
graph TD
    Optimizer["RMSProp Optimizer<br/>momentum=0.95, epsilon=0.01"]
    
    GradCheck{"max_grad_norm<br/>specified?"}
    Optimizer --> GradCheck
    
    GradCheck -->|Yes| ComputeGrads["compute_gradients()"]
    GradCheck -->|No| DirectMin["minimize(loss)"]
    
    ComputeGrads --> ClipGrads["tf.clip_by_norm()<br/>for each gradient"]
    ClipGrads --> ApplyGrads["apply_gradients()"]
    
    ApplyGrads --> OptimOp["self.optim"]
    DirectMin --> OptimOp
```

Sources: [agents/deep_q.py:38-48]()

## Double Q-Learning Implementation

The `DeepQ` class supports both standard DQN and Double DQN algorithms, controlled by the `double_q` configuration flag:

### Standard DQN
```
target_q_t = (1 - terminal) * discount_r * max_q_t_plus_1 + reward
```

### Double DQN  
```
pred_action = pred_network.calc_actions(s_t_plus_1)
q_t_plus_1_with_pred_action = target_network.calc_outputs_with_idx(s_t_plus_1, pred_action)
target_q_t = (1 - terminal) * discount_r * q_t_plus_1_with_pred_action + reward
```

The Double DQN approach decouples action selection (using the prediction network) from Q-value estimation (using the target network), reducing overestimation bias.

Sources: [agents/deep_q.py:76-85]()

## Integration with Agent Base Class

The `DeepQ` class inherits core functionality from the `Agent` base class and overrides specific methods:

| Method | Source | Purpose |
|--------|--------|---------|
| `__init__()` | DeepQ | Extends Agent initialization with TF graph setup |
| `observe()` | DeepQ | Adds experience replay and triggers training |
| `train()` | Agent | Inherited training loop orchestration |
| `predict()` | Agent | Inherited ε-greedy action selection |

The `observe()` method is the key integration point, handling:
1. Reward clipping: `reward = max(self.min_r, min(self.max_r, reward))`
2. History and experience updates
3. Conditional training based on `t_learn_start` and `t_train_freq`
4. Target network updates based on `t_target_q_update_freq`

Sources: [agents/deep_q.py:50-66](), [agents/agent.py:61-94]()

---

