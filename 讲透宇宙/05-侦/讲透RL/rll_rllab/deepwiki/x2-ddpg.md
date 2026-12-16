<!-- source: DeepWiki mcp.deepwiki.com · repo rll/rllab · extra page DDPG · fetched 2026-11-13 -->

# DDPG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rllab/algos/ddpg.py](rllab/algos/ddpg.py)

</details>



## Purpose and Scope

This document describes the Deep Deterministic Policy Gradient (DDPG) algorithm as implemented in rllab. DDPG is an off-policy actor-critic algorithm designed for continuous action spaces. This page covers the implementation details, algorithm components, usage, and training process. For information about other policy gradient methods such as TRPO, see [TRPO and Policy Gradient Methods](#3.3.1). For information about evolutionary methods, see [Evolutionary Methods](#3.3.3).

## Algorithm Overview

DDPG combines elements from Deep Q-Networks (DQN) and deterministic policy gradients to handle continuous action spaces effectively. It uses two neural networks:

1. **Actor (Policy)** - Determines actions given observations
2. **Critic (Q-function)** - Evaluates state-action pairs

A key characteristic of DDPG is the use of target networks for both actor and critic to improve training stability, and an experience replay buffer to break correlations between consecutive training samples.

### DDPG Architecture

```mermaid
graph TD
    Observation["Observation"] --> PolicyNetwork["Policy Network (Actor)"]
    PolicyNetwork --> Action["Action"]
    Observation --> QNetwork["Q Network (Critic)"]
    Action --> QNetwork
    QNetwork --> QValue["Q Value"]
    
    Observation --> TargetPolicyNetwork["Target Policy Network"]
    TargetPolicyNetwork --> TargetAction["Target Action"]
    Observation --> TargetQNetwork["Target Q Network"]
    TargetAction --> TargetQNetwork
    TargetQNetwork --> TargetQValue["Target Q Value"]
    
    PolicyNetwork -. "Soft Update τ" .-> TargetPolicyNetwork
    QNetwork -. "Soft Update τ" .-> TargetQNetwork
```

Sources: [rllab/algos/ddpg.py:268-329]()

## Implementation in rllab

The DDPG algorithm is implemented in the `DDPG` class which inherits from `RLAlgorithm`.

### Class Structure

```mermaid
graph TD
    RLAlgorithm["RLAlgorithm"] --> DDPG["DDPG"]
    DDPG --> SimpleReplayPool["SimpleReplayPool"]
    DDPG -- "uses" --> Environment["Environment"]
    DDPG -- "uses" --> Policy["Policy"]
    DDPG -- "uses" --> QFunction["Q Function"]
    DDPG -- "uses" --> ExplorationStrategy["Exploration Strategy"]
```

Sources: [rllab/algos/ddpg.py:84-87](), [rllab/algos/ddpg.py:144-147]()

### Key Components

1. **DDPG Class** - Main algorithm implementation that handles initialization, training, and evaluation
2. **SimpleReplayPool** - Experience replay buffer that stores observations, actions, rewards, and terminal flags
3. **Target Networks** - Copies of policy and Q-function networks that are slowly updated for stability

Sources: [rllab/algos/ddpg.py:25-82](), [rllab/algos/ddpg.py:269-272]()

## Usage Guide

### Required Components

To use DDPG, you need to provide:

1. **Environment** - The reinforcement learning environment
2. **Policy** - A deterministic policy network (actor)
3. **Q Function** - A Q-function network (critic)
4. **Exploration Strategy** - Strategy for exploring the environment (e.g., OrnsteinUhlenbeckActionNoise)

### Configuration Parameters

The `DDPG` class accepts numerous configuration parameters that control the algorithm's behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `batch_size` | Number of samples per minibatch | 32 |
| `n_epochs` | Number of training epochs | 200 |
| `epoch_length` | Timesteps per epoch | 1000 |
| `min_pool_size` | Minimum replay pool size to start training | 10000 |
| `replay_pool_size` | Size of experience replay pool | 1000000 |
| `discount` | Reward discount factor | 0.99 |
| `max_path_length` | Maximum path length | 250 |
| `soft_target_tau` | Interpolation parameter for soft target updates | 0.001 |
| `qf_learning_rate` | Learning rate for Q-function | 1e-3 |
| `policy_learning_rate` | Learning rate for policy | 1e-4 |
| `n_updates_per_sample` | Updates per new sample | 1 |

Sources: [rllab/algos/ddpg.py:89-143]()

## Training Process

The training process in DDPG follows these steps:

```mermaid
graph TD
    Init["Initialize networks and replay buffer"] --> StartWorker["Start worker (parallel sampler)"]
    StartWorker --> InitOpt["Initialize optimization variables"]
    InitOpt --> TrainingLoop["For each epoch"]
    
    TrainingLoop --> EpochLoop["For each timestep in epoch"]
    EpochLoop --> GetAction["Get action with exploration"]
    GetAction --> TakeAction["Take action in environment"]
    TakeAction --> Store["Store transition in replay buffer"]
    
    Store --> CheckSize{"Pool size >= min_pool_size?"}
    CheckSize -- "Yes" --> UpdateNetworks["Update networks"]
    CheckSize -- "No" --> NextStep["Next timestep"]
    UpdateNetworks --> NextStep
    
    NextStep -- "End of epoch" --> Evaluate["Evaluate policy"]
    Evaluate --> SaveParams["Save parameters"]
    SaveParams --> NextEpoch["Next epoch"]
    NextEpoch --> EpochLoop
```

Sources: [rllab/algos/ddpg.py:193-266]()

### Training Loop Details

The training loop in DDPG consists of alternating between:

1. **Data Collection** - Running the policy with exploration to collect experiences
2. **Policy/Q-function Updates** - Using minibatches from the replay buffer to update networks
3. **Target Updates** - Soft-updating target networks using the formula:
   ```
   target_params = (1 - τ) * target_params + τ * current_params
   ```

Sources: [rllab/algos/ddpg.py:212-258](), [rllab/algos/ddpg.py:355-360]()

## Implementation Details

### Experience Replay

The `SimpleReplayPool` class implements the experience replay buffer with the following methods:

1. `add_sample` - Adds a transition to the buffer
2. `random_batch` - Samples a random batch of transitions for training

The buffer uses a circular structure to maintain a fixed-size pool of the most recent experiences.

Sources: [rllab/algos/ddpg.py:25-82]()

### Network Updates

The DDPG implementation in rllab uses these update steps:

1. **Q-function Update**: Minimize the mean squared error between the current Q-value and the target:
   ```
   target = reward + discount * Q_target(next_observation, π_target(next_observation))
   ```

2. **Policy Update**: Maximize the expected Q-value by updating the policy in the direction of the Q-function gradient:
   ```
   maximize Q(observation, π(observation))
   ```

Sources: [rllab/algos/ddpg.py:292-322](), [rllab/algos/ddpg.py:331-366]()

### Soft Target Updates

The target networks are updated using soft updates with the parameter `soft_target_tau`:
```
target_policy.params = (1 - tau) * target_policy.params + tau * policy.params
target_qf.params = (1 - tau) * target_qf.params + tau * qf.params
```

These gradual updates help stabilize training.

Sources: [rllab/algos/ddpg.py:355-360]()

## Evaluation and Logging

After each epoch, DDPG evaluates the current policy by:

1. Collecting new trajectories with the current policy (without exploration noise)
2. Computing average returns, discounted returns, and other metrics
3. Logging results for monitoring and visualization

The evaluation metrics include:
- Average, standard deviation, max, and min returns
- Average Q losses and policy surrogate losses
- Average Q values and target values
- Parameter norms for regularization

Sources: [rllab/algos/ddpg.py:367-440]()

## Visualization

If plotting is enabled, DDPG can visualize policy performance after each evaluation. This is controlled by the `plot` and `pause_for_plot` parameters.

Sources: [rllab/algos/ddpg.py:442-444]()

---

