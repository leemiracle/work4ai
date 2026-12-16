<!-- source: DeepWiki mcp.deepwiki.com · repo yihaosun1124/OfflineRL-Kit · page 3 Core Concepts · fetched 2026-11-13 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [offlinerlkit/policy/__init__.py](offlinerlkit/policy/__init__.py)
- [offlinerlkit/policy/model_based/combo.py](offlinerlkit/policy/model_based/combo.py)
- [offlinerlkit/policy/model_free/bc.py](offlinerlkit/policy/model_free/bc.py)
- [offlinerlkit/policy_trainer/mb_policy_trainer.py](offlinerlkit/policy_trainer/mb_policy_trainer.py)

</details>



This document covers the fundamental concepts underlying OfflineRL-Kit's architecture, including offline reinforcement learning paradigms, policy hierarchies, training approaches, and data management. These concepts form the foundation for understanding how different algorithms are implemented and how they interact within the framework.

For specific algorithm implementations, see [Policy Implementations](#4). For detailed training infrastructure, see [Training Infrastructure](#5).

## Offline Reinforcement Learning Paradigm

Offline reinforcement learning differs from online RL by learning policies exclusively from pre-collected datasets without environment interaction during training. OfflineRL-Kit implements this paradigm through two primary approaches:

### Model-Free vs Model-Based Approaches

**Model-Free approaches** learn policies directly from the offline dataset without explicitly modeling environment dynamics. These methods focus on conservative policy updates to avoid distribution shift.

**Model-Based approaches** learn environment dynamics models from the offline data, then use these models to generate synthetic experience for policy training. This enables data augmentation but requires careful uncertainty estimation.

```mermaid
graph TB
    OfflineData["Offline Dataset<br/>(D4RL)"] 
    
    subgraph "Model-Free Path"
        MFBuffer["ReplayBuffer<br/>(Real Data Only)"]
        MFPolicy["Model-Free Policies<br/>CQLPolicy, IQLPolicy, EDACPolicy"]
        MFTrainer["MFPolicyTrainer"]
    end
    
    subgraph "Model-Based Path"
        RealBuffer["Real ReplayBuffer"]
        DynamicsModel["BaseDynamics<br/>EnsembleDynamics"]
        FakeBuffer["Fake ReplayBuffer<br/>(Synthetic Data)"]
        MBPolicy["Model-Based Policies<br/>RAMBOPolicy, MOBILEPolicy"]
        MBTrainer["MBPolicyTrainer"]
    end
    
    OfflineData --> MFBuffer
    OfflineData --> RealBuffer
    
    MFBuffer --> MFPolicy
    MFPolicy --> MFTrainer
    
    RealBuffer --> DynamicsModel
    DynamicsModel --> FakeBuffer
    RealBuffer --> MBPolicy
    FakeBuffer --> MBPolicy
    MBPolicy --> MBTrainer
```

Sources: [README.md:19-30](), [offlinerlkit/policy/__init__.py:1-34](), [offlinerlkit/policy_trainer/mb_policy_trainer.py:16-49]()

## Policy Architecture Hierarchy

All policies in OfflineRL-Kit inherit from `BasePolicy`, which defines the core interface for action selection, learning, and evaluation. The hierarchy separates concerns between different algorithmic approaches while maintaining consistent interfaces.

### BasePolicy Interface

The `BasePolicy` class establishes the fundamental contract that all algorithms must implement:

```mermaid
classDiagram
    class BasePolicy {
        +train()
        +eval()
        +select_action(obs, deterministic) np.ndarray
        +learn(batch) Dict[str, float]
        +state_dict()
        +load_state_dict()
    }
    
    class ModelFreePolicy {
        +actor: nn.Module
        +critic: nn.Module
        +optimizers
    }
    
    class ModelBasedPolicy {
        +dynamics: BaseDynamics
        +rollout(init_obss, rollout_length) Tuple
        +update_dynamics(buffer) Dict
    }
    
    class CQLPolicy {
        +cql_weight: float
        +temperature: float
        +with_lagrange: bool
    }
    
    class RAMBOPolicy {
        +adversarial_dynamics: bool
        +robust_training: bool
    }
    
    BasePolicy <|-- ModelFreePolicy
    BasePolicy <|-- ModelBasedPolicy
    ModelFreePolicy <|-- CQLPolicy
    ModelBasedPolicy <|-- RAMBOPolicy
```

### Neural Network Components

Policies are composed of modular neural network components that can be mixed and matched:

| Component | Purpose | Used By |
|-----------|---------|---------|
| `ActorProb` | Stochastic policy with probability distributions | All continuous control policies |
| `Critic` | Q-function approximation | Actor-critic methods |
| `EnsembleCritic` | Multiple critics for uncertainty estimation | EDAC, ensemble methods |
| `EnsembleDynamics` | Environment dynamics modeling | Model-based policies |
| `TanhDiagGaussian` | Continuous action distributions | Most policies |

Sources: [offlinerlkit/policy/__init__.py:1-34](), [README.md:87-127]()

## Training Paradigms

OfflineRL-Kit implements two distinct training paradigms through specialized trainer classes that orchestrate the learning process.

### Model-Free Training (`MFPolicyTrainer`)

Model-free training operates solely on the original offline dataset, focusing on conservative policy updates to prevent extrapolation errors.

```mermaid
sequenceDiagram
    participant MFTrainer as "MFPolicyTrainer"
    participant Buffer as "ReplayBuffer"
    participant Policy as "Model-Free Policy"
    participant Env as "Evaluation Environment"
    
    MFTrainer->>Buffer: sample(batch_size)
    Buffer-->>MFTrainer: batch data
    MFTrainer->>Policy: learn(batch)
    Policy-->>MFTrainer: loss metrics
    
    Note over MFTrainer,Env: Periodic Evaluation
    MFTrainer->>Policy: eval()
    MFTrainer->>Env: rollout episodes
    Env-->>MFTrainer: performance metrics
```

### Model-Based Training (`MBPolicyTrainer`)

Model-based training alternates between dynamics model rollouts and policy updates using both real and synthetic data.

```mermaid
sequenceDiagram
    participant MBTrainer as "MBPolicyTrainer"
    participant RealBuffer as "Real ReplayBuffer"
    participant FakeBuffer as "Fake ReplayBuffer"
    participant Policy as "Model-Based Policy"
    
    Note over MBTrainer,Policy: Rollout Phase
    MBTrainer->>RealBuffer: sample(rollout_batch_size)
    MBTrainer->>Policy: rollout(init_obss, rollout_length)
    Policy-->>MBTrainer: synthetic_transitions
    MBTrainer->>FakeBuffer: add_batch(synthetic_transitions)
    
    Note over MBTrainer,Policy: Learning Phase
    MBTrainer->>RealBuffer: sample(real_batch_size)
    MBTrainer->>FakeBuffer: sample(fake_batch_size)
    MBTrainer->>Policy: learn({"real": real_batch, "fake": fake_batch})
    Policy-->>MBTrainer: loss metrics
```

Sources: [offlinerlkit/policy_trainer/mb_policy_trainer.py:51-118]()

## Data Management and Sampling

OfflineRL-Kit uses `ReplayBuffer` for data storage and sampling, with different configurations for model-free and model-based approaches.

### Real vs Fake Data Mixing

Model-based methods use a `real_ratio` parameter to control the proportion of real vs synthetic data in each training batch:

```mermaid
graph LR
    subgraph "Batch Composition"
        RealSample["Real Data<br/>(real_ratio × batch_size)"]
        FakeSample["Synthetic Data<br/>((1-real_ratio) × batch_size)"]
        MixedBatch["Combined Batch<br/>{'real': real_batch, 'fake': fake_batch}"]
    end
    
    RealBuffer["Real ReplayBuffer"] --> RealSample
    FakeBuffer["Fake ReplayBuffer"] --> FakeSample
    RealSample --> MixedBatch
    FakeSample --> MixedBatch
    MixedBatch --> PolicyUpdate["Policy.learn()"]
```

Key parameters:
- `real_ratio`: Fraction of real data in each batch (typically 0.05-0.5)
- `rollout_freq`: Steps between dynamics model rollouts
- `rollout_length`: Number of steps per rollout trajectory

Sources: [offlinerlkit/policy_trainer/mb_policy_trainer.py:74-78]()

## Conservative Learning Mechanisms

OfflineRL-Kit implements several conservative learning techniques to address distribution shift in offline settings.

### Conservative Q-Learning (CQL) Foundation

Many algorithms build upon CQL's conservative objective, which penalizes Q-values on out-of-distribution actions:

```mermaid
graph TB
    subgraph "CQL Conservative Loss"
        OODActions["Out-of-Distribution Actions<br/>π(a|s), random actions"]
        InDistActions["In-Distribution Actions<br/>Dataset actions"]
        
        LogSumExp["logsumexp(Q(s,a_ood))"]
        DatasetQ["Q(s,a_dataset)"]
        
        ConservativeLoss["Conservative Loss<br/>LogSumExp - DatasetQ"]
    end
    
    subgraph "Extensions"
        COMBO["COMBOPolicy<br/>CQL + Model-based rollouts"]
        Lagrange["Lagrange Multiplier<br/>Automatic penalty tuning"]
    end
    
    OODActions --> LogSumExp
    InDistActions --> DatasetQ
    LogSumExp --> ConservativeLoss
    DatasetQ --> ConservativeLoss
    
    ConservativeLoss --> COMBO
    ConservativeLoss --> Lagrange
```

### COMBO's Hybrid Approach

`COMBOPolicy` exemplifies the framework's modularity by inheriting from `CQLPolicy` and adding model-based rollout capabilities:

```python
# From offlinerlkit/policy/model_based/combo.py
class COMBOPolicy(CQLPolicy):
    def __init__(self, dynamics: BaseDynamics, ...):
        super().__init__(...)  # Inherits CQL functionality
        self.dynamics = dynamics  # Adds dynamics model
```

The `rho_s` parameter controls whether conservative penalties apply to model-generated data (`rho_s="model"`) or all data (`rho_s="mix"`).

Sources: [offlinerlkit/policy/model_based/combo.py:13-66](), [offlinerlkit/policy/model_based/combo.py:164-168]()

## Evaluation and Logging

The framework provides consistent evaluation and logging across all algorithms through standardized interfaces.

### Normalized Scoring

All trainers use D4RL's normalized scoring for consistent benchmarking:

```python
# From mb_policy_trainer.py:100-101
norm_ep_rew_mean = self.eval_env.get_normalized_score(ep_reward_mean) * 100
```

### Logging Structure

The `Logger` class maintains organized experiment records:

```
log/
└── task_name/
    └── algorithm_name/
        └── seed_X_timestamp_Y/
            ├── checkpoint/
            ├── model/
            ├── record/
            │   ├── policy_training_progress.csv
            │   ├── tb/ (tensorboard)
            │   └── consoleout_backup.txt
            └── result/
```

Sources: [offlinerlkit/policy_trainer/mb_policy_trainer.py:96-108](), [README.md:182-200]()

---

