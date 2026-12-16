<!-- source: DeepWiki mcp.deepwiki.com · repo michaelnny/deep_rl_zoo · extra page QR-DQN (Quantile Regression DQN) · fetched 2026-12-07 -->

# QR-DQN (Quantile Regression DQN)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_rl_zoo/double_dqn/run_classic.py](deep_rl_zoo/double_dqn/run_classic.py)
- [deep_rl_zoo/dqn/run_classic.py](deep_rl_zoo/dqn/run_classic.py)
- [deep_rl_zoo/drqn/run_classic.py](deep_rl_zoo/drqn/run_classic.py)
- [deep_rl_zoo/iqn/run_classic.py](deep_rl_zoo/iqn/run_classic.py)
- [deep_rl_zoo/prioritized_dqn/run_classic.py](deep_rl_zoo/prioritized_dqn/run_classic.py)
- [deep_rl_zoo/qr_dqn/run_classic.py](deep_rl_zoo/qr_dqn/run_classic.py)

</details>



## Purpose and Scope

This document describes the QR-DQN (Quantile Regression Deep Q-Network) algorithm implementation in the Deep RL Zoo codebase. QR-DQN is a distributional reinforcement learning algorithm that models the full distribution of returns using quantile regression, rather than just the expected value. This page covers the network architectures, agent implementation, quantile regression loss function, and training workflow specific to QR-DQN.

For information about other distributional RL algorithms, see [C51 DQN](#3.3.1) and [IQN](#3.3.3). For basic DQN concepts, see [DQN Implementation](#3.1.1).

**Sources:** [deep_rl_zoo/qr_dqn/run_classic.py:15-17]()

---

## Algorithm Overview

QR-DQN extends DQN by representing the value distribution as a set of fixed quantiles rather than a single expected value. Unlike C51 which uses a categorical distribution with fixed support locations, QR-DQN learns the quantile values directly through quantile regression. The algorithm predicts N quantile values for each action, where each quantile represents a specific percentile of the return distribution.

The key innovation is the use of quantile regression with the asymmetric Huber loss, which allows the network to learn the full return distribution without pre-specifying support bounds. For action selection, QR-DQN averages the quantile values to obtain Q-values.

**Key characteristics:**
- Models return distribution using fixed quantile locations (τ values)
- Learns quantile values (θ values) through quantile regression
- Uses asymmetric Huber loss for robust optimization
- Typically uses 31-201 quantiles
- Employs prioritized experience replay

**Sources:** [deep_rl_zoo/qr_dqn/run_classic.py:16-17](), [deep_rl_zoo/qr_dqn/run_classic.py:114-115]()

---

## Network Architectures

### QRDqnMlpNet and QRDqnConvNet

QR-DQN uses specialized network architectures that output a distribution over quantiles for each action. The networks take a state as input and produce a tensor of shape `[batch_size, num_quantiles, num_actions]`, where each value represents a specific quantile of the return distribution for that action.

```mermaid
graph TB
    subgraph "QR-DQN Network Architecture"
        Input["State Input<br/>(vector or image)"]
        
        Backbone["Feature Extraction<br/>MLP: Linear layers<br/>CNN: NatureCnnBackboneNet"]
        
        QuantileHead["Quantile Head<br/>Linear(hidden → num_quantiles × num_actions)"]
        
        Reshape["Reshape<br/>[batch, num_quantiles, num_actions]"]
        
        Output["Network Output<br/>q_dist: quantile values<br/>q_values: mean across quantiles"]
    end
    
    Input --> Backbone
    Backbone --> QuantileHead
    QuantileHead --> Reshape
    Reshape --> Output
    
    subgraph "Fixed Quantile Locations"
        TauCompute["τ_i = (i + 0.5) / N<br/>for i = 0, 1, ..., N-1"]
        TauValues["τ ∈ [0, 1]<br/>Uniformly spaced"]
    end
    
    TauCompute --> TauValues
    TauValues -.used in loss.-> Output
```

**Network Outputs:**

| Field | Shape | Description |
|-------|-------|-------------|
| `q_dist` | `[batch, num_quantiles, num_actions]` | Predicted quantile values for each action |
| `q_values` | `[batch, num_actions]` | Mean of quantiles (used for action selection) |
| `quantiles` | `[num_quantiles]` | Fixed quantile locations (τ values) |

**Sources:** [deep_rl_zoo/qr_dqn/run_classic.py:26](), [deep_rl_zoo/qr_dqn/run_classic.py:117](), [deep_rl_zoo/qr_dqn/run_classic.py:122-126]()

---

## Quantile Computation

QR-DQN uses uniformly spaced quantile locations across the range [0, 1]. These quantile locations (τ values) are fixed throughout training and represent the cumulative probability thresholds for the return distribution.

```mermaid
graph LR
    subgraph "Quantile Location Calculation"
        NumQuant["num_quantiles = 31<br/>(default)"]
        
        Index["i = 0, 1, 2, ..., 30"]
        
        Formula["τ_i = (i + 0.5) / 31"]
        
        Examples["Examples:<br/>τ_0 = 0.5/31 ≈ 0.016<br/>τ_15 = 15.5/31 ≈ 0.5<br/>τ_30 = 30.5/31 ≈ 0.984"]
    end
    
    NumQuant --> Index
    Index --> Formula
    Formula --> Examples
```

The midpoint offset (0.5) ensures that quantiles are centered within their probability intervals, avoiding the boundaries at 0 and 1.

**Sources:** [deep_rl_zoo/qr_dqn/run_classic.py:114-115]()

---

## Agent Implementation

### QRDqn Agent Class

The `QRDqn` agent implements the complete training logic for QR-DQN, including action selection, learning updates, and target network synchronization.

```mermaid
graph TB
    subgraph "QRDqn Agent Components"
        Network["Online Network<br/>QRDqnMlpNet or QRDqnConvNet"]
        TargetNet["Target Network<br/>(copy of online network)"]
        Optimizer["Adam Optimizer"]
        
        Replay["PrioritizedReplay<br/>Experience buffer"]
        Accumulator["TransitionAccumulator<br/>Build transitions"]
        
        EpsilonSchedule["LinearSchedule<br/>Exploration epsilon decay"]
    end
    
    subgraph "Agent Methods"
        Step["step(timestep, is_training)<br/>→ action"]
        Reset["reset()<br/>Clear episode state"]
        
        LearnMethod["_learn()<br/>Sample batch & update"]
        LossCompute["_compute_quantile_huber_loss()<br/>Calculate TD errors"]
        TargetUpdate["_update_target_network()<br/>Periodic sync"]
    end
    
    Network --> Step
    EpsilonSchedule --> Step
    
    Step --> Accumulator
    Accumulator --> Replay
    
    Replay --> LearnMethod
    Network --> LearnMethod
    TargetNet --> LearnMethod
    
    LearnMethod --> LossCompute
    LossCompute --> Optimizer
    
    LearnMethod --> TargetUpdate
    Network -.copy weights.-> TargetNet
```

**Key Agent Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `network` | `QRDqnMlpNet/QRDqnConvNet` | Online network for action selection and learning |
| `optimizer` | `torch.optim.Optimizer` | Network optimizer (typically Adam) |
| `replay` | `PrioritizedReplay` | Experience replay buffer with prioritization |
| `quantiles` | `torch.Tensor` | Fixed quantile locations (τ values) |
| `huber_param` | `float` | Huber loss threshold parameter (κ) |
| `batch_size` | `int` | Number of transitions per update |
| `target_net_update_interval` | `int` | Steps between target network updates |
| `discount` | `float` | Discount factor (γ) |

**Sources:** [deep_rl_zoo/qr_dqn/run_classic.py:154-172]()

---

## Quantile Huber Loss

QR-DQN uses a quantile regression loss function that combines asymmetric weighting (based on quantile locations) with Huber loss for robustness. The loss encourages the network to learn quantile values such that a proportion τ of returns are below the predicted quantile θ(s, a, τ).

### Loss Formulation

```mermaid
graph TB
    subgraph "Quantile Huber Loss Computation"
        Predictions["Online Network Quantiles<br/>θ(s_t, a_t, τ_i)"]
        
        Targets["Target Quantiles<br/>r + γ × θ'(s_{t+1}, a*, τ_j)"]
        
        TDError["TD Error<br/>δ_ij = Target_j - Prediction_i"]
        
        HuberLoss["Huber Loss<br/>ρ_κ(δ) = {<br/>  0.5 × δ² if |δ| ≤ κ<br/>  κ × (|δ| - 0.5κ) otherwise<br/>}"]
        
        AsymWeight["Asymmetric Weight<br/>|τ_i - 1{δ_ij < 0}|"]
        
        QuantileLoss["Quantile Huber Loss<br/>L = Σ_i Σ_j w_ij × ρ_κ(δ_ij)"]
        
        PriorityUpdate["Update Priorities<br/>p ∝ mean(|δ_ij|)^α"]
    end
    
    Predictions --> TDError
    Targets --> TDError
    
    TDError --> HuberLoss
    TDError --> AsymWeight
    
    HuberLoss --> QuantileLoss
    AsymWeight --> QuantileLoss
    
    TDError --> PriorityUpdate
```

**Loss Properties:**
- **Asymmetric:** Penalizes over-prediction differently than under-prediction based on τ
- **Robust:** Huber loss reduces sensitivity to outliers compared to squared loss
- **Quantile-specific:** Each quantile learns independently with its own τ value

**Hyperparameters:**
- `huber_param` (κ): Threshold for switching between squared and linear loss (default: 1.0)
- `priority_exponent` (α): Controls prioritization strength (default: 0.6)

**Sources:** [deep_rl_zoo/qr_dqn/run_classic.py:58](), [deep_rl_zoo/qr_dqn/run_classic.py:52](), [deep_rl_zoo/qr_dqn/run_classic.py:169]()

---

## Training Workflow

### Single-Thread Training Pipeline

QR-DQN uses single-threaded training with the standard DQN training loop. The workflow includes environment interaction, transition storage, batch sampling, loss computation, and periodic target network updates.

```mermaid
graph TB
    subgraph "Training Components Initialization"
        EnvCreate["create_classic_environment()<br/>CartPole, LunarLander, etc."]
        
        NetCreate["QRDqnMlpNet<br/>(state_dim, action_dim, quantiles)"]
        
        OptimCreate["Adam Optimizer<br/>lr = 0.0001"]
        
        ReplayCreate["PrioritizedReplay<br/>capacity, priority_exponent"]
        
        AgentCreate["QRDqn Agent<br/>network, optimizer, replay, quantiles"]
        
        EvalCreate["EpsilonGreedyActor<br/>eval_epsilon = 0.01"]
    end
    
    subgraph "Training Loop"
        Observe["Observe state s_t"]
        
        Forward["network(s_t)<br/>→ q_values"]
        
        Action["ε-greedy action selection<br/>argmax Q or random"]
        
        Execute["env.step(action)<br/>→ r_t, s_{t+1}, done"]
        
        Store["accumulator.step()<br/>replay.add()"]
        
        CheckReplay{"replay.size ><br/>min_replay_size?"}
        
        Sample["replay.sample(batch_size)<br/>→ transitions, weights, indices"]
        
        ComputeLoss["Compute quantile Huber loss<br/>TD errors for all quantiles"]
        
        Backward["loss.backward()<br/>optimizer.step()"]
        
        UpdatePriorities["replay.update_priorities()<br/>indices, priorities"]
        
        TargetSync{"step % update_interval<br/>== 0?"}
        
        CopyWeights["target_net.load_state_dict()<br/>online_net.state_dict()"]
    end
    
    EnvCreate --> Observe
    NetCreate --> AgentCreate
    OptimCreate --> AgentCreate
    ReplayCreate --> AgentCreate
    AgentCreate --> Observe
    
    Observe --> Forward
    Forward --> Action
    Action --> Execute
    Execute --> Store
    
    Store --> CheckReplay
    CheckReplay -->|Yes| Sample
    CheckReplay -->|No| Observe
    
    Sample --> ComputeLoss
    ComputeLoss --> Backward
    Backward --> UpdatePriorities
    
    UpdatePriorities --> TargetSync
    TargetSync -->|Yes| CopyWeights
    TargetSync -->|No| Observe
    CopyWeights --> Observe
```

**Training Steps:**

1. **Environment Interaction:** Agent selects actions using ε-greedy policy based on mean Q-values
2. **Transition Storage:** Experiences stored in prioritized replay buffer
3. **Batch Sampling:** Sample transitions with priority-based sampling
4. **Loss Computation:** Calculate quantile Huber loss across all quantile pairs
5. **Network Update:** Backpropagate and update online network parameters
6. **Priority Update:** Update replay priorities based on mean TD errors
7. **Target Sync:** Periodically copy online network weights to target network

**Sources:** [deep_rl_zoo/qr_dqn/run_classic.py:84-201](), [deep_rl_zoo/qr_dqn/run_classic.py:188-201]()

---

## Configuration and Hyperparameters

### Default Configuration for Classic Control

The following table shows the default hyperparameters used for QR-DQN on classic control tasks:

| Hyperparameter | Default Value | Description |
|----------------|---------------|-------------|
| **Environment** | | |
| `environment_name` | `'CartPole-v1'` | Classic control task name |
| **Replay Buffer** | | |
| `replay_capacity` | `100000` | Maximum replay buffer size |
| `min_replay_size` | `10000` | Minimum size before learning starts |
| `priority_exponent` | `0.6` | Prioritization strength (α) |
| `importance_sampling_exponent` | `0.4 → 1.0` | IS correction (β), linearly annealed |
| `normalize_weights` | `True` | Normalize importance sampling weights |
| **Network** | | |
| `learning_rate` | `0.0001` | Adam optimizer learning rate |
| `batch_size` | `64` | Number of transitions per update |
| `num_quantiles` | `31` | Number of quantile values to predict |
| **QR-DQN Specific** | | |
| `huber_param` | `1.0` | Huber loss threshold parameter (κ) |
| **RL Algorithm** | | |
| `discount` | `0.99` | Discount factor (γ) |
| `learn_interval` | `2` | Steps between network updates |
| `target_net_update_interval` | `100` | Updates between target network syncs |
| **Exploration** | | |
| `exploration_epsilon_begin` | `1.0` | Initial ε-greedy exploration rate |
| `exploration_epsilon_end` | `0.05` | Final exploration rate |
| `exploration_epsilon_decay_step` | `100000` | Steps to decay exploration |
| `eval_exploration_epsilon` | `0.01` | Fixed exploration during evaluation |
| **Training** | | |
| `num_iterations` | `2` | Number of train/eval cycles |
| `num_train_steps` | `500000` | Environment steps per iteration |
| `num_eval_steps` | `20000` | Evaluation steps per iteration |
| **Optimization** | | |
| `clip_grad` | `False` | Whether to clip gradients |
| `max_grad_norm` | `0.5` | Maximum gradient norm when clipping |

**Command-Line Usage:**

```bash
# Train QR-DQN on CartPole
python -m deep_rl_zoo.qr_dqn.run_classic \
    --environment_name=CartPole-v1 \
    --num_iterations=5 \
    --num_quantiles=51

# Train on LunarLander with custom hyperparameters
python -m deep_rl_zoo.qr_dqn.run_classic \
    --environment_name=LunarLander-v2 \
    --learning_rate=0.0005 \
    --huber_param=0.5 \
    --num_quantiles=31
```

**Sources:** [deep_rl_zoo/qr_dqn/run_classic.py:36-81]()

---

## Evaluation and Monitoring

### Evaluation Agent

QR-DQN uses the standard `EpsilonGreedyActor` for evaluation, which selects actions by taking the mean of quantile values to obtain Q-values, then applying ε-greedy selection with a small fixed epsilon.

```mermaid
graph LR
    subgraph "Evaluation Flow"
        State["Environment State"]
        
        NetworkEval["network(state)<br/>→ network_output"]
        
        QValues["q_values = mean(q_dist, dim=quantiles)"]
        
        ActionSelect["ε-greedy selection<br/>ε = 0.01"]
        
        Execute["Execute in environment"]
    end
    
    State --> NetworkEval
    NetworkEval --> QValues
    QValues --> ActionSelect
    ActionSelect --> Execute
```

### Statistics Tracking

The training system logs the following metrics to TensorBoard and CSV:

**Episode-Level Metrics:**
- Episode return
- Episode steps
- Episodes completed

**Training Metrics:**
- Loss value (quantile Huber loss)
- Mean Q-values
- Target Q-values
- Learning rate
- Exploration epsilon

**Performance Metrics:**
- Steps per second (throughput)
- Evaluation returns
- Evaluation episode lengths

**Sources:** [deep_rl_zoo/qr_dqn/run_classic.py:174-181](), [deep_rl_zoo/qr_dqn/run_classic.py:188-201]()

---

## File Organization

The QR-DQN implementation follows the standard structure used across all DQN variants:

```
deep_rl_zoo/qr_dqn/
├── agent.py              # QRDqn agent class implementation
├── run_atari.py          # Training script for Atari environments
└── run_classic.py        # Training script for classic control

deep_rl_zoo/networks/value.py
├── QRDqnMlpNet           # MLP network for vector observations
└── QRDqnConvNet          # CNN network for image observations
```

**Key Files:**
- [deep_rl_zoo/qr_dqn/agent.py](): Core QR-DQN agent implementation
- [deep_rl_zoo/qr_dqn/run_classic.py](): Entry point for classic control training
- [deep_rl_zoo/qr_dqn/run_atari.py](): Entry point for Atari training
- [deep_rl_zoo/networks/value.py](): Network architectures including `QRDqnMlpNet` and `QRDqnConvNet`

**Sources:** [deep_rl_zoo/qr_dqn/run_classic.py:1-206]()

---

## Comparison with Related Algorithms

QR-DQN differs from other distributional RL algorithms in how it represents the return distribution:

| Algorithm | Distribution Type | Fixed Elements | Learned Elements | Loss Function |
|-----------|------------------|----------------|------------------|---------------|
| **C51** | Categorical | Support locations (z) | Probabilities (p) | Cross-entropy |
| **QR-DQN** | Quantile | Quantile locations (τ) | Quantile values (θ) | Quantile Huber |
| **IQN** | Implicit Quantile | None | Quantile function | Quantile Huber |

**Advantages of QR-DQN:**
- No need to specify support bounds (unlike C51)
- More flexible than C51 for heavy-tailed distributions
- Simpler than IQN (fixed quantile locations)
- Direct risk-sensitive policy evaluation possible

**Trade-offs:**
- More computationally expensive than standard DQN
- Requires more quantiles than C51 atoms for similar performance
- Less flexible than IQN's continuous quantile sampling

**Sources:** [deep_rl_zoo/qr_dqn/run_classic.py:16-17](), [deep_rl_zoo/qr_dqn/run_classic.py:114-115]()

---

