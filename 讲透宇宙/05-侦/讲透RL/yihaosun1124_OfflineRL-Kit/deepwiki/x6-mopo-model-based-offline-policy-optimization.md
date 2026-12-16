<!-- source: DeepWiki mcp.deepwiki.com · repo yihaosun1124/OfflineRL-Kit · extra page MOPO - Model-based Offline Policy Optimization · fetched 2026-11-13 -->

# MOPO - Model-based Offline Policy Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offlinerlkit/dynamics/ensemble_dynamics.py](offlinerlkit/dynamics/ensemble_dynamics.py)
- [offlinerlkit/policy/model_based/mopo.py](offlinerlkit/policy/model_based/mopo.py)
- [run_example/run_mopo.py](run_example/run_mopo.py)

</details>



This document covers the implementation of the Model-based Offline Policy Optimization (MOPO) algorithm within OfflineRL-Kit. MOPO is a model-based offline reinforcement learning method that learns a dynamics model from offline data and uses it to generate synthetic transitions for policy training, while applying uncertainty-based penalties to mitigate model exploitation.

For information about other model-based approaches, see [RAMBO](#4.2.1), [MOBILE](#4.2.2), and [COMBO](#4.2.4). For the underlying SAC policy that MOPO extends, see the model-free policies documentation in [section 4.1](#4.1).

## Algorithm Overview

MOPO addresses the distribution shift problem in offline RL by learning an ensemble of dynamics models and using them to generate additional training data. The key innovation is applying uncertainty-based penalties to the rewards of model-generated transitions to discourage the policy from exploiting model errors.

The algorithm consists of three main phases:
1. **Dynamics Learning**: Train an ensemble of probabilistic dynamics models on the offline dataset
2. **Model Rollouts**: Generate synthetic transitions using the learned dynamics models
3. **Policy Training**: Train a SAC policy on a mixture of real and synthetic data with uncertainty penalties

## MOPO Architecture

### System Components

```mermaid
graph TB
    subgraph "MOPO Policy Training Pipeline"
        subgraph "Data Sources"
            REAL_DATA["Real Dataset<br/>(D4RL)"]
            REAL_BUFFER["ReplayBuffer<br/>(Real Data)"]
        end
        
        subgraph "Dynamics Model"
            ENS_DYN["EnsembleDynamics"]
            ENS_MODEL["EnsembleDynamicsModel<br/>(7 models, 5 elites)"]
            SCALER["StandardScaler"]
            TERM_FN["get_termination_fn()"]
        end
        
        subgraph "Policy Components"
            MOPO_POL["MOPOPolicy<br/>(extends SACPolicy)"]
            ACTOR["ActorProb"]
            CRITIC1["Critic"]
            CRITIC2["Critic"]
        end
        
        subgraph "Training Loop"
            ROLLOUT["rollout()<br/>Generate synthetic data"]
            FAKE_BUFFER["ReplayBuffer<br/>(Synthetic Data)"]
            MIX_BATCH["Mixed Batch<br/>(Real + Fake)"]
            SAC_UPDATE["SAC Policy Update"]
        end
        
        subgraph "Trainer"
            MB_TRAINER["MBPolicyTrainer"]
        end
    end
    
    REAL_DATA --> REAL_BUFFER
    REAL_BUFFER --> ENS_DYN
    
    ENS_MODEL --> ENS_DYN
    SCALER --> ENS_DYN
    TERM_FN --> ENS_DYN
    
    ENS_DYN --> MOPO_POL
    ACTOR --> MOPO_POL
    CRITIC1 --> MOPO_POL
    CRITIC2 --> MOPO_POL
    
    MOPO_POL --> ROLLOUT
    ROLLOUT --> FAKE_BUFFER
    REAL_BUFFER --> MIX_BATCH
    FAKE_BUFFER --> MIX_BATCH
    MIX_BATCH --> SAC_UPDATE
    SAC_UPDATE --> MOPO_POL
    
    MOPO_POL --> MB_TRAINER
    REAL_BUFFER --> MB_TRAINER
    FAKE_BUFFER --> MB_TRAINER
```

Sources: [run_example/run_mopo.py:1-222](), [offlinerlkit/policy/model_based/mopo.py:1-85](), [offlinerlkit/dynamics/ensemble_dynamics.py:1-227]()

### Class Hierarchy

```mermaid
graph TB
    subgraph "Policy Inheritance"
        BASE_POL["BasePolicy"]
        SAC_POL["SACPolicy"]
        MOPO_POL["MOPOPolicy"]
    end
    
    subgraph "Dynamics Components"
        BASE_DYN["BaseDynamics"]
        ENS_DYN["EnsembleDynamics"]
        ENS_MODEL["EnsembleDynamicsModel"]
    end
    
    subgraph "Neural Networks"
        ACTOR_PROB["ActorProb"]
        CRITIC["Critic"]
        MLP["MLP"]
        TANH_DIAG["TanhDiagGaussian"]
    end
    
    BASE_POL --> SAC_POL
    SAC_POL --> MOPO_POL
    BASE_DYN --> ENS_DYN
    
    MOPO_POL -.->|"uses"| ENS_DYN
    MOPO_POL -.->|"uses"| ACTOR_PROB
    MOPO_POL -.->|"uses"| CRITIC
    
    ENS_DYN -.->|"contains"| ENS_MODEL
    ACTOR_PROB -.->|"uses"| MLP
    ACTOR_PROB -.->|"uses"| TANH_DIAG
    CRITIC -.->|"uses"| MLP
```

Sources: [offlinerlkit/policy/model_based/mopo.py:13-44](), [offlinerlkit/dynamics/ensemble_dynamics.py:12-27]()

## Implementation Details

### MOPOPolicy Class

The `MOPOPolicy` class extends `SACPolicy` and adds model-based rollout capabilities:

| Component | Description | Implementation |
|-----------|-------------|----------------|
| **Base Policy** | Inherits SAC policy training | [offlinerlkit/policy/model_based/mopo.py:13]() |
| **Dynamics Integration** | Uses `BaseDynamics` for model rollouts | [offlinerlkit/policy/model_based/mopo.py:20,43]() |
| **Rollout Method** | Generates synthetic transitions | [offlinerlkit/policy/model_based/mopo.py:45-80]() |
| **Mixed Training** | Combines real and fake data | [offlinerlkit/policy/model_based/mopo.py:81-84]() |

#### Key Methods

**Rollout Generation**
The `rollout()` method generates synthetic trajectories using the dynamics model:

```python
def rollout(self, init_obss: np.ndarray, rollout_length: int) -> Tuple[Dict[str, np.ndarray], Dict]
```

This method:
1. Starts from initial observations from the real dataset
2. Uses the current policy to select actions
3. Steps through the learned dynamics model
4. Terminates early if all trajectories reach terminal states
5. Returns rollout data and statistics

**Mixed Batch Learning**
The `learn()` method combines real and synthetic data:

```python
def learn(self, batch: Dict) -> Dict[str, float]:
    real_batch, fake_batch = batch["real"], batch["fake"]
    mix_batch = {k: torch.cat([real_batch[k], fake_batch[k]], 0) for k in real_batch.keys()}
    return super().learn(mix_batch)
```

Sources: [offlinerlkit/policy/model_based/mopo.py:45-84]()

### EnsembleDynamics Model

The dynamics model is the core component that enables MOPO's model-based approach:

#### Architecture

```mermaid
graph TB
    subgraph "Ensemble Dynamics Training"
        INPUT["Input: (obs, action)"]
        SCALER["StandardScaler.transform()"]
        ENSEMBLE["EnsembleDynamicsModel<br/>(7 models)"]
        OUTPUT["Output: (mean, logvar)"]
        
        subgraph "Training Process"
            TRAIN_DATA["Training Data"]
            HOLDOUT["Holdout Validation"]
            ELITE_SEL["Elite Selection<br/>(5 best models)"]
        end
    end
    
    subgraph "Uncertainty Estimation"
        ALEATORIC["Aleatoric Uncertainty<br/>(model variance)"]
        EPISTEMIC["Epistemic Uncertainty<br/>(ensemble disagreement)"]
        PENALTY["Uncertainty Penalty<br/>(penalty_coef * uncertainty)"]
    end
    
    subgraph "Step Function"
        SAMPLE["Sample from Distribution"]
        ELITE_IDX["Random Elite Selection"]
        NEXT_OBS["Next Observation"]
        REWARD["Reward - Penalty"]
        TERMINAL["Terminal Prediction"]
    end
    
    INPUT --> SCALER
    SCALER --> ENSEMBLE
    ENSEMBLE --> OUTPUT
    
    OUTPUT --> SAMPLE
    SAMPLE --> ELITE_IDX
    ELITE_IDX --> NEXT_OBS
    
    OUTPUT --> ALEATORIC
    OUTPUT --> EPISTEMIC
    ALEATORIC --> PENALTY
    EPISTEMIC --> PENALTY
    PENALTY --> REWARD
    
    TRAIN_DATA --> HOLDOUT
    HOLDOUT --> ELITE_SEL
```

Sources: [offlinerlkit/dynamics/ensemble_dynamics.py:28-74](), [offlinerlkit/dynamics/ensemble_dynamics.py:106-171]()

#### Uncertainty Modes

MOPO supports multiple uncertainty estimation modes for penalty calculation:

| Mode | Description | Implementation |
|------|-------------|----------------|
| **aleatoric** | Uses model's predictive variance | [offlinerlkit/dynamics/ensemble_dynamics.py:57-58]() |
| **pairwise-diff** | Measures ensemble disagreement | [offlinerlkit/dynamics/ensemble_dynamics.py:59-63]() |
| **ensemble_std** | Standard deviation across ensemble | [offlinerlkit/dynamics/ensemble_dynamics.py:64-66]() |

#### Training Process

The dynamics model training follows these steps:

1. **Data Preparation**: Split into train/holdout sets with 80/20 ratio
2. **Normalization**: Fit `StandardScaler` on training inputs
3. **Ensemble Training**: Train multiple models with different data subsets
4. **Elite Selection**: Choose best performing models based on holdout loss
5. **Early Stopping**: Stop training when no improvement for 5 epochs

Sources: [offlinerlkit/dynamics/ensemble_dynamics.py:106-171]()

## Training Pipeline

### MBPolicyTrainer Integration

The `MBPolicyTrainer` orchestrates the MOPO training process:

```mermaid
graph LR
    subgraph "Training Phases"
        PHASE1["1. Dynamics Training<br/>EnsembleDynamics.train()"]
        PHASE2["2. Policy Training Loop<br/>MBPolicyTrainer.train()"]
    end
    
    subgraph "Policy Training Steps"
        ROLLOUT_CHECK["Check rollout_freq"]
        GEN_ROLLOUTS["Generate Rollouts<br/>policy.rollout()"]
        UPDATE_BUFFER["Update fake_buffer"]
        SAMPLE_MIXED["Sample mixed batch<br/>(real_ratio)"]
        UPDATE_POLICY["Update Policy<br/>policy.learn()"]
    end
    
    PHASE1 --> PHASE2
    PHASE2 --> ROLLOUT_CHECK
    ROLLOUT_CHECK -->|"every 1000 steps"| GEN_ROLLOUTS
    GEN_ROLLOUTS --> UPDATE_BUFFER
    UPDATE_BUFFER --> SAMPLE_MIXED
    SAMPLE_MIXED --> UPDATE_POLICY
    UPDATE_POLICY --> ROLLOUT_CHECK
```

Sources: [run_example/run_mopo.py:214-218](), [offlinerlkit/policy_trainer.py]()

### Key Training Parameters

| Parameter | Purpose | Default | File Location |
|-----------|---------|---------|---------------|
| `rollout_freq` | Steps between rollout generation | 1000 | [run_example/run_mopo.py:60]() |
| `rollout_batch_size` | Number of initial states for rollouts | 50000 | [run_example/run_mopo.py:61]() |
| `rollout_length` | Maximum rollout trajectory length | 1-5 | [run_example/run_mopo.py:62]() |
| `penalty_coef` | Uncertainty penalty coefficient | 0.5-5.0 | [run_example/run_mopo.py:63]() |
| `real_ratio` | Fraction of real data in mixed batches | 0.05 | [run_example/run_mopo.py:65]() |
| `n_ensemble` | Number of dynamics models | 7 | [run_example/run_mopo.py:58]() |
| `n_elites` | Number of elite models | 5 | [run_example/run_mopo.py:59]() |

Sources: [run_example/run_mopo.py:25-74]()

## Configuration and Usage

### Environment-Specific Hyperparameters

The MOPO implementation includes suggested hyperparameters for different D4RL environments:

```python
# halfcheetah-medium-v2: rollout-length=5, penalty-coef=0.5
# hopper-medium-v2: rollout-length=5, penalty-coef=5.0
# walker2d-medium-v2: rollout-length=5, penalty-coef=0.5
# halfcheetah-medium-replay-v2: rollout-length=5, penalty-coef=0.5
# hopper-medium-replay-v2: rollout-length=5, penalty-coef=2.5
# walker2d-medium-replay-v2: rollout-length=1, penalty-coef=2.5
# halfcheetah-medium-expert-v2: rollout-length=5, penalty-coef=2.5
# hopper-medium-expert-v2: rollout-length=5, penalty-coef=5.0
# walker2d-medium-expert-v2: rollout-length=1, penalty-coef=2.5
```

### Basic Usage

To run MOPO training:

```bash
python run_example/run_mopo.py --task walker2d-medium-expert-v2 --penalty-coef 2.5 --rollout-length 1
```

### Component Initialization

The training script creates the necessary components in this order:

1. **Environment and Dataset**: Load D4RL environment and dataset
2. **Neural Networks**: Create actor, critics, and optimizers
3. **Dynamics Model**: Initialize `EnsembleDynamicsModel` and `EnsembleDynamics`
4. **Policy**: Create `MOPOPolicy` with dynamics and SAC components
5. **Buffers**: Set up real and fake `ReplayBuffer` instances
6. **Trainer**: Initialize `MBPolicyTrainer` with all components

Sources: [run_example/run_mopo.py:77-218]()

---

