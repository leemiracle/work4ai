<!-- source: DeepWiki mcp.deepwiki.com · repo yihaosun1124/OfflineRL-Kit · extra page RAMBO - Robust Adversarial Model-Based Offline RL · fetched 2026-11-13 -->

# RAMBO - Robust Adversarial Model-Based Offline RL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offlinerlkit/policy/model_based/rambo.py](offlinerlkit/policy/model_based/rambo.py)
- [run_example/run_rambo.py](run_example/run_rambo.py)

</details>



## Purpose and Scope

This document covers the RAMBO (Robust Adversarial Model-Based Offline Reinforcement Learning) algorithm implementation in OfflineRL-Kit. RAMBO extends model-based offline RL by incorporating adversarial training of dynamics models to improve robustness against model errors. This page focuses specifically on the `RAMBOPolicy` class and its training infrastructure.

For general model-based policy concepts, see [Model-Based Policies](#4.2). For other model-based algorithms like MOPO, see [MOPO](#4.2.3), [MOBILE](#4.2.2), and [COMBO](#4.2.4).

## Algorithm Overview

RAMBO addresses the distribution shift problem in offline RL by training dynamics models adversarially. Instead of simply maximizing likelihood on the offline dataset, RAMBO alternates between:
1. Standard supervised learning on real data
2. Adversarial training where the dynamics model learns to generate challenging scenarios that reduce policy performance

This adversarial training makes the dynamics model more robust to the distribution shift between offline data and policy rollouts.

**Key Paper Reference**: [RAMBO-RL: Robust Adversarial Model-Based Offline Reinforcement Learning](https://arxiv.org/abs/2204.12581)

Sources: [offlinerlkit/policy/model_based/rambo.py:17-19]()

## Key Components and Architecture

### Class Hierarchy and Dependencies

```mermaid
graph TB
    subgraph "RAMBO Implementation"
        RAMBOPolicy["RAMBOPolicy"]
        MOPOPolicy["MOPOPolicy"]
        BasePolicy["BasePolicy"]
    end
    
    subgraph "Neural Network Components"
        ActorProb["ActorProb"]
        Critic1["Critic"]
        Critic2["Critic"]
        EnsembleDynamicsModel["EnsembleDynamicsModel"]
    end
    
    subgraph "Training Infrastructure"
        MBPolicyTrainer["MBPolicyTrainer"]
        EnsembleDynamics["EnsembleDynamics"]
        StandardScaler["StandardScaler"]
    end
    
    subgraph "Optimizers"
        ActorOptim["actor_optim"]
        Critic1Optim["critic1_optim"]
        Critic2Optim["critic2_optim"]
        DynamicsAdvOptim["dynamics_adv_optim"]
    end
    
    RAMBOPolicy --> MOPOPolicy
    MOPOPolicy --> BasePolicy
    
    RAMBOPolicy --> ActorProb
    RAMBOPolicy --> Critic1
    RAMBOPolicy --> Critic2
    RAMBOPolicy --> EnsembleDynamics
    RAMBOPolicy --> StandardScaler
    
    EnsembleDynamics --> EnsembleDynamicsModel
    
    RAMBOPolicy --> ActorOptim
    RAMBOPolicy --> Critic1Optim
    RAMBOPolicy --> Critic2Optim
    RAMBOPolicy --> DynamicsAdvOptim
    
    MBPolicyTrainer --> RAMBOPolicy
```

Sources: [offlinerlkit/policy/model_based/rambo.py:16](), [run_example/run_rambo.py:12-19]()

### Core RAMBO Components

| Component | Type | Purpose |
|-----------|------|---------|
| `dynamics` | `EnsembleDynamics` | Ensemble dynamics model for state transitions |
| `actor` | `ActorProb` | Policy network with stochastic output |
| `critic1`, `critic2` | `Critic` | Twin critic networks for Q-value estimation |
| `dynamics_adv_optim` | `torch.optim.Adam` | Optimizer for adversarial dynamics training |
| `adv_weight` | `float` | Weight balancing supervised vs adversarial loss |
| `adv_rollout_length` | `int` | Length of adversarial rollouts |
| `scaler` | `StandardScaler` | Observation normalization |

Sources: [offlinerlkit/policy/model_based/rambo.py:21-41]()

## Adversarial Training Mechanism

### Adversarial Loss Computation

The core innovation of RAMBO is its adversarial training mechanism implemented in `dynamics_step_and_forward`:

```mermaid
graph TB
    subgraph "Adversarial Training Step"
        InitObs["init_obss<br/>Real buffer sample"]
        PolicyAction["select_action()<br/>Generate actions with current policy"]
        DynamicsForward["dynamics.model()<br/>Forward through ensemble"]
        AdvantageComp["Advantage Calculation<br/>value - value_baseline"]
        AdvLoss["Adversarial Loss<br/>log_prob * advantage"]
        SLLoss["Supervised Loss<br/>MSE on real data"]
        TotalLoss["Total Loss<br/>adv_weight * adv_loss + sl_loss"]
    end
    
    InitObs --> PolicyAction
    PolicyAction --> DynamicsForward
    DynamicsForward --> AdvantageComp
    AdvantageComp --> AdvLoss
    AdvLoss --> TotalLoss
    SLLoss --> TotalLoss
    
    TotalLoss --> DynamicsUpdate["dynamics_adv_optim.step()"]
```

The adversarial loss encourages the dynamics model to generate transitions that lead to lower Q-values, making the model more conservative and robust.

Sources: [offlinerlkit/policy/model_based/rambo.py:129-207]()

### Advantage Calculation

The advantage computation uses the current policy and critics to evaluate the "quality" of generated transitions:

1. **Next Q-value**: `next_q = min(critic1(next_obs, next_actions), critic2(next_obs, next_actions))`
2. **Value estimate**: `value = rewards + gamma * next_q`
3. **Baseline**: `value_baseline = min(critic1(obs, actions), critic2(obs, actions))`
4. **Advantage**: `advantage = (value - value_baseline).normalized()`

Sources: [offlinerlkit/policy/model_based/rambo.py:164-181]()

## Configuration and Hyperparameters

### Key Hyperparameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `adv_weight` | `3e-4` | Balance between supervised and adversarial loss |
| `adv_rollout_length` | `5` | Length of adversarial rollouts |
| `adv_rollout_batch_size` | `256` | Batch size for adversarial training |
| `adv_train_steps` | `1000` | Number of adversarial training steps |
| `include_ent_in_adv` | `False` | Include entropy term in advantage calculation |

Sources: [offlinerlkit/policy/model_based/rambo.py:34-38](), [run_example/run_rambo.py:62-64]()

### Task-Specific Recommendations

The codebase includes task-specific hyperparameter suggestions:

```
halfcheetah-medium-v2: rollout-length=5, adv-weight=3e-4
hopper-medium-v2: rollout-length=5, adv-weight=3e-4  
walker2d-medium-v2: rollout-length=5, adv-weight=0
walker2d-medium-expert-v2: rollout-length=2, adv-weight=3e-4
```

Sources: [run_example/run_rambo.py:22-34]()

## Training Pipeline

### Complete Training Flow

```mermaid
graph TD
    subgraph "Initialization"
        CreateEnv["gym.make(task)"]
        LoadDataset["d4rl.qlearning_dataset()"]
        CreateNetworks["Actor, Critics, Dynamics"]
        CreateBuffers["Real & Fake ReplayBuffer"]
    end
    
    subgraph "Pretraining"
        BCPretrain["policy.pretrain()<br/>Behavioral Cloning"]
        DynamicsTrain["dynamics.train()<br/>Supervised Learning"]
    end
    
    subgraph "Main Training Loop"
        RolloutReal["Sample from real_buffer"]
        UpdateDynamicsAdv["update_dynamics()<br/>Adversarial training"]
        ModelRollout["rollout()<br/>Generate fake data"]
        UpdatePolicy["Policy updates<br/>SAC on real+fake data"]
    end
    
    CreateEnv --> LoadDataset
    LoadDataset --> CreateNetworks
    CreateNetworks --> CreateBuffers
    CreateBuffers --> BCPretrain
    BCPretrain --> DynamicsTrain
    DynamicsTrain --> RolloutReal
    RolloutReal --> UpdateDynamicsAdv
    UpdateDynamicsAdv --> ModelRollout
    ModelRollout --> UpdatePolicy
    UpdatePolicy --> RolloutReal
```

Sources: [run_example/run_rambo.py:83-245]()

### Training Steps Detail

1. **Environment Setup**: Create gym environment and load D4RL dataset
2. **Network Initialization**: Create actor, critics, and ensemble dynamics model
3. **Buffer Setup**: Initialize real buffer with offline data and empty fake buffer
4. **Pretraining**: 
   - Behavioral cloning on offline data [`pretrain()`]
   - Supervised dynamics training [`dynamics.train()`]
5. **Main Loop**: Alternating between adversarial dynamics updates and policy updates

Sources: [run_example/run_rambo.py:84-245]()

## Implementation Details

### Key Methods

| Method | Purpose | Location |
|--------|---------|----------|
| `pretrain()` | Behavioral cloning initialization | [rambo.py:67-93]() |
| `update_dynamics()` | Adversarial dynamics training | [rambo.py:95-127]() |
| `dynamics_step_and_forward()` | Core adversarial step | [rambo.py:129-207]() |
| `rollout()` | Generate synthetic trajectories | [rambo.py:209-243]() |
| `select_action()` | Action selection with scaling | [rambo.py:245-248]() |

### Optimizer Configuration

RAMBO uses separate optimizers for different components:
- `actor_optim`: Actor network updates
- `critic1_optim`, `critic2_optim`: Critic network updates  
- `dynamics_adv_optim`: Adversarial dynamics training
- `_bc_optim`: Behavioral cloning pretraining (temporary)

Sources: [run_example/run_rambo.py:113-115](), [run_example/run_rambo.py:164-167]()

### Data Flow

```mermaid
graph LR
    subgraph "Data Sources"
        RealBuffer["Real Buffer<br/>D4RL dataset"]
        FakeBuffer["Fake Buffer<br/>Model rollouts"]
    end
    
    subgraph "Processing"
        Scaler["StandardScaler<br/>Observation normalization"]
        DynamicsModel["EnsembleDynamicsModel<br/>State transition prediction"]
    end
    
    subgraph "Training"
        AdvTraining["Adversarial Training<br/>update_dynamics()"]
        PolicyTraining["Policy Training<br/>SAC updates"]
    end
    
    RealBuffer --> Scaler
    RealBuffer --> AdvTraining
    RealBuffer --> PolicyTraining
    
    Scaler --> DynamicsModel
    DynamicsModel --> FakeBuffer
    FakeBuffer --> PolicyTraining
    
    AdvTraining --> DynamicsModel
```

Sources: [run_example/run_rambo.py:129-148](), [offlinerlkit/policy/model_based/rambo.py:246-248]()

---

