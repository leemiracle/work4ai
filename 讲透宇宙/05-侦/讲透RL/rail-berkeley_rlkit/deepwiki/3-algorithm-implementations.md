<!-- source: DeepWiki mcp.deepwiki.com · repo rail-berkeley/rlkit · page 3 Algorithm Implementations · fetched 2026-11-13 -->

# Algorithm Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlkit/data_management/obs_dict_replay_buffer.py](rlkit/data_management/obs_dict_replay_buffer.py)
- [rlkit/samplers/rollout_functions.py](rlkit/samplers/rollout_functions.py)
- [rlkit/torch/her/__init__.py](rlkit/torch/her/__init__.py)
- [rlkit/torch/her/her.py](rlkit/torch/her/her.py)
- [rlkit/torch/sac/sac.py](rlkit/torch/sac/sac.py)
- [rlkit/torch/td3/td3.py](rlkit/torch/td3/td3.py)

</details>



## Purpose and Scope

This page provides an overview of the various reinforcement learning algorithms implemented in RLkit. It examines the core implementation details, architecture patterns, and interactions between different algorithm components. For information about the base framework that these algorithms build upon, see [Core Framework](#2), and for details about data collection mechanisms used by these algorithms, see [Data Collection and Management](#4).

## Algorithm Architecture Overview

RLkit implements a variety of modern reinforcement learning algorithms within a unified framework. Each algorithm follows a consistent pattern where the core learning logic is encapsulated in a `Trainer` class, which is then used by the appropriate algorithm class derived from either `OnlineRLAlgorithm` or `BatchRLAlgorithm`.

### Algorithm Implementation Architecture

The following diagram illustrates the architecture pattern used across algorithm implementations in RLkit:

```mermaid
flowchart TD
    subgraph "Framework Classes"
        BaseRLAlgo["BaseRLAlgorithm"]
        OnlineRLAlgo["OnlineRLAlgorithm"]
        BatchRLAlgo["BatchRLAlgorithm"]
        TorchTrainer["TorchTrainer<br>(Abstract Base)"]
    end
    
    subgraph "Algorithm Implementations"
        SACTrainer["SACTrainer"]
        TD3Trainer["TD3Trainer"]
        DQNTrainer["DQNTrainer"]
        HERTrainer["HERTrainer"]
        IQLTrainer["IQLTrainer"]
        
        SAC["SAC Algorithm"]
        TD3["TD3 Algorithm"]
        DQN["DQN Algorithm"]
        HER["HER + Base Algo"]
        IQL["IQL Algorithm"]
    end
    
    BaseRLAlgo --> OnlineRLAlgo
    BaseRLAlgo --> BatchRLAlgo
    TorchTrainer --> SACTrainer
    TorchTrainer --> TD3Trainer
    TorchTrainer --> DQNTrainer
    TorchTrainer --> IQLTrainer
    TorchTrainer --> HERTrainer
    
    SACTrainer -- "used by" --> SAC
    TD3Trainer -- "used by" --> TD3
    DQNTrainer -- "used by" --> DQN
    IQLTrainer -- "used by" --> IQL
    HERTrainer -- "used by" --> HER
    
    OnlineRLAlgo -- "extended by" --> SAC
    OnlineRLAlgo -- "extended by" --> TD3
    OnlineRLAlgo -- "extended by" --> DQN
    BatchRLAlgo -- "extended by" --> IQL
    
    HERTrainer -- "wraps" --> SACTrainer
```

Sources: [rlkit/torch/sac/sac.py:21-264](), [rlkit/torch/td3/td3.py:13-196](), [rlkit/torch/her/her.py:6-30]()

## Key Components and Interactions

Each algorithm in RLkit consists of several key components that interact to implement the specific learning approach:

```mermaid
flowchart TB
    subgraph "Algorithm Components"
        Networks["Neural Networks<br>(Policy, Q-functions)"]
        Trainer["Algorithm Trainer<br>(e.g., SACTrainer)"]
        ReplayBuffer["Replay Buffer"]
        DataCollector["Data Collector"]
        Env["Environment"]
    end
    
    Networks -- "optimized by" --> Trainer
    Trainer -- "samples from" --> ReplayBuffer
    DataCollector -- "collects data using" --> Networks
    DataCollector -- "interacts with" --> Env
    DataCollector -- "stores transitions in" --> ReplayBuffer
    Networks -- "used to collect data" --> DataCollector
```

Sources: [rlkit/torch/sac/sac.py:46-93](), [rlkit/torch/td3/td3.py:42-73]()

## Major Algorithm Implementations

### Soft Actor-Critic (SAC)

SAC is an off-policy maximum entropy RL algorithm that optimizes a stochastic policy with entropy regularization. It uses twin Q-functions to mitigate overestimation bias.

#### Implementation Details:

The SAC implementation consists of:

1. `SACTrainer` class:
   - Manages policy and Q-function networks
   - Performs entropy-regularized updates
   - Optionally implements automatic entropy tuning

2. Main components:
   - Policy network (with Gaussian distribution output)
   - Twin Q-functions (QF1 and QF2)
   - Target networks for stable learning

```mermaid
classDiagram
    class TorchTrainer {
        <<abstract>>
        +train_from_torch(batch)
        +networks
    }
    
    class SACTrainer {
        -policy
        -qf1, qf2
        -target_qf1, target_qf2
        -log_alpha
        +compute_loss(batch)
        +train_from_torch(batch)
        +update_target_networks()
    }
    
    class SACLosses {
        +policy_loss
        +qf1_loss
        +qf2_loss
        +alpha_loss
    }
    
    TorchTrainer <|-- SACTrainer
    SACTrainer -- SACLosses : returns
```

#### Training Flow:

1. Sample batch from replay buffer
2. Compute policy and critic losses
3. Update alpha (if automatic entropy tuning is enabled)
4. Update policy and critics
5. Soft update target networks

Key SAC parameters include:
- `discount`: Discount factor for future rewards
- `reward_scale`: Scaling factor for rewards
- `use_automatic_entropy_tuning`: Whether to adjust entropy coefficient automatically
- `target_entropy`: Target entropy for automatic tuning

Sources: [rlkit/torch/sac/sac.py:21-96](), [rlkit/torch/sac/sac.py:142-221]()

### Twin Delayed DDPG (TD3)

TD3 is an improvement over DDPG that addresses function approximation errors by using twin critics, target policy smoothing, and delayed policy updates.

#### Implementation Details:

The TD3 implementation consists of:

1. `TD3Trainer` class:
   - Manages deterministic policy and Q-function networks
   - Implements target policy smoothing through noise addition
   - Performs delayed policy updates

2. Main components:
   - Deterministic policy network
   - Twin Q-functions
   - Target networks for all three

Key TD3 parameters:
- `target_policy_noise`: Standard deviation of noise added to target actions
- `target_policy_noise_clip`: Maximum value of noise added to target actions
- `policy_and_target_update_period`: Frequency of policy updates relative to critic updates

Sources: [rlkit/torch/td3/td3.py:13-196]()

### Hindsight Experience Replay (HER)

HER is a technique for learning from sparse rewards by retroactively relabeling goals in trajectories. It works with goal-conditioned environments and policies.

#### Implementation Details:

The HER implementation in RLkit follows a wrapper pattern:

1. `HERTrainer` wraps another trainer (e.g., SACTrainer):
   - Preprocesses batches by concatenating observations and goals
   - Delegates actual training to the base trainer

2. `ObsDictRelabelingBuffer` handles goal relabeling:
   - Stores trajectories with original goals
   - During sampling, replaces goals with:
     - Goals from the same trajectory (future strategy)
     - Goals from the environment
     - Goals from other rollouts

```mermaid
flowchart TD
    subgraph "HER Components"
        HERTrainer["HERTrainer"]
        BaseTrainer["Base Trainer<br>(e.g., SACTrainer)"]
        RelabelBuffer["ObsDictRelabelingBuffer"]
        PathCollector["GoalConditionedPathCollector"]
    end
    
    HERTrainer -- "wraps" --> BaseTrainer
    HERTrainer -- "samples from" --> RelabelBuffer
    PathCollector -- "collects trajectories for" --> RelabelBuffer
    RelabelBuffer -- "relabels goals in" --> HERTrainer
```

Key aspects of HER implementation:
- Goal relabeling strategies (future, random, environment goals)
- Custom replay buffer for dictionary observations
- Special rollout functions for goal-conditioned environments

Sources: [rlkit/torch/her/her.py:6-30](), [rlkit/data_management/obs_dict_replay_buffer.py:7-178](), [rlkit/samplers/rollout_functions.py:9-43]()

### Other Algorithm Implementations

RLkit also implements several other popular RL algorithms:

| Algorithm | Key Features | Implementation Details |
|-----------|--------------|------------------------|
| DQN | Value-based learning for discrete action spaces | Uses experience replay and target networks |
| IQL | Offline RL algorithm for learning from fixed datasets | Conservative value function updates |
| Skew-Fit | State-covering goal-directed exploration | VAE-based goal generation with skewed sampling |
| PEARL | Meta-RL algorithm for fast adaptation | Context-conditioned policies with latent variables |

## Common Implementation Patterns

Across all algorithm implementations, RLkit follows several design patterns:

1. **Trainer-Algorithm Separation**: Core learning logic is in Trainer classes, while Algorithm classes handle environment interaction.

2. **Loss Computation Separation**: Most trainers separate loss computation from optimization steps, enabling reuse and cleaner code.

3. **Parameterized Constructor**: Algorithms expose hyperparameters through constructor arguments with sensible defaults.

4. **Standardized Diagnostics**: All implementations track and report the same set of statistics for consistent evaluation.

5. **Network Snapshots**: Algorithms provide methods to get snapshots of learned networks for saving and deployment.

## Customizing and Extending Algorithms

To implement a new algorithm in RLkit:

1. Create a new Trainer class that extends `TorchTrainer`
2. Implement the `train_from_torch` method to define the learning update
3. Use either `OnlineRLAlgorithm` or `BatchRLAlgorithm` as the base class
4. Optionally create custom replay buffers or data collectors if needed

For modifying existing algorithms, consider:
- Subclassing the existing Trainer class
- Overriding specific methods like `compute_loss`
- Keeping the same interface to maintain compatibility with the framework

Sources: [rlkit/torch/sac/sac.py:95-128](), [rlkit/torch/sac/sac.py:238-264](), [rlkit/torch/td3/td3.py:172-196]()

---

