<!-- source: DeepWiki mcp.deepwiki.com · repo yihaosun1124/OfflineRL-Kit · extra page COMBO - Conservative Offline Model-Based Policy Optimization · fetched 2026-11-13 -->

# COMBO - Conservative Offline Model-Based Policy Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offlinerlkit/policy/__init__.py](offlinerlkit/policy/__init__.py)
- [offlinerlkit/policy/model_based/combo.py](offlinerlkit/policy/model_based/combo.py)
- [offlinerlkit/policy/model_free/bc.py](offlinerlkit/policy/model_free/bc.py)
- [run_example/run_combo.py](run_example/run_combo.py)

</details>



This document covers the COMBO (Conservative Offline Model-Based Policy Optimization) algorithm implementation in OfflineRL-Kit. COMBO combines the conservative learning principles of CQL with model-based rollouts to improve offline reinforcement learning performance.

For information about the base CQL algorithm that COMBO extends, see [4.1.1](#4.1.1). For other model-based policies, see [4.2](#4.2).

## Overview

COMBO is a model-based offline RL algorithm that extends Conservative Q-Learning (CQL) by incorporating learned dynamics models to generate synthetic data. The algorithm addresses the distribution shift problem in offline RL by using both conservative Q-learning and model-based rollouts with uncertainty estimation.

The key innovation of COMBO is its combination of:
- **Conservative Q-Learning**: Prevents overestimation of out-of-distribution actions
- **Model-based rollouts**: Generates additional training data using learned dynamics
- **Hybrid data usage**: Trains on both real offline data and synthetic model-generated data

## Architecture and Components

```mermaid
graph TB
    subgraph "COMBO Policy Architecture"
        COMBOPolicy["COMBOPolicy"]
        CQLPolicy["CQLPolicy (Parent)"]
        
        subgraph "Model Components"
            Actor["ActorProb"]
            Critic1["Critic1"]
            Critic2["Critic2"]
            Dynamics["EnsembleDynamics"]
        end
        
        subgraph "Data Management"
            RealBuffer["ReplayBuffer (Real Data)"]
            FakeBuffer["ReplayBuffer (Fake Data)"]
        end
        
        subgraph "Training Process"
            Rollout["rollout()"]
            Learn["learn()"]
            MixBatch["Mixed Real + Fake Batches"]
        end
    end
    
    COMBOPolicy --> CQLPolicy
    COMBOPolicy --> Actor
    COMBOPolicy --> Critic1
    COMBOPolicy --> Critic2
    COMBOPolicy --> Dynamics
    
    Dynamics --> Rollout
    Rollout --> FakeBuffer
    RealBuffer --> MixBatch
    FakeBuffer --> MixBatch
    MixBatch --> Learn
    
    Actor --> Rollout
    Learn --> Actor
    Learn --> Critic1
    Learn --> Critic2
```

**COMBO Policy Class Hierarchy**
```mermaid
graph TB
    BasePolicy["BasePolicy"] --> CQLPolicy["CQLPolicy"]
    CQLPolicy --> COMBOPolicy["COMBOPolicy"]
    
    COMBOPolicy --> DynamicsIntegration["+ Dynamics Model Integration"]
    COMBOPolicy --> RolloutMechanism["+ Model-based Rollouts"]
    COMBOPolicy --> HybridLearning["+ Real/Fake Data Mixing"]
```

Sources: [offlinerlkit/policy/model_based/combo.py:13-17](), [offlinerlkit/policy/model_based/combo.py:18-66]()

## Core Components

### COMBOPolicy Class

The `COMBOPolicy` class inherits from `CQLPolicy` and adds model-based functionality through several key components:

| Component | Type | Purpose |
|-----------|------|---------|
| `dynamics` | `BaseDynamics` | Learned environment dynamics model |
| `_uniform_rollout` | `bool` | Whether to use uniform random actions during rollouts |
| `_rho_s` | `str` | State distribution type ("model" or "mix") for conservative loss |

The class constructor accepts all CQL parameters plus additional model-based specific parameters for controlling rollout behavior and conservative loss computation.

Sources: [offlinerlkit/policy/model_based/combo.py:18-66]()

### Dynamics Model Integration

COMBO uses an `EnsembleDynamics` model that wraps an `EnsembleDynamicsModel`. The dynamics model consists of:

- **Ensemble of neural networks**: Multiple dynamics models for uncertainty estimation
- **Termination function**: Environment-specific logic for episode termination
- **Scaler**: Input/output normalization for improved training stability

```mermaid
graph LR
    subgraph "Dynamics Model Pipeline"
        Input["State-Action Pair"] --> EnsembleModel["EnsembleDynamicsModel"]
        EnsembleModel --> Prediction["Next State + Reward + Terminal"]
        Prediction --> TerminationFn["Termination Function"]
        TerminationFn --> Output["Final Prediction"]
    end
```

Sources: [run_example/run_combo.py:133-156]()

## Rollout Mechanism

The `rollout()` method generates synthetic trajectories using the learned dynamics model:

```mermaid
graph TB
    InitObs["Initial Observations"] --> ActionSelection{"Action Selection"}
    ActionSelection --> UniformActions["Uniform Random Actions<br/>(if _uniform_rollout=True)"]
    ActionSelection --> PolicyActions["Policy Actions<br/>(if _uniform_rollout=False)"]
    
    UniformActions --> DynamicsStep["dynamics.step()"]
    PolicyActions --> DynamicsStep
    
    DynamicsStep --> NextObs["Next Observations"]
    DynamicsStep --> Rewards["Rewards"]
    DynamicsStep --> Terminals["Terminals"]
    
    NextObs --> TerminalCheck{"All Episodes<br/>Terminated?"}
    TerminalCheck --> Continue["Continue Rollout"]
    TerminalCheck --> Complete["Rollout Complete"]
    
    Continue --> ActionSelection
```

### Rollout Process Details

1. **Initialization**: Takes initial observations as starting states
2. **Action Generation**: Either uniform random actions or policy-generated actions
3. **Dynamics Prediction**: Uses `dynamics.step()` to predict next states, rewards, and termination
4. **Trajectory Building**: Accumulates transitions in `rollout_transitions` dictionary
5. **Termination Handling**: Continues only with non-terminal states

The method returns both the collected transitions and summary statistics including transition count and mean reward.

Sources: [offlinerlkit/policy/model_based/combo.py:67-108]()

## Learning Process

COMBO's `learn()` method implements a hybrid training approach that combines real and synthetic data:

### Data Mixing Strategy

```mermaid
graph TB
    subgraph "Input Data"
        RealBatch["Real Batch<br/>(from offline dataset)"]
        FakeBatch["Fake Batch<br/>(from model rollouts)"]
    end
    
    subgraph "Processing"
        MixBatch["Mixed Batch<br/>(real + fake)"]
        Conservative["Conservative Loss<br/>(uses _rho_s strategy)"]
    end
    
    subgraph "Updates"
        ActorUpdate["Actor Update"]
        CriticUpdate["Critic Update<br/>(with TD + Conservative loss)"]
    end
    
    RealBatch --> MixBatch
    FakeBatch --> MixBatch
    MixBatch --> ActorUpdate
    
    RealBatch --> Conservative
    FakeBatch --> Conservative
    Conservative --> CriticUpdate
```

### Conservative Loss Computation

The conservative loss computation in COMBO has a configurable state distribution strategy controlled by `_rho_s`:

- **"mix"**: Uses mixed real and fake data for conservative loss computation
- **"model"**: Uses only fake (model-generated) data for conservative loss

This allows COMBO to balance between leveraging model predictions and maintaining conservatism with respect to the real data distribution.

Sources: [offlinerlkit/policy/model_based/combo.py:110-241]()

## Configuration and Hyperparameters

### Key COMBO-Specific Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `rollout_length` | 5 | Number of steps in model-based rollouts |
| `rollout_freq` | 1000 | Frequency of generating new rollouts |
| `rollout_batch_size` | 50000 | Number of initial states for rollouts |
| `real_ratio` | 0.5 | Ratio of real vs fake data in training batches |
| `uniform_rollout` | False | Use random actions instead of policy actions |
| `rho_s` | "mix" | State distribution for conservative loss ("model" or "mix") |

### Environment-Specific Hyperparameters

The run script includes suggested hyperparameters for different D4RL environments:

```
halfcheetah-medium-v2: rollout-length=5, cql-weight=0.5
hopper-medium-v2: rollout-length=5, cql-weight=5.0
walker2d-medium-v2: rollout-length=1, cql-weight=5.0
halfcheetah-medium-replay-v2: rollout-length=5, cql-weight=0.5
hopper-medium-replay-v2: rollout-length=5, cql-weight=0.5
walker2d-medium-replay-v2: rollout-length=1, cql-weight=0.5
halfcheetah-medium-expert-v2: rollout-length=5, cql-weight=5.0
hopper-medium-expert-v2: rollout-length=5, cql-weight=5.0
walker2d-medium-expert-v2: rollout-length=1, cql-weight=5.0
```

Sources: [run_example/run_combo.py:25-37](), [run_example/run_combo.py:55-76]()

## Training Pipeline

```mermaid
graph TB
    subgraph "Initialization"
        LoadDataset["Load D4RL Dataset"]
        CreateNetworks["Create Actor/Critic Networks"]
        CreateDynamics["Create Dynamics Model"]
        CreateBuffers["Create Real/Fake Buffers"]
    end
    
    subgraph "Pre-training"
        TrainDynamics["Train Dynamics Model<br/>(on real data)"]
    end
    
    subgraph "Main Training Loop"
        GenerateRollouts["Generate Model Rollouts<br/>(every rollout_freq steps)"]
        StoreFakeData["Store in Fake Buffer"]
        SampleBatches["Sample Real + Fake Batches"]
        PolicyUpdate["COMBO Policy Update"]
        Evaluation["Environment Evaluation"]
    end
    
    LoadDataset --> CreateNetworks
    CreateNetworks --> CreateDynamics
    CreateDynamics --> CreateBuffers
    CreateBuffers --> TrainDynamics
    
    TrainDynamics --> GenerateRollouts
    GenerateRollouts --> StoreFakeData
    StoreFakeData --> SampleBatches
    SampleBatches --> PolicyUpdate
    PolicyUpdate --> Evaluation
    Evaluation --> GenerateRollouts
```

### Training Workflow

1. **Dynamics Pre-training**: Train the ensemble dynamics model on the entire offline dataset
2. **Rollout Generation**: Periodically generate synthetic trajectories using current policy and dynamics
3. **Mixed Training**: Train policy on combined real and synthetic data with conservative loss
4. **Evaluation**: Regularly evaluate policy performance in the actual environment

The training process is orchestrated by `MBPolicyTrainer` which handles the coordination between dynamics training, rollout generation, and policy updates.

Sources: [run_example/run_combo.py:87-236]()

## Usage Example

To train COMBO on a D4RL environment:

```python
# Create policy with dynamics model
policy = COMBOPolicy(
    dynamics=dynamics,
    actor=actor,
    critic1=critic1,
    critic2=critic2,
    # ... other CQL parameters
    uniform_rollout=False,
    rho_s="mix"
)

# Train with model-based trainer
trainer = MBPolicyTrainer(
    policy=policy,
    real_buffer=real_buffer,
    fake_buffer=fake_buffer,
    rollout_setting=(rollout_freq, rollout_batch_size, rollout_length),
    real_ratio=0.5
)
```

The complete example script demonstrates the full setup including dynamics model creation, buffer initialization, and training configuration.

Sources: [run_example/run_combo.py:161-236]()

---

