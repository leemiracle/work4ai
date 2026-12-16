<!-- source: DeepWiki mcp.deepwiki.com · repo yihaosun1124/OfflineRL-Kit · extra page MOBILE - Model-Bellman Inconsistency Penalized Offline RL · fetched 2026-11-13 -->

# MOBILE - Model-Bellman Inconsistency Penalized Offline RL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offlinerlkit/policy/model_based/mobile.py](offlinerlkit/policy/model_based/mobile.py)
- [run_example/run_mobile.py](run_example/run_mobile.py)

</details>



This document covers the MOBILE (Model-Bellman Inconsistency Penalized Offline Reinforcement Learning) algorithm implementation in OfflineRL-Kit. MOBILE addresses the distribution shift problem in model-based offline RL by penalizing actions that lead to high uncertainty in Q-value predictions across ensemble members.

For information about other model-based algorithms, see [RAMBO](#4.2.1), [MOPO](#4.2.3), and [COMBO](#4.2.4). For model-free approaches, see [Model-Free Policies](#4.1).

## Algorithm Overview

MOBILE tackles the challenge of model-based offline RL where the learned dynamics model may be inaccurate for out-of-distribution states encountered during policy improvement. The algorithm introduces a penalty term based on the inconsistency between Bellman estimates from different ensemble members.

```mermaid
graph TB
    subgraph "MOBILE Training Pipeline"
        RealData["Real Dataset<br/>(D4RL)"] --> DynamicsTrain["Dynamics Training<br/>EnsembleDynamicsModel"]
        DynamicsTrain --> DynamicsModel["Trained Dynamics<br/>ensemble_dynamics"]
        
        DynamicsModel --> Rollout["Model Rollouts<br/>rollout()"]
        Rollout --> FakeBuffer["Fake Buffer<br/>Generated Transitions"]
        
        RealData --> RealBuffer["Real Buffer<br/>Original Dataset"]
        
        subgraph "Policy Training Loop"
            RealBuffer --> MixBatch["Mixed Batch<br/>Real + Fake Data"]
            FakeBuffer --> MixBatch
            MixBatch --> ComputeLCB["Compute LCB Penalty<br/>compute_lcb()"]
            ComputeLCB --> CriticUpdate["Critic Update<br/>Q-learning with penalty"]
            CriticUpdate --> ActorUpdate["Actor Update<br/>Policy gradient"]
            ActorUpdate --> MixBatch
        end
        
        subgraph "Key Components"
            Actor["ActorProb<br/>Policy Network"]
            Critics["Critic Ensemble<br/>Q-networks"]
            Dynamics["EnsembleDynamics<br/>World Model"]
        end
        
        Actor --> ActorUpdate
        Critics --> CriticUpdate
        Dynamics --> Rollout
    end
```

**Sources:** [offlinerlkit/policy/model_based/mobile.py:14-208](), [run_example/run_mobile.py:86-242]()

## Key Components

### MOBILEPolicy Class

The `MOBILEPolicy` class implements the core MOBILE algorithm, inheriting from `BasePolicy` and integrating dynamics models with uncertainty-aware policy training.

```mermaid
graph TB
    subgraph "MOBILEPolicy Architecture"
        MOBILEPolicy["MOBILEPolicy<br/>Main Policy Class"]
        
        subgraph "Neural Networks"
            Actor["actor: ActorProb<br/>Policy network"]
            Critics["critics: ModuleList<br/>Ensemble of Q-networks"]
            CriticsOld["critics_old: ModuleList<br/>Target networks"]
            Dynamics["dynamics: EnsembleDynamics<br/>World model"]
        end
        
        subgraph "Optimizers"
            ActorOptim["actor_optim<br/>Adam optimizer"]
            CriticsOptim["critics_optim<br/>Adam optimizer"]
            AlphaOptim["alpha_optim<br/>Temperature optimizer"]
        end
        
        subgraph "Key Methods"
            ComputeLCB["compute_lcb()<br/>Uncertainty penalty"]
            Rollout["rollout()<br/>Model-based data generation"]
            Learn["learn()<br/>Policy update"]
            ActForward["actforward()<br/>Action sampling"]
        end
        
        MOBILEPolicy --> Actor
        MOBILEPolicy --> Critics
        MOBILEPolicy --> CriticsOld
        MOBILEPolicy --> Dynamics
        
        Actor --> ActorOptim
        Critics --> CriticsOptim
        
        ComputeLCB --> Critics
        ComputeLCB --> CriticsOld
        Rollout --> Dynamics
        Learn --> ComputeLCB
        Learn --> ActorOptim
        Learn --> CriticsOptim
    end
```

**Sources:** [offlinerlkit/policy/model_based/mobile.py:14-60]()

### Uncertainty Computation

The core innovation of MOBILE is the `compute_lcb` method that calculates penalties based on Q-value prediction variance across ensemble members:

| Component | Description | Implementation |
|-----------|-------------|----------------|
| **Ensemble Sampling** | Sample next states from dynamics ensemble | [offlinerlkit/policy/model_based/mobile.py:135]() |
| **Q-value Prediction** | Compute Q-values for sampled states | [offlinerlkit/policy/model_based/mobile.py:140-141]() |
| **Variance Calculation** | Calculate standard deviation across ensemble | [offlinerlkit/policy/model_based/mobile.py:142]() |
| **Penalty Application** | Apply penalty only to fake (generated) data | [offlinerlkit/policy/model_based/mobile.py:157]() |

**Sources:** [offlinerlkit/policy/model_based/mobile.py:132-144]()

## Training Process

### Dynamics Model Training

MOBILE uses an ensemble of dynamics models to capture model uncertainty:

```mermaid
graph LR
    subgraph "Dynamics Training"
        Dataset["D4RL Dataset<br/>qlearning_dataset()"] --> Scaler["StandardScaler<br/>Data normalization"]
        Scaler --> EnsembleModel["EnsembleDynamicsModel<br/>7 ensemble members"]
        EnsembleModel --> Training["Dynamics Training<br/>dynamics.train()"]
        Training --> TrainedModel["Trained Dynamics<br/>Ready for rollouts"]
    end
```

**Sources:** [run_example/run_mobile.py:143-167](), [run_example/run_mobile.py:234-239]()

### Policy Training Loop

The policy training combines real and synthetic data with uncertainty-based penalties:

```mermaid
graph TB
    subgraph "Policy Training Step"
        MixedBatch["Mixed Batch<br/>Real + Fake data"] --> PenaltyComp["Penalty Computation<br/>compute_lcb()"]
        
        PenaltyComp --> TargetQ["Target Q Calculation<br/>rewards - penalty_coef * penalty"]
        TargetQ --> CriticLoss["Critic Loss<br/>MSE(Q, target_Q)"]
        CriticLoss --> CriticUpdate["Critic Update<br/>critics_optim.step()"]
        
        MixedBatch --> ActorForward["Actor Forward<br/>actforward()"]
        ActorForward --> ActorLoss["Actor Loss<br/>-min(Q) + alpha * log_prob"]
        ActorLoss --> ActorUpdate["Actor Update<br/>actor_optim.step()"]
        
        CriticUpdate --> SyncWeights["Sync Target Networks<br/>_sync_weight()"]
        ActorUpdate --> SyncWeights
    end
```

**Sources:** [offlinerlkit/policy/model_based/mobile.py:146-197]()

## Configuration and Hyperparameters

### Key Hyperparameters

MOBILE requires careful tuning of several hyperparameters that vary significantly across different D4RL tasks:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `penalty_coef` | float | Coefficient for uncertainty penalty | 1.0 |
| `num_samples` | int | Number of ensemble samples for uncertainty | 10 |
| `rollout_length` | int | Length of model rollouts | 1 |
| `n_ensemble` | int | Number of dynamics ensemble members | 7 |
| `n_elites` | int | Number of elite ensemble members | 5 |
| `real_ratio` | float | Ratio of real to fake data in training | 0.05 |

**Sources:** [run_example/run_mobile.py:70-73](), [offlinerlkit/policy/model_based/mobile.py:29-32]()

### Task-Specific Recommendations

The implementation includes suggested hyperparameters for different D4RL environments:

```mermaid
graph TB
    subgraph "Hyperparameter Recommendations"
        subgraph "Random Tasks"
            HalfCheetahRandom["halfcheetah-random-v2<br/>rollout_length=5, penalty_coef=0.5"]
            HopperRandom["hopper-random-v2<br/>rollout_length=5, penalty_coef=5.0"]
            Walker2dRandom["walker2d-random-v2<br/>rollout_length=5, penalty_coef=2.0"]
        end
        
        subgraph "Medium Tasks"
            HalfCheetahMedium["halfcheetah-medium-v2<br/>rollout_length=5, penalty_coef=0.5"]
            HopperMedium["hopper-medium-v2<br/>rollout_length=5, penalty_coef=1.5"]
            Walker2dMedium["walker2d-medium-v2<br/>rollout_length=5, penalty_coef=0.5"]
        end
        
        subgraph "Medium-Expert Tasks"
            HalfCheetahME["halfcheetah-medium-expert-v2<br/>rollout_length=5, penalty_coef=2.0"]
            HopperME["hopper-medium-expert-v2<br/>rollout_length=5, penalty_coef=1.5"]
            Walker2dME["walker2d-medium-expert-v2<br/>rollout_length=1, penalty_coef=1.5"]
        end
    end
```

**Sources:** [run_example/run_mobile.py:23-37]()

## Usage Example

### Basic Training Script

To train a MOBILE policy, use the provided run script with appropriate hyperparameters:

```bash
python run_example/run_mobile.py \
    --task walker2d-medium-expert-v2 \
    --penalty-coef 1.5 \
    --rollout-length 1 \
    --seed 1
```

### Key Training Components

The training process involves several key components working together:

```mermaid
graph TB
    subgraph "Training Components Integration"
        RunScript["run_mobile.py<br/>Main training script"] --> PolicySetup["Policy Setup<br/>MOBILEPolicy creation"]
        
        PolicySetup --> NetworkInit["Network Initialization<br/>Actor, Critics, Dynamics"]
        NetworkInit --> BufferSetup["Buffer Setup<br/>Real + Fake buffers"]
        BufferSetup --> TrainerInit["Trainer Initialization<br/>MBPolicyTrainer"]
        
        TrainerInit --> DynamicsTraining["Dynamics Training<br/>dynamics.train()"]
        DynamicsTraining --> PolicyTraining["Policy Training<br/>policy_trainer.train()"]
        
        subgraph "Training Loop"
            Rollouts["Model Rollouts<br/>Generate fake data"]
            PolicyUpdate["Policy Updates<br/>Mixed batch training"]
            Evaluation["Environment Evaluation<br/>Performance monitoring"]
        end
        
        PolicyTraining --> Rollouts
        Rollouts --> PolicyUpdate
        PolicyUpdate --> Evaluation
        Evaluation --> Rollouts
    end
```

**Sources:** [run_example/run_mobile.py:86-242](), [offlinerlkit/policy_trainer/mb_policy_trainer.py]()

The MOBILE implementation demonstrates how model-based offline RL can be enhanced with uncertainty quantification to improve robustness and performance on various continuous control tasks.

---

